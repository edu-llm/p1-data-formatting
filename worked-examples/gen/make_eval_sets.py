"""Extra evaluation sets for the trained arms, in the holdout file's schema (no generation needed to build them).

  near_transfer.jsonl  the original GSM8K question of every training family that has no AnsAug row (patterns RS and RF):
                       the arm saw only rephrased, masked or backward versions of it, never the question itself
  dev_buffer.jsonl     100 unused buffer families' original questions: a development set for the pilot run, never part
                       of training or the holdout
  gsm8k_test.jsonl     only with --gsm8k-test FILE (GSM8K test split as jsonl with question and answer fields)

usage: make_eval_sets.py OUT_DIR [--gsm8k-test FILE]
Prompts are the stored Direct form `Problem: q\\nAnswer:`; sample_eval.py --prompt-mode open strips the cue.
"""
import json
import sys
from pathlib import Path

from common import DATA, FAMILIES, read_jsonl, write_jsonl


def row(iid, fid, typ, q, gold):
    return {"instance_id": iid, "family_id": fid, "type": typ, "prompt": f"Problem: {q}\nAnswer:",
            "final_answer": gold, "question": q, "source": "gsm"}


def main(out, gsm8k_test=None):
    out = Path(out)
    fams = {f["fid"]: f for f in read_jsonl(FAMILIES)}
    train = read_jsonl(DATA / "final_train" / "train_rows.jsonl")
    slots = json.loads((DATA / "slots.json").read_text())["slots"]
    final_fids = {s["occupants"][-1] for s in slots.values()}
    assert {t["family_id"] for t in train} == final_fids, "training rows and final slot occupants differ"
    near = [row(f"{fid}:seed", fid, "GSM_Seed", fams[fid]["question"], fams[fid]["gold_raw"])
            for fid in sorted(final_fids) if "A" not in fams[fid]["pattern"]]
    used = {o for s in slots.values() for o in s["occupants"]}
    buf = sorted((f for f in fams.values() if f["split"] == "buffer" and f["fid"] not in used), key=lambda f: f["order"])
    dev = [row(f"{f['fid']}:seed", f["fid"], "GSM_Seed", f["question"], f["gold_raw"]) for f in buf[:100]]
    sets = {"near_transfer": near, "dev_buffer": dev}
    if gsm8k_test:
        test = []
        for i, r in enumerate(read_jsonl(gsm8k_test)):
            test.append(row(f"t{i:04d}", f"t{i:04d}", "GSM_Test", r["question"],
                            r["answer"].split("####")[-1].strip().replace(",", "")))
        sets["gsm8k_test"] = test
    for name, rows in sets.items():
        write_jsonl(out / f"{name}.jsonl", rows)
        print(f"{name}: {len(rows)} prompts")
    for t in train:  # no near-transfer question may appear verbatim as a training question
        assert t["question"] not in {r["question"] for r in near}, "a near-transfer question is a training question"


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[a.index("--gsm8k-test") + 1] if "--gsm8k-test" in a else None)
