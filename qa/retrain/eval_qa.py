r"""Evaluate retrained QA-formatting checkpoints (CPU or GPU).

For each checkpoint this writes, under OUT/<arm>/<phase>/<ckpt-stepN>/:

  gen_<set>_<template>.jsonl    one greedy continuation per question (up to --max-new-tokens, stopping at EOS)
                                and its grades under three readings (below)
  logprob_heldout_<prompt>.jsonl the gold answer scored against 7 same-book distractors
  summary.json                  every rate below, by set and template

Generation grades:
  orig      the paper's grader: the text of the first "Answer:" field (the continuation itself when the prompt
            ends in "Answer:"), normalized, must equal an accepted answer. A continuation with no "Answer:" field
            is unreadable under this rule; its rate is reported per template.
  native    the first line of the continuation, minus a leading label ("Answer:", "Assistant:", ...), must equal
            an accepted answer. This reads each template's own answer slot.
  contains  an accepted answer appears inside that first line.
  exact     the whole continuation (before EOS) equals an accepted answer.
Normalization: lowercase, collapse whitespace, strip edge punctuation.

Held-out results are also split by content-word containment (Section 3.2): the share of a held-out question's
non-stopword words found in the most similar training question for the same source and claim.

Log-prob readout (format-free): for each held-out question the first accepted answer and 7 distractors (the first
accepted answers of other claims from the same book, fixed by --seed) are scored after each prompt. A candidate's
score is its summed log-probability, or that minus its log-probability after the bare prompt "Answer:" (PMI).
The item is correct when the gold answer scores strictly highest; chance is 12.5%. The "cloze" prompt is the
claim sentence cut just before the answer, for claims whose sentence contains the answer.

The original six template strings were not released; TEMPLATES below are new strings written to the
paper's descriptions (Appendix D.1). Change them here if needed; the strings used are stored in summary.json.
On the released QA checkpoint (first 1,000 held-out questions), "{question}\n" gives 57.9% against 68.2% for the
standard prompt, close to the paper's 53.63% / 65.24% ratio; "Question: {question}\n" gives 68.3%, the same as standard.

Usage:
  py eval_qa.py --ckpt runs/q3_diverse_qa/continue/ckpt-step53792 [--ckpt ...] --out evals
  py eval_qa.py --summarize evals          # collect every summary.json into evals/summaries.csv
Add --limit N only for a quick smoke test (results with --limit are marked and are not the full sets).
"""
import argparse
import ast
import csv
import json
import os
import random
import re
import string
import sys
import time
from pathlib import Path

import torch
from tokenizers import Tokenizer
from transformers import DynamicCache, GPT2LMHeadModel

EOS, PAD = 100257, 100277
HERE = Path(__file__).resolve().parent

TEMPLATES = {
    "standard": "Question: {question}\nAnswer:",
    "question_only": "{question}\n",
    "chat": "User: {question}\nAssistant:",
    "prose_prefix": 'In the textbook passage that answers "{question}", the key phrase is',
    "short_answer": "Give a short answer.\nQuestion: {question}\nShort answer:",
    "answer_is": "Question: {question}\nThe answer is",
}
LOGPROB_PROMPTS = list(TEMPLATES) + ["cloze"]
PMI_PROMPT = "Answer:"
LABELS = ("answer:", "assistant:", "short answer:", "a:")
MARKERS = re.compile(r"(Question:|Answer:|User:|Assistant:|Short answer:)")

# NLTK's English stopword list (179 words), used in the paper's containment measure.
STOPWORDS = set("""i me my myself we our ours ourselves you you're you've you'll you'd your yours yourself yourselves
he him his himself she she's her hers herself it it's its itself they them their theirs themselves what which who
whom this that that'll these those am is are was were be been being have has had having do does did doing a an the
and but if or because as until while of at by for with about against between into through during before after
above below to from up down in out on off over under again further then once here there when where why how all any
both each few more most other some such no nor not only own same so than too very s t can will just don don't
should should've now d ll m o re ve y ain aren aren't couldn couldn't didn didn't doesn doesn't hadn hadn't hasn
hasn't haven haven't isn isn't ma mightn mightn't mustn mustn't needn needn't shan shan't shouldn shouldn't wasn
wasn't weren weren't won won't wouldn wouldn't""".split())
assert len(STOPWORDS) == 179, len(STOPWORDS)

EDGE = string.punctuation + "‘’“”–— \t\n"


def norm(s):
    return " ".join(s.lower().split()).strip(EDGE)


def first_field(cont, prompt):
    """Text of the first "Answer:" field, or None when there is none (the paper's grader)."""
    if prompt.rstrip().endswith("Answer:"):
        body = cont
    else:
        i = cont.find("Answer:")
        if i < 0:
            return None
        body = cont[i + len("Answer:"):]
    return MARKERS.split(body.split("\n")[0])[0]


def first_line(cont):
    lines = [l for l in cont.split("\n") if l.strip()]
    if not lines:
        return ""
    line = lines[0].strip()
    for lab in LABELS:
        if line.lower().startswith(lab):
            line = line[len(lab):]
            break
    return MARKERS.split(line)[0]


def content_words(s):
    return {w for w in re.split(r"[^0-9a-z]+", s.lower()) if w and w not in STOPWORDS}


def load_jsonl(p, limit=None):
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            out.append(json.loads(line))
            if limit and len(out) >= limit:
                break
    return out


def containment(heldout, probe):
    by_claim = {}
    for r in probe:
        by_claim.setdefault((r["source_id"], r["claim_id"]), []).append(content_words(r["question"]))
    out = {}
    for r in heldout:
        h = content_words(r["question"])
        best = 0.0
        for t in by_claim.get((r["source_id"], r["claim_id"]), []):
            if h:
                best = max(best, len(h & t) / len(h))
        out[r["evaluation_id"]] = best
    return out


def claims_table(passages_path):
    """(source_id, claim_id) -> (book_title, claim sentence, accepted answers)."""
    tab = {}
    for p in load_jsonl(passages_path):
        claims = p["claims"] if isinstance(p["claims"], list) else ast.literal_eval(p["claims"])
        for c in claims:
            tab[(p["source_id"], c["claim_id"])] = (p["book_title"], c["claim"], c["accepted_answers"])
    return tab


def build_logprob_items(heldout, claims, seed):
    by_book = {}
    for (sid, cid), (book, _, acc) in claims.items():
        by_book.setdefault(book, []).append(((sid, cid), acc[0]))
    for v in by_book.values():
        v.sort()
    items = []
    for r in heldout:
        key = (r["source_id"], r["claim_id"])
        book, claim, acc = claims[key]
        gold = r["accepted_answers"][0]
        golds = {norm(a) for a in r["accepted_answers"]}
        pool, seen = [], set(golds)
        for k, a in by_book[book]:
            if k != key and norm(a) not in seen:
                pool.append(a)
                seen.add(norm(a))
        rng = random.Random(f"{seed}:{r['evaluation_id']}")
        distract = rng.sample(pool, 7)
        cloze = None
        m = re.search(re.escape(gold), claim, flags=re.I)
        if m and m.start() > 0:
            cloze = claim[:m.start()].rstrip()
        items.append(dict(evaluation_id=r["evaluation_id"], question=r["question"], cands=[gold] + distract,
                          cloze=cloze))
    return items


class Scorer:
    def __init__(self, ckpt, tok, device, dtype):
        self.m = GPT2LMHeadModel.from_pretrained(ckpt, dtype=dtype).to(device).eval()
        self.tok, self.dev = tok, device

    def enc(self, s):
        return self.tok.encode(s, add_special_tokens=False).ids

    def _prompt_pass(self, prompts):
        L = max(map(len, prompts))
        ids = torch.full((len(prompts), L), PAD, dtype=torch.long)
        att = torch.zeros((len(prompts), L), dtype=torch.long)
        for j, p in enumerate(prompts):
            ids[j, L - len(p):] = torch.tensor(p)
            att[j, L - len(p):] = 1
        ids, att = ids.to(self.dev), att.to(self.dev)
        pos = (att.cumsum(-1) - 1).clamp(min=0)
        out = self.m.transformer(input_ids=ids, attention_mask=att, position_ids=pos, use_cache=True)
        return out, att, pos[:, -1]

    @torch.inference_mode()
    def generate(self, prompts, max_new):
        out, att, last = self._prompt_pass(prompts)
        pkv = out.past_key_values
        nxt = self.m.lm_head(out.last_hidden_state[:, -1]).argmax(-1)
        rows = list(range(len(prompts)))          # original index of each live batch row
        toks = [[] for _ in prompts]
        hit = [False] * len(prompts)
        for step in range(max_new):
            keep = []
            for j, (r, t) in enumerate(zip(rows, nxt.tolist())):
                if t == EOS:
                    hit[r] = True
                else:
                    toks[r].append(t)
                    keep.append(j)
            if step == max_new - 1 or not keep:
                break
            if len(keep) < len(rows):              # drop finished rows (greedy rows are independent)
                idx = torch.tensor(keep, device=self.dev)
                pkv.batch_select_indices(idx)
                att, last, nxt = att[idx], last[idx], nxt[idx]
                rows = [rows[j] for j in keep]
            att = torch.cat([att, torch.ones_like(att[:, :1])], 1)
            last = last + 1
            out = self.m.transformer(input_ids=nxt[:, None], past_key_values=pkv, attention_mask=att,
                                     position_ids=last[:, None], use_cache=True)
            pkv = out.past_key_values
            nxt = self.m.lm_head(out.last_hidden_state[:, -1]).argmax(-1)
        return [(self.tok.decode(t), h) for t, h in zip(toks, hit)]

    @torch.inference_mode()
    def score(self, prompts, cands, group=128):
        """prompts: list of B token lists; cands: list of B lists of K token lists. Returns B x K summed log-probs.

        Each prompt runs once; its key/value cache is then shared by its candidates, which run in groups of
        similar length so that little padding goes through the model."""
        B, K = len(cands), len(cands[0])
        out, att, last = self._prompt_pass(prompts)
        first = torch.log_softmax(self.m.lm_head(out.last_hidden_state[:, -1]).float(), -1)
        legacy = out.past_key_values.to_legacy_cache()
        flat = [(b, c) for b, cs in enumerate(cands) for c in cs]
        lp = [0.0] * len(flat)
        for j, (b, c) in enumerate(flat):
            lp[j] = float(first[b, c[0]])
        order = sorted((j for j in range(len(flat)) if len(flat[j][1]) > 1), key=lambda j: len(flat[j][1]))
        for g in batched(order, group):
            bi = torch.tensor([flat[j][0] for j in g], device=self.dev)
            C = max(len(flat[j][1]) for j in g)
            cid = torch.full((len(g), C), PAD, dtype=torch.long)
            cat_ = torch.zeros((len(g), C), dtype=torch.long)
            for r, j in enumerate(g):
                c = flat[j][1]
                cid[r, :len(c)] = torch.tensor(c)
                cat_[r, :len(c)] = 1
            cid, cat_ = cid.to(self.dev), cat_.to(self.dev)
            pkv = DynamicCache.from_legacy_cache(tuple((k[bi], v[bi]) for k, v in legacy))
            att2 = torch.cat([att[bi], cat_[:, :C - 1]], 1)
            pos = last[bi][:, None] + torch.arange(1, C, device=self.dev)[None]
            o = self.m.transformer(input_ids=cid[:, :C - 1], past_key_values=pkv, attention_mask=att2,
                                   position_ids=pos, use_cache=True)
            m = cat_[:, 1:].bool()                 # only real candidate tokens go through the output layer
            logits = self.m.lm_head(o.last_hidden_state[m]).float()
            tok_lp = logits.gather(1, cid[:, 1:][m][:, None]).squeeze(1) - torch.logsumexp(logits, -1)
            row = torch.arange(len(g), device=self.dev)[:, None].expand_as(m)[m]
            sums = torch.zeros(len(g), device=self.dev).index_add(0, row, tok_lp).tolist()
            for j, v in zip(g, sums):
                lp[j] += v
        return [lp[b * K:(b + 1) * K] for b in range(B)]


def batched(xs, n):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def write_atomic(path, rows):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def run_generation(sc, qs, tname, batch, max_new):
    tpl = TEMPLATES[tname]
    order = sorted(range(len(qs)), key=lambda i: len(sc.enc(tpl.format(question=qs[i]["question"]))))
    rows = [None] * len(qs)
    for idx in batched(order, batch):
        prompts = [tpl.format(question=qs[i]["question"]) for i in idx]
        gens = sc.generate([sc.enc(p) for p in prompts], max_new)
        for i, p, (cont, hit) in zip(idx, prompts, gens):
            acc = {norm(a) for a in qs[i]["accepted_answers"]}
            ff = first_field(cont, p)
            line = first_line(cont)
            rows[i] = dict(evaluation_id=qs[i]["evaluation_id"], continuation=cont, hit_eos=hit,
                           field=ff, readable=ff is not None, correct_orig=ff is not None and norm(ff) in acc,
                           line=line, correct_native=norm(line) in acc,
                           contains=any(a and a in norm(line) for a in acc), exact=norm(cont) in acc)
    return rows


def run_logprob(sc, items, pname, batch, pmi_base):
    rows = []
    sel = [it for it in items if pname != "cloze" or it["cloze"]]
    for chunk in batched(sel, batch):
        if pname == "cloze":
            prompts = [it["cloze"] for it in chunk]
        else:
            prompts = [TEMPLATES[pname].format(question=it["question"]).rstrip() for it in chunk]
        lp = sc.score([sc.enc(p) for p in prompts], [[sc.enc(" " + c) for c in it["cands"]] for it in chunk])
        for it, s in zip(chunk, lp):
            pmi = [a - pmi_base[c] for a, c in zip(s, it["cands"])]
            rows.append(dict(evaluation_id=it["evaluation_id"], logprob=s, pmi=pmi,
                             correct_sum=s[0] > max(s[1:]), correct_pmi=pmi[0] > max(pmi[1:])))
    return rows


def rate(rows, key):
    return sum(bool(r[key]) for r in rows) / len(rows) if rows else None


def summarize_gen(rows, cont_scores=None):
    s = dict(n=len(rows), acc_orig=rate(rows, "correct_orig"), unreadable_orig=1 - rate(rows, "readable"),
             acc_native=rate(rows, "correct_native"), contains=rate(rows, "contains"), exact=rate(rows, "exact"),
             eos=rate(rows, "hit_eos"))
    if cont_scores is not None:
        for name, lo, hi in [("lt0.5", 0, 0.5), ("0.5to0.8", 0.5, 0.8), ("ge0.8", 0.8, 9)]:
            b = [r for r in rows if lo <= cont_scores[r["evaluation_id"]] < hi]
            s[f"containment_{name}"] = dict(n=len(b), acc_orig=rate(b, "correct_orig"),
                                            acc_native=rate(b, "correct_native"))
    return s


def ckpt_name(ckpt):
    p = Path(ckpt).resolve()
    return Path(*p.parts[-3:])


def evaluate(a, ckpt, tok, data):
    out = a.out / ckpt_name(ckpt)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sc = Scorer(ckpt, tok, a.device, torch.float32 if a.fp32 else torch.bfloat16)
    summ = dict(checkpoint=str(Path(ckpt).resolve()), templates=TEMPLATES, max_new_tokens=a.max_new_tokens,
                limit=a.limit, seed=a.seed, generation={}, logprob={})
    for set_name in a.sets:
        qs = data[set_name]
        for tname in a.templates:
            f = out / f"gen_{set_name}_{tname}.jsonl"
            if f.exists() and not a.overwrite:
                rows = load_jsonl(f)
            else:
                t = time.time()
                rows = run_generation(sc, qs, tname, a.batch, a.max_new_tokens)
                write_atomic(f, rows)
                print(f"  {set_name}/{tname}: {len(rows)} in {time.time() - t:.0f} s", flush=True)
            summ["generation"][f"{set_name}/{tname}"] = summarize_gen(
                rows, data["containment"] if set_name == "heldout" else None)
    if a.logprob:
        items = data["lp_items"]
        cands = sorted({c for it in items for c in it["cands"]})
        pmi_base = {}
        for chunk in batched(cands, a.batch):
            s = sc.score([sc.enc(PMI_PROMPT)] * len(chunk), [[sc.enc(" " + c)] for c in chunk])
            pmi_base.update({c: v[0] for c, v in zip(chunk, s)})
        for pname in a.logprob_prompts:
            f = out / f"logprob_heldout_{pname}.jsonl"
            if f.exists() and not a.overwrite:
                rows = load_jsonl(f)
            else:
                t = time.time()
                rows = run_logprob(sc, items, pname, a.batch, pmi_base)
                write_atomic(f, rows)
                print(f"  logprob/{pname}: {len(rows)} in {time.time() - t:.0f} s", flush=True)
            summ["logprob"][pname] = dict(n=len(rows), acc_sum=rate(rows, "correct_sum"),
                                          acc_pmi=rate(rows, "correct_pmi"))
    summ["elapsed_s"] = time.time() - t0
    (out / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(f"{ckpt_name(ckpt)} done in {summ['elapsed_s'] / 60:.1f} min -> {out}", flush=True)
    for k, v in summ["generation"].items():
        print(f"  {k:28s} orig {v['acc_orig']:.4f}  unreadable {v['unreadable_orig']:.4f}  "
              f"native {v['acc_native']:.4f}  contains {v['contains']:.4f}")
    for k, v in summ["logprob"].items():
        print(f"  logprob {k:20s} n {v['n']}  sum {v['acc_sum']:.4f}  pmi {v['acc_pmi']:.4f}")


def collect(root):
    rows = []
    for f in sorted(Path(root).rglob("summary.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        name = str(f.parent.relative_to(root))
        for k, v in s["generation"].items():
            rows.append(dict(checkpoint=name, kind="generation", item=k, n=v["n"], acc_orig=v["acc_orig"],
                             unreadable_orig=v["unreadable_orig"], acc_native=v["acc_native"],
                             contains=v["contains"], exact=v["exact"], limit=s["limit"]))
        for k, v in s["logprob"].items():
            rows.append(dict(checkpoint=name, kind="logprob", item=k, n=v["n"], acc_sum=v["acc_sum"],
                             acc_pmi=v["acc_pmi"], limit=s["limit"]))
    keys = ["checkpoint", "kind", "item", "n", "acc_orig", "unreadable_orig", "acc_native", "contains", "exact",
            "acc_sum", "acc_pmi", "limit"]
    with open(Path(root) / "summaries.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {Path(root) / 'summaries.csv'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ckpt", action="append", default=[])
    ap.add_argument("--out", type=Path, default=HERE / "evals")
    ap.add_argument("--data", type=Path, default=HERE / "data")
    ap.add_argument("--tokenizer-dir", type=Path, default=HERE / "tokenizer")
    ap.add_argument("--sets", default="heldout,probe")
    ap.add_argument("--templates", default=",".join(TEMPLATES))
    ap.add_argument("--no-logprob", dest="logprob", action="store_false")
    ap.add_argument("--logprob-prompts", default=",".join(LOGPROB_PROMPTS))
    ap.add_argument("--max-new-tokens", type=int, default=64)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--fp32", action="store_true", default=True)
    ap.add_argument("--bf16", dest="fp32", action="store_false")
    ap.add_argument("--seed", type=int, default=20261125)
    ap.add_argument("--limit", type=int, default=None, help="smoke test only: first N questions per set")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--summarize", type=Path)
    a = ap.parse_args()
    if a.summarize:
        return collect(a.summarize)
    if not a.ckpt:
        ap.error("--ckpt is required")
    a.sets = a.sets.split(",")
    a.templates = a.templates.split(",")
    a.logprob_prompts = a.logprob_prompts.split(",")
    assert set(a.templates) <= set(TEMPLATES) and set(a.logprob_prompts) <= set(LOGPROB_PROMPTS)
    if a.limit:
        a.out = a.out.with_name(a.out.name + f"_limit{a.limit}")
        print(f"SMOKE TEST: first {a.limit} questions per set; outputs go to {a.out}", flush=True)
    torch.set_num_threads(a.threads)
    tok = Tokenizer.from_file(str(a.tokenizer_dir / "tokenizer.json"))
    heldout = load_jsonl(a.data / "heldout_questions.jsonl")
    probe = load_jsonl(a.data / "training_probe_questions.jsonl")
    assert len(heldout) == 10556 and len(probe) == 21108, (len(heldout), len(probe))  # 54-title data
    cont = containment(heldout, probe)
    print(f"containment >= 0.5: {sum(v >= 0.5 for v in cont.values())}, >= 0.8: "
          f"{sum(v >= 0.8 for v in cont.values())} of {len(cont)} (54-title data: 8,962 and 2,233)", flush=True)
    data = dict(heldout=heldout[:a.limit] if a.limit else heldout, probe=probe[:a.limit] if a.limit else probe,
                containment=cont)
    if a.logprob:
        claims = claims_table(a.data / "passages.jsonl")
        data["lp_items"] = build_logprob_items(data["heldout"], claims, a.seed)
    for c in a.ckpt:
        evaluate(a, c, tok, data)


if __name__ == "__main__":
    sys.exit(main())
