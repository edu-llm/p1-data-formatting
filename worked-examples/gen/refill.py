"""Slots and buffer replacement for the training set.

A slot is one primary training family. Its occupant is the family currently filling it. After a round has been
answered, filtered and judged, every occupant is checked. A slot whose occupant failed gets the next unused buffer
family with the same pattern (so the type totals 3,333 / 3,333 / 1,667 / 1,667 hold). The replacements are
appended to the slot's occupants in <state-dir>/slots.json, which is also where the item builders find them
(subset refill = every non-primary occupant).

Row policy (the user's decision, 2026-11-01: drop slips): a row passes only if its reply matched the gold, is not
damaged by shell expansion, has a final answer line and at least 2 steps, and neither judge called it a slip or an error.
A family passes if all the rows its pattern needs pass. Missing replies or judgments make it "pending", not failed,
unless --final is given.

usage: refill.py [--final] [--state-dir DIR]
  reads data/answer.jsonl (the answer stage's rows, from filter_answers.py) and data/judge.jsonl (both judges' verdicts)
"""
import json
import sys
from collections import Counter
from pathlib import Path

from common import DATA, FAMILIES, read_jsonl

KIND = {"A": "ansaug", "R": "rephrase0", "S": "sv", "F": "fobar"}


def row_status(r, judge):
    """-> (status, reason): status in ok / fail / pending."""
    if r.get("corrupt"):
        return "fail", "corrupt_reply"
    if not r["match"]:
        return "fail", "answer_mismatch"
    if not r["has_answer_line"]:
        return "fail", "no_answer_line"
    if len(r["steps"]) < 2:
        return "fail", "under_2_steps"
    j = judge.get(r["row_id"])
    if j is None:
        return "pending", "not_judged"
    if j["drop_slip_or_error"]:
        return "fail", "judge_error" if j["drop_error"] else "judge_slip"
    return "ok", ""


def load_records():
    """-> (answer rows by row_id, judge records by instance_id)."""
    rows = {r["row_id"]: r for r in read_jsonl(DATA / "answer.jsonl")}
    judge = {j["instance_id"]: j for j in read_jsonl(DATA / "judge.jsonl")}
    return rows, judge


def main(final=False, state_dir=None):
    state = Path(state_dir) if state_dir else DATA
    state.mkdir(parents=True, exist_ok=True)
    rows, judge = load_records()
    fams = {f["fid"]: f for f in read_jsonl(FAMILIES)}
    slots_path = state / "slots.json"
    if slots_path.exists():
        slots = json.loads(slots_path.read_text())
    else:  # slots = the primary training families that have rows in any round (a holdout-only round has none)
        train_fids = sorted({r["fid"] for r in rows.values() if fams[r["fid"]]["split"] == "train"})
        if not train_fids:
            print("no training rows yet, so there are no slots to check (run the train round first)")
            return
        slots = {"slots": {f: {"pattern": fams[f]["pattern"], "occupants": [f]} for f in train_fids}, "refills": 0}
    used = {o for s in slots["slots"].values() for o in s["occupants"]}
    pool = {}
    for f in sorted((f for f in fams.values() if f["split"] == "buffer"), key=lambda f: f["order"]):
        if f["fid"] not in used:
            pool.setdefault(f["pattern"], []).append(f["fid"])

    stats, reasons, replace = Counter(), Counter(), []
    for sid, s in slots["slots"].items():
        occ = s["occupants"][-1]
        need = [KIND[c] for c in s["pattern"]]
        st = "ok"
        for k in need:
            r = rows.get(f"{occ}:{k}")
            if r is None:
                this, why = ("fail", "missing_reply") if final else ("pending", "missing_reply")
            else:
                this, why = row_status(r, judge)
                if this == "pending" and final:
                    this = "fail"
            if this == "fail":
                st, reasons[why] = "fail", reasons[why] + 1
            elif this == "pending" and st != "fail":
                st = "pending"
        stats[st] += 1
        if st == "fail":
            if pool.get(s["pattern"]):
                new = pool[s["pattern"]].pop(0)
                s["occupants"].append(new)
                replace.append(new)
            else:
                stats["no_buffer_left"] += 1
    print(f"{len(slots['slots'])} slots: ok {stats['ok']}, pending {stats['pending']}, failed {stats['fail']}"
          f" (replaced from buffer {len(replace)}, no buffer left {stats['no_buffer_left']})")
    print("failure reasons (rows):", dict(reasons))
    if replace:
        slots["refills"] += 1
        print(f"{len(replace)} buffer families added to the slots (build with: make_rewrite_items.py refill); patterns:",
              dict(Counter(fams[f]['pattern'] for f in replace)))
    slots_path.write_text(json.dumps(slots, indent=0))
    left = {p: len(v) for p, v in pool.items()}
    print("buffer left per pattern:", left)


if __name__ == "__main__":
    args = sys.argv[1:]
    sd = args[args.index("--state-dir") + 1] if "--state-dir" in args else None
    main("--final" in args, sd)
