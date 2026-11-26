"""Assemble the final training set from the slots (see refill.py).

For each slot the last occupant must have all its rows passing (refill.py's policy). The rows become the training
instances; pack_arms.py renders and tokenizes them into the arms.

usage: assemble_train.py [--state-dir DIR] [--out DIR] [--partial]
  --partial: use only the slots that are ready and report the rest (for dry runs); without it any slot that is
  not ready is an error.
Writes <out>/train_rows.jsonl and <out>/train_summary.json.
"""
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

from common import DATA, write_jsonl
from refill import KIND, load_records, row_status

TYPE = {"ansaug": "GSM_AnsAug", "rephrase0": "GSM_Rephrased", "sv": "GSM_SV", "fobar": "GSM_FOBAR"}


def norm(q):
    return " ".join(q.lower().split())


def main(state_dir=None, out_dir=None, partial=False):
    state = Path(state_dir) if state_dir else DATA
    out = Path(out_dir) if out_dir else DATA / "final"
    rows, judge = load_records()
    slots = json.loads((state / "slots.json").read_text())["slots"]
    inst, not_ready = [], []
    for sid, s in sorted(slots.items()):
        occ = s["occupants"][-1]
        got = []
        for c in s["pattern"]:
            r = rows.get(f"{occ}:{KIND[c]}")
            st_, _ = row_status(r, judge) if r else ("pending", "")
            if st_ != "ok":
                got = None
                break
            got.append(r)
        if got is None:
            not_ready.append(sid)
        else:
            inst += got
    if not_ready and not partial:
        sys.exit(f"{len(not_ready)} slots are not ready (first: {not_ready[:5]}); run refill.py and finish the replacements, "
                 "or pass --partial")
    train = [{"instance_id": r["row_id"], "family_id": r["fid"], "type": TYPE[r["kind"]], "question": r["question"],
              "steps": r["steps"], "final_answer": r["gold"], "writer_model": r.get("writer_model"),
              "seed_question": r["seed_question"]} for r in inst]
    # checks
    qs = Counter(norm(t["question"]) for t in train)
    dups = [q for q, c in qs.items() if c > 1]
    assert not dups, f"{len(dups)} duplicate training questions, e.g. {dups[0][:80]}"
    assert len({t["instance_id"] for t in train}) == len(train)
    write_jsonl(out / "train_rows.jsonl", train)
    types = Counter(t["type"] for t in train)
    summary = {"slots": len(slots), "slots_not_ready": len(not_ready), "families": len({t["family_id"] for t in train}),
               "instances": len(train), "by_type": dict(types),
               "steps_per_solution_median": st.median(len(t["steps"]) for t in train) if train else None}
    (out / "train_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[a.index("--state-dir") + 1] if "--state-dir" in a else None,
         a[a.index("--out") + 1] if "--out" in a else None, "--partial" in a)
