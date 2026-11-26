"""One-pass holdout sampler for the worked-example eval, CPU, any HF Llama-format checkpoint.

Protocol: 8 samples per prompt at temperature 0.7 and top-p 0.95. A sample ends at the first newline
after non-blank text (the end of its answer line), at end-of-text, or at the final cap (default 128
new tokens). Each prompt is read once and its KV cache copied 8 times; finished samples leave the batch.

Prompts are sorted by length and cut into chunks by a KV-cache budget (sequences x padded width), so
short-prompt chunks are large and long-prompt chunks are small. Each chunk is appended to OUT_JSONL as
soon as it finishes; a rerun skips chunks that are already complete. Each chunk is seeded from its
index, so results do not depend on whether the run was interrupted.

usage: sample_eval.py LLAMA_DIR HOLDOUT_JSONL OUT_JSONL [--n N] [--cap 128] [--max-prompts 128]
                      [--kv-budget 150000] [--threads 8] [--seed 0]
"""
import argparse
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import torch
from tokenizers import Tokenizer
from transformers import AutoModelForCausalLM

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("llama_dir")
ap.add_argument("holdout")
ap.add_argument("out")
ap.add_argument("--n", type=int, default=0, help="random subset of this many prompts (timing tests only); 0 = all")
ap.add_argument("--cap", type=int, default=128)
ap.add_argument("--max-prompts", type=int, default=128)
ap.add_argument("--kv-budget", type=int, default=150_000, help="max sequences x padded width per chunk (131 KB each)")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--prompt-mode", choices=["direct", "open"], default="direct",
                help="direct: 'Problem: q\\nAnswer:' as stored; open: 'Problem: q\\n', the model chooses its format")
ap.add_argument("--stop", choices=["newline", "rules", "eos"], default="newline",
                help="newline: end a sample at the first newline after text (direct); rules (open): end at EOS, at a "
                     "line opening another problem (Problem:, Question:, Q:), at the end of the line holding the "
                     "first answer marker (####, Answer:, The answer is), or when a complete line has appeared "
                     "three times; eos: only EOS or the cap, so stop rules can be tried offline on the full "
                     "generations")
ap.add_argument("--chunk-range", default=None, metavar="FIRST:LAST",
                help="only run chunks FIRST to LAST (1-based, inclusive), so two processes can split one holdout "
                     "between them, each writing its own OUT file (the sample files are concatenated afterwards)")
ap.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
ap.add_argument("--dtype", choices=["float32", "bfloat16"], default="float32")
args = ap.parse_args()
torch.set_num_threads(args.threads)
DEV = torch.device(args.device)
K, EOS, PAD = 8, 50279, 1

tok = Tokenizer.from_file(f"{args.llama_dir}/tokenizer.json")
model = AutoModelForCausalLM.from_pretrained(args.llama_dir, dtype=getattr(torch, args.dtype)).eval().to(DEV)
rows = [json.loads(line) for line in open(args.holdout, encoding="utf-8")]
if args.n:
    random.Random(0).shuffle(rows)
    rows = rows[: args.n]
for r in rows:
    if args.prompt_mode == "open":
        assert r["prompt"].endswith("\nAnswer:"), r["prompt"][-20:]
        r["prompt"] = r["prompt"][: -len("Answer:")]
    r["ids"] = tok.encode(r["prompt"], add_special_tokens=False).ids
rows.sort(key=lambda r: (len(r["ids"]), r["instance_id"]))

chunks, i = [], 0
while i < len(rows):
    j = i + 1
    while j < len(rows) and (j + 1 - i) <= args.max_prompts and (j + 1 - i) * K * len(rows[j]["ids"]) <= args.kv_budget:
        j += 1
    chunks.append((i, j))
    i = j

out_path = Path(args.out)
done = set()
if out_path.exists():
    # a prompt counts as done only with all K samples written (a chunk writes its samples after it finishes, so a
    # crash mid-write can leave fewer); done prompts are skipped one by one, so an arm can resume with a different
    # --max-prompts or --kv-budget (samples are seeded per prompt and sample, so chunking does not change them)
    seen = Counter(json.loads(line)["instance_id"] for line in open(out_path, encoding="utf-8") if line.strip())
    done = {iid for iid, n in seen.items() if n >= K}
print(f"{len(rows)} prompts in {len(chunks)} chunks (largest {max(j - i for i, j in chunks)} prompts), "
      f"cap {args.cap}, {len(done)} prompts already done", flush=True)


def seed_for(instance_id, k):
    """One generator per (prompt, sample): a rerun reproduces every sample whatever the chunking or the device."""
    h = int.from_bytes(__import__("hashlib").sha256(f"{args.seed}:{instance_id}:{k}".encode()).digest()[:8], "little")
    return torch.Generator(device="cpu").manual_seed(h)


def sample(logits, gens):
    """logits: (rows, vocab); gens: one torch.Generator per row."""
    probs = torch.softmax(logits.float() / 0.7, dim=-1)
    sp, si = probs.sort(dim=-1, descending=True)
    sp[(sp.cumsum(-1) - sp) > 0.95] = 0
    sp, si = sp.cpu(), si.cpu()
    pick = torch.cat([torch.multinomial(sp[i:i + 1], 1, generator=g) for i, g in enumerate(gens)])
    return si.gather(-1, pick).to(logits.device)


ANSWER = __import__("re").compile(r"####|Answer:|The answer is:?")
NEW_PROBLEM = __import__("re").compile(r"(?m:^(Problem|Question|Q)\s*\d*\s*[:.)])")


def stop_reason(gen):
    if gen[-1] == EOS:
        return "eos"
    if args.stop == "newline" and "\n" in tok.decode(gen).lstrip():
        return "newline"
    if args.stop == "rules":
        text = tok.decode(gen)
        if NEW_PROBLEM.search(text):  # another problem is being written: Problem:, Question: or Q: opening a line
            return "problem"
        m = ANSWER.search(text)
        if m and "\n" in text[m.end():].lstrip(" "):  # the line holding the first answer marker is complete
            return "answer"
        lines = [ln for ln in text.split("\n")[:-1] if ln.strip()]  # complete lines only
        if lines and Counter(lines)[lines[-1]] >= 3:  # a line seen for the third time, anywhere in the sample
            return "repeat"
    return "cap" if len(gen) >= args.cap else None


t_start, t_prefill, n_done_now = time.perf_counter(), 0.0, 0
with open(out_path, "a", encoding="utf-8") as out:
    for ci, (c0, c1) in enumerate(chunks):
        if args.chunk_range:
            first, last = (int(x) for x in args.chunk_range.split(":"))
            if not first <= ci + 1 <= last:
                continue
        batch = [r for r in rows[c0:c1] if r["instance_id"] not in done]
        if not batch:
            continue
        gens_all = [seed_for(r["instance_id"], k) for r in batch for k in range(K)]
        width = max(len(r["ids"]) for r in batch)
        ids = torch.full((len(batch), width), PAD)
        mask = torch.zeros((len(batch), width), dtype=torch.long)
        for j, r in enumerate(batch):  # left-pad
            ids[j, width - len(r["ids"]):] = torch.tensor(r["ids"])
            mask[j, width - len(r["ids"]):] = 1
        ids, mask = ids.to(DEV), mask.to(DEV)
        pos = (mask.cumsum(-1) - 1).clamp(min=0)
        tc = time.perf_counter()
        with torch.no_grad():
            out_m = model(input_ids=ids, attention_mask=mask, position_ids=pos, use_cache=True, logits_to_keep=1)
            t_prefill += time.perf_counter() - tc
            past = out_m.past_key_values
            past.batch_repeat_interleave(K)
            mask, last = mask.repeat_interleave(K, 0), pos[:, -1].repeat_interleave(K, 0)
            gen, why = [[] for _ in range(len(batch) * K)], {}
            active, steps = list(range(len(batch) * K)), 0
            nxt = sample(out_m.logits[:, -1].repeat_interleave(K, 0), [gens_all[a] for a in active])
            while True:
                for a, t in zip(active, nxt[:, 0].tolist()):
                    gen[a].append(t)
                keep = []
                for row, a in enumerate(active):
                    reason = stop_reason(gen[a])
                    if reason:
                        why[a] = reason
                    else:
                        keep.append(row)
                if not keep:
                    break
                if len(keep) < len(active):
                    idx = torch.tensor(keep, device=DEV)
                    past.batch_select_indices(idx)
                    mask, last, nxt = mask[idx], last[idx], nxt[idx]
                    active = [active[r] for r in keep]
                mask = torch.cat([mask, torch.ones((len(active), 1), dtype=mask.dtype, device=DEV)], dim=1)
                last = last + 1
                out_m = model(input_ids=nxt, attention_mask=mask, position_ids=last[:, None],
                              past_key_values=past, use_cache=True)
                nxt = sample(out_m.logits[:, -1], [gens_all[a] for a in active])
                steps += 1
        for j, r in enumerate(batch):
            for k in range(K):
                a = j * K + k
                out.write(json.dumps({"instance_id": r["instance_id"], "type": r.get("type"), "sample": k,
                                      "prompt_tokens": len(r["ids"]), "new_tokens": len(gen[a]), "stop": why[a],
                                      "ids": gen[a], "text": tok.decode(gen[a])}, ensure_ascii=False) + "\n")
        out.flush()
        n_done_now += len(batch)
        el = time.perf_counter() - t_start
        print(f"chunk {ci + 1}/{len(chunks)}: {len(batch)} prompts, width {width}, {steps + 1} steps, "
              f"{el:.0f} s elapsed, {el / n_done_now * 1000:.0f} ms/prompt so far", flush=True)

total = time.perf_counter() - t_start
res = [json.loads(line) for line in open(out_path, encoding="utf-8")]
if n_done_now:
    print(f"\nthis run: {n_done_now} prompts in {total:.0f} s = {total / n_done_now * 1000:.0f} ms/prompt "
          f"(prompt reading {t_prefill / n_done_now * 1000:.0f} ms/prompt); all 39,155 prompts ~ "
          f"{total / n_done_now * 39155 / 3600:.1f} h")
print("stops:", dict(Counter(r["stop"] for r in res)), "| samples", len(res))
