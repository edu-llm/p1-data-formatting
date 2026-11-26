"""Build per-prompt LLM-grading items: one item per (run, holdout prompt) with the gold and the run's 8 samples.

Each item holds the problem, the gold, the condition and the 8 replies shuffled (per item, seeded) and labeled A to H,
with a cut_off flag for replies stopped at the length cap. The judge sees no run or arm name: item ids are hashes, and
the key (run, instance_id, label -> sample index) is written only to <out-dir>/all_items.jsonl, never to the batches.
Items from all runs are shuffled together and written as <out-dir>/batch_NNN.jsonl. Prompt:
leaf_instructions/grade_prompt_8samples.md; leaf instructions: leaf_instructions/grade_judge.md.

usage: make_grade8_items.py --holdout holdout_bare.jsonl --out-dir items/NAME RUN=samples.jsonl:direct|open [...]
                            [--batch-size 25] [--batches N] [--seed 0]
  Use --batch-size 25 for direct items and about 8 for open items (open replies are up to 512 tokens each).
"""
import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

LABELS = "ABCDEFGH"


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def question(prompt):
    q = prompt[len("Problem:"):] if prompt.startswith("Problem:") else prompt
    q = q[: -len("Answer:")] if q.rstrip().endswith("Answer:") else q
    return q.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="RUN=samples.jsonl:direct|open")
    ap.add_argument("--holdout", required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--batch-size", type=int, default=25)
    ap.add_argument("--batches", type=int, default=0, help="write only this many batches (pilot); 0 = all")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    hold = {h["instance_id"]: h for h in read_jsonl(a.holdout)}
    items, counts = [], {}
    for spec in a.runs:
        run, rest = spec.split("=", 1)
        path, mode = rest.rsplit(":", 1)
        by = defaultdict(dict)
        for r in read_jsonl(path):
            by[r["instance_id"]][r["sample"]] = r
        n = 0
        for iid, h in hold.items():
            got = by.get(iid)
            if not got:
                continue
            assert sorted(got) == list(range(8)), (run, iid, sorted(got))
            order = list(range(8))
            random.Random(f"{a.seed}:{run}:{iid}").shuffle(order)
            item_id = "g" + hashlib.sha256(f"{run}:{iid}".encode()).hexdigest()[:16]
            items.append({"item_id": item_id, "run": run, "instance_id": iid, "condition": mode,
                          "problem": question(h["prompt"]), "gold": h["final_answer"],
                          "key": {LABELS[j]: k for j, k in enumerate(order)},
                          "samples": [{"label": LABELS[j], "reply": got[k]["text"], "cut_off": got[k].get("stop") == "cap"}
                                      for j, k in enumerate(order)]})
            n += 1
        counts[run] = n
        print(f"{run}: {n} prompts", flush=True)
    random.Random(a.seed).shuffle(items)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    with open(a.out_dir / "all_items.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    nb = (len(items) + a.batch_size - 1) // a.batch_size
    write = nb if not a.batches else min(a.batches, nb)
    fields = ("item_id", "problem", "gold", "condition", "samples")
    for b in range(write):
        with open(a.out_dir / f"batch_{b:03d}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for it in items[b * a.batch_size:(b + 1) * a.batch_size]:
                f.write(json.dumps({k: it[k] for k in fields}, ensure_ascii=False) + "\n")
    man = {"runs": counts, "items": len(items), "batch_size": a.batch_size, "batches_total": nb,
           "batches_written": write, "seed": a.seed}
    (a.out_dir / "manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(man))


if __name__ == "__main__":
    main()
