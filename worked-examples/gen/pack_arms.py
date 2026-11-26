"""Build the training streams for the worked-example arms from data/final_train/train_rows.jsonl.

What changes against the original OLMo-core tokenize_arms.py / arm_render.py / train_cpt_arm.py data path
(commit 0f479cf0), and why:
  - Every arm uses the complete arm's document format `Problem: q\nSolution:\n1. ...\nAnswer: X\n` (bare keeps
    `Problem: q\nAnswer: X\n`). A fade document at support level f is the complete document with its first
    round(f * n) steps masked out of the loss, so the test-time prompt shape is the same one every arm trains on.
  - The shard is the whole run's stream: exact 2,048-token windows, each holding whole documents (never split),
    at most one document per family, remainder filled with masked EOS. OLMo-core's attention backend at the used
    commit cannot mask across documents, so this is what keeps one family's documents out of each other's context.
  - Training reads the shard once with shuffle off, so the order written here is the order trained. bare and complete
    take each pass in a fresh random order. fade_ordered is a curriculum of five equal stages (support 1.0, 0.75, 0.5,
    0.25, 0.0); fade_shuffled uses the same documents in random order over the whole run.

usage: pack_arms.py TOKENIZER_JSON TRAIN_ROWS_JSONL OUT_DIR [--budget-tokens 200000000] [--seed 0]
                    [--arms bare,complete,fade_ordered,fade_shuffled,bare_pm,complete_pm] [--limit N]
Writes OUT_DIR/<arm>/shard-00000.npy (raw uint32), label_mask-00000.npy (raw bool) and OUT_DIR/<arm>/manifest.json.
--limit N uses only the first N instances and scales the budget by N/10,000 (for tests).
"""
import argparse
import itertools
import json
import random
from collections import deque
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer

EOS = 50279
WINDOW = 2048
BATCH_WINDOWS = 64  # global batch of 131,072 tokens
LEVELS = [1.0, 0.75, 0.5, 0.25, 0.0]
LOOKAHEAD = 64


def shown_count(frac, n):
    return max(0, min(n, int(frac * n + 0.5)))


def render(row, kind):
    """-> (text, char span of the steps' lines, as (start, end) for each step)."""
    q, steps, a = row["question"], row["steps"], row["final_answer"]
    if kind == "bare":
        return f"Problem: {q}\nAnswer: {a}\n", []
    head = f"Problem: {q}\nSolution:\n"
    spans, pos, body = [], len(head), ""
    for i, s in enumerate(steps):
        line = f"{i + 1}. {s}\n"
        spans.append((pos, pos + len(line)))
        pos += len(line)
        body += line
    return head + body + f"Answer: {a}\n", spans


def encode(tok, text):
    enc = tok.encode(text, add_special_tokens=False)
    return enc.ids, enc.offsets


def mask_for_level(offsets, spans, frac):
    """True = trained. The first round(frac * n) steps are scaffold (not trained)."""
    k = shown_count(frac, len(spans))
    m = np.ones(len(offsets) + 1, dtype=bool)  # +1: the EOS after the document is trained
    if k:
        lo, hi = spans[0][0], spans[k - 1][1]
        for t, (s, e) in enumerate(offsets):
            if lo <= s < hi:
                m[t] = False
    return m


def pack(docs, n_windows, until_empty=False, record=None):
    """docs: iterable of (ids, mask, family). Windows hold whole docs, at most one per family; order is kept up to a
    lookahead of 64 documents. Returns (ids, mask, n_docs_used) for exactly n_windows windows, or, with until_empty,
    for as many windows as the documents fill (n_windows is then an upper bound)."""
    it, pending = iter(docs), deque()
    ids = np.full(n_windows * WINDOW, EOS, dtype=np.uint32)
    mask = np.zeros(n_windows * WINDOW, dtype=bool)
    used = 0
    for w in range(n_windows):
        base, free, fams = w * WINDOW, WINDOW, set()
        while True:
            while len(pending) < LOOKAHEAD:
                try:
                    pending.append(next(it))
                except StopIteration:
                    break
            pick = next((i for i, d in enumerate(pending) if len(d[0]) <= free and d[2] not in fams), None)
            if pick is None:
                break
            d = pending[pick]
            del pending[pick]
            if record is not None:
                record.append(d)
            n = len(d[0])
            ids[base + WINDOW - free: base + WINDOW - free + n] = d[0]
            mask[base + WINDOW - free: base + WINDOW - free + n] = d[1]
            free -= n
            fams.add(d[2])
            used += 1
        if not pending and free == WINDOW:
            if until_empty:
                return ids[: w * WINDOW], mask[: w * WINDOW], used
            raise SystemExit(f"ran out of documents at window {w} of {n_windows}")
    return ids, mask, used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tokenizer")
    ap.add_argument("rows")
    ap.add_argument("out")
    ap.add_argument("--budget-tokens", type=int, default=200_000_000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--arms", default="bare,complete,fade_ordered,fade_shuffled,bare_pm,complete_pm")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    tok = Tokenizer.from_file(a.tokenizer)
    rows = [json.loads(line) for line in open(a.rows, encoding="utf-8") if line.strip()]
    rows.sort(key=lambda r: r["instance_id"])
    scale = 1.0
    if a.limit:
        random.Random(a.seed).shuffle(rows)
        rows = rows[: a.limit]
        scale = a.limit / 10_000
    n_inst = len(rows)
    # tokenize each instance once in each format; every fade level shares the complete document's tokens
    bare, comp = [], []
    for r in rows:
        t, _ = render(r, "bare")
        i, _ = encode(tok, t)
        bare.append((np.array(i + [EOS], dtype=np.uint32), np.ones(len(i) + 1, dtype=bool), r["family_id"]))
        t, spans = render(r, "complete")
        i, off = encode(tok, t)
        comp.append((np.array(i + [EOS], dtype=np.uint32), spans, off, r["family_id"]))
    complete_docs = [(c[0], np.ones(len(c[0]), dtype=bool), c[3]) for c in comp]
    fade_docs = {f: [(c[0], mask_for_level(c[2], c[1], f), c[3]) for c in comp] for f in LEVELS}

    steps = round(a.budget_tokens * scale / (WINDOW * BATCH_WINDOWS))
    n_win = steps * BATCH_WINDOWS
    out = Path(a.out)
    results = {}

    def passes(docs, rng_seed):
        p = 0
        while True:
            order = list(range(len(docs)))
            random.Random(rng_seed * 1000 + p).shuffle(order)
            for i in order:
                yield docs[i]
            p += 1

    def write(arm, ids, mask, used, extra):
        d = out / arm
        d.mkdir(parents=True, exist_ok=True)
        ids.tofile(d / "shard-00000.npy")
        mask.tofile(d / "label_mask-00000.npy")
        m = {"arm": arm, "windows": len(ids) // WINDOW, "steps": len(ids) // WINDOW // BATCH_WINDOWS,
             "tokens": int(len(ids)), "loss_tokens": int(mask.sum()), "docs_used": used, **extra}
        (d / "manifest.json").write_text(json.dumps(m, indent=1))
        results[arm] = m
        print(arm, {k: v for k, v in m.items() if k != "arm"}, flush=True)

    want = a.arms.split(",")
    if "bare" in want:
        ids, mask, used = pack(passes(bare, a.seed + 1), n_win)
        write("bare", ids, mask, used, {"passes": round(used / n_inst, 2), "corpus_docs": n_inst})
    if "complete" in want:
        ids, mask, used = pack(passes(complete_docs, a.seed + 2), n_win)
        write("complete", ids, mask, used, {"passes": round(used / n_inst, 2), "corpus_docs": n_inst})
    fade_all = sum((fade_docs[f] for f in LEVELS), [])
    stage_windows = [n_win // 5 + (1 if s < n_win % 5 else 0) for s in range(5)]
    if "fade_ordered" in want or "fade_shuffled" in want:
        stage_ids, stage_mask, stage_docs, used_total = [], [], [], 0
        for s, f in enumerate(LEVELS):
            taken = []
            i, m, used = pack(passes(fade_docs[f], a.seed + 10 + s), stage_windows[s], record=taken)
            stage_ids.append(i)
            stage_mask.append(m)
            stage_docs.append(taken)
            used_total += used
        if "fade_ordered" in want:
            write("fade_ordered", np.concatenate(stage_ids), np.concatenate(stage_mask), used_total,
                  {"stage_windows": stage_windows, "levels": LEVELS, "corpus_docs": len(fade_all),
                   "passes": round(used_total / len(fade_all), 2)})
        if "fade_shuffled" in want:
            flat = [d for st in stage_docs for d in st]
            random.Random(a.seed + 20).shuffle(flat)
            # the shuffled order packs slightly differently, so a few extra documents may be needed to fill the last
            # window: they come from one more shuffled pass over the same corpus
            ids, mask, used = pack(itertools.chain(flat, passes(fade_all, a.seed + 30)), n_win)
            write("fade_shuffled", ids, mask, used, {"corpus_docs": len(fade_all),
                                                     "passes": round(used / len(fade_all), 2)})
    # pass-matched controls: the fade arms' pass count over the bare / complete corpus
    fade_passes = results["fade_ordered"]["passes"] if "fade_ordered" in results else None
    if fade_passes is None and (out / "fade_ordered" / "manifest.json").exists():
        fade_passes = json.loads((out / "fade_ordered" / "manifest.json").read_text())["passes"]
    for arm, docs in (("bare_pm", bare), ("complete_pm", complete_docs)):
        if arm not in want:
            continue
        if fade_passes is None:
            raise SystemExit("pass-matched arms need fade_ordered's manifest (run the fade arms first)")
        # fade_passes passes over this corpus, packed until the documents run out, then trimmed to whole batches
        target_docs = int(round(fade_passes * n_inst))
        gen = passes(docs, a.seed + (3 if arm == "bare_pm" else 4))
        seq = [next(gen) for _ in range(target_docs)]
        bound = int(np.ceil(sum(len(d[0]) for d in seq) / WINDOW * 1.5)) + BATCH_WINDOWS
        ids, mask, _ = pack(iter(seq), bound, until_empty=True)
        nwin = max(BATCH_WINDOWS, (len(ids) // WINDOW // BATCH_WINDOWS) * BATCH_WINDOWS)
        ids, mask = ids[: nwin * WINDOW], mask[: nwin * WINDOW]
        write(arm, ids, mask, target_docs, {"passes": round(fade_passes, 2), "corpus_docs": n_inst,
                                            "matched_to": "fade_ordered passes"})
    (out / "pack_summary.json").write_text(json.dumps(
        {"seed": a.seed, "budget_tokens": a.budget_tokens * scale, "steps": steps, "windows": n_win,
         "instances": n_inst, "arms": results}, indent=1))


if __name__ == "__main__":
    main()
