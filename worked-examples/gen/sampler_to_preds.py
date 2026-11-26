"""Turn sampler output into the files the released scoring and analysis scripts expect.

The released scripts want one JSONL row per holdout prompt, in holdout order, with the completions in `gens`; the
shim in gen/grader/olmo_shim also wants a gold file mapping instance_id to the full gold answer.

usage: sampler_to_preds.py SAMPLES_JSONL HOLDOUT_JSONL OUT_PREDS_JSONL OUT_GOLD_JSONL [--pass-n 8]
  SAMPLES_JSONL: output of bench/sample_eval.py (one row per sample: instance_id, sample, text, ...)
Stops unless every holdout prompt has exactly pass-n samples.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

from common import read_jsonl, write_jsonl


def main(samples, holdout, out_preds, out_gold, pass_n=8):
    by = defaultdict(dict)
    for r in read_jsonl(samples):
        by[r["instance_id"]][r["sample"]] = r["text"]
    rows, gold, bad = [], [], []
    for h in read_jsonl(holdout):
        got = by.get(h["instance_id"], {})
        if sorted(got) != list(range(pass_n)):
            bad.append(h["instance_id"])
            continue
        rows.append({"instance_id": h["instance_id"], "gens": [got[k] for k in range(pass_n)]})
        gold.append({"instance_id": h["instance_id"], "gold_full": h["final_answer"]})
    if bad:
        sys.exit(f"{len(bad)} holdout prompts do not have exactly {pass_n} samples (first: {bad[:3]}); "
                 "finish the sampler run (it resumes) before scoring")
    write_jsonl(out_preds, rows)
    write_jsonl(out_gold, gold)
    print(f"wrote {len(rows)} prediction rows ({pass_n} gens each) to {out_preds} and the gold file to {out_gold}")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    n = int(sys.argv[sys.argv.index("--pass-n") + 1]) if "--pass-n" in sys.argv else 8
    if "--pass-n" in sys.argv:
        a = [x for x in a if x != str(n)]
    main(*a[:4], pass_n=n)
