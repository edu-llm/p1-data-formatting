"""Turn grade8 LLM-judge outputs into per-prompt rows in the form score_parallel.py writes (--out), one file per run.

For each judged item (one run, one holdout prompt, 8 samples labeled A to H) the judge's per-sample grades are mapped
back to sample indices through the item key in <items>/all_items.jsonl. Per prompt:
  any_correct  Pass@N: at least one sample graded correct
  ratio        PassRatio@N: fraction of samples graded correct
  maj          maj@N: the most common judge-stated answer (normalized with score_samples.answer_key; null answers do not
               vote; ties go to the answer of the lowest sample index), correct if the judge graded the lowest-index
               sample with that answer correct
  gold_issue   whether the judge flagged the gold answer
family_id and type come from the holdout file, so analyze_arms.py and arm_summary.py read these rows unchanged.
Every batch must be complete, with each item exactly once, labels A to H and grades correct/incorrect; anything else
is an error, not a skip.

usage: judge_per_prompt.py --holdout holdout_bare.jsonl --run-name sonnet --out-dir DIR ITEMS_DIR [ITEMS_DIR ...]
  writes DIR/<run>_<condition>_judge.jsonl
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

WE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WE / "gen"))
sys.path.insert(0, str(WE / "gen" / "grader"))
from score_samples import answer_key  # noqa: E402

LABELS = list("ABCDEFGH")


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("items_dirs", nargs="+")
    ap.add_argument("--holdout", required=True)
    ap.add_argument("--run-name", default="sonnet")
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()
    hold = {h["instance_id"]: h for h in read_jsonl(a.holdout)}
    per = defaultdict(list)
    for d in a.items_dirs:
        items = {it["item_id"]: it for it in read_jsonl(WE / "items" / d / "all_items.jsonl")}
        seen = set()
        for bf in sorted((WE / "items" / d).glob("batch_*.jsonl")):
            want = [r["item_id"] for r in read_jsonl(bf)]
            got = read_jsonl(WE / "out" / d / a.run_name / bf.name)
            ids = [o["item_id"] for o in got]
            assert sorted(ids) == sorted(want), (d, bf.name, "items differ from the batch")
            for o in got:
                it = items[o["item_id"]]
                g = {x["label"]: x for x in o["grades"]}
                assert sorted(g) == LABELS, (d, o["item_id"], "labels")
                assert all(x["grade"] in ("correct", "incorrect") for x in g.values()), (d, o["item_id"], "grade")
                by_idx = sorted((it["key"][lab], g[lab]) for lab in LABELS)
                flags = [x["grade"] == "correct" for _, x in by_idx]
                stated = [x.get("stated_answer") for _, x in by_idx]
                keys = [answer_key(str(s)) if s not in (None, "") else None for s in stated]
                votes = Counter(k for k in keys if k is not None)
                maj = False
                if votes:
                    top = max(votes.values())
                    first = min(i for i, k in enumerate(keys) if k is not None and votes[k] == top)
                    maj = flags[first]
                h = hold[it["instance_id"]]
                per[(it["run"], it["condition"])].append(
                    {"instance_id": it["instance_id"], "family_id": h["family_id"], "type": h["type"], "n": len(flags),
                     "any_correct": any(flags), "ratio": sum(flags) / len(flags), "maj": maj,
                     "answered": sum(k is not None for k in keys) / len(keys),
                     "gold_issue": bool(o.get("gold_issue"))})
                seen.add(o["item_id"])
        assert seen == set(items), (d, len(items) - len(seen), "items never judged")
    a.out_dir.mkdir(parents=True, exist_ok=True)
    for (run, cond), rows in sorted(per.items()):
        assert len({r["instance_id"] for r in rows}) == len(rows), (run, cond, "duplicate prompt")
        rows.sort(key=lambda r: r["instance_id"])
        p = a.out_dir / f"{run}_{cond}_judge.jsonl"
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        n = len(rows)
        print(f"{run:14s} {cond:6s} n={n:5d}  Pass@N {100 * sum(r['any_correct'] for r in rows) / n:6.2f}%  "
              f"PassRatio@N {100 * sum(r['ratio'] for r in rows) / n:6.2f}%  maj@N {100 * sum(r['maj'] for r in rows) / n:6.2f}%  "
              f"gold_issue {sum(r['gold_issue'] for r in rows)}  -> {p.name}")


if __name__ == "__main__":
    main()
