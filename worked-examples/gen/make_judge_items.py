"""Build the judge items from the rows that passed MetaMath's answer filter.

Item fields: instance_id, type, original_question, gsm8k_solution, problem, solution.
`solution` is exactly what a training document would show: numbered steps (the reply lines before the final answer
line, no number stripping) then "Answer: <gold>". Eligible rows: the reply parsed to the gold, has a final "The answer
is"/"The value of" line, is not flagged `corrupt`, and has at least 2 steps; the original questions of holdout families
are not judged. GSM8K rows are judged with leaf_instructions/judge_prompt_gsm.md and MATH rows (type MATH_*) with
leaf_instructions/judge_prompt_math.md. The judges read batches of about 25 items, no two from one family (a judge that
has just judged one row of a family should not see its sibling's problem and verdict).

usage: make_judge_items.py ANSWER_JSONL OUT_JSONL
  ANSWER_JSONL: data/answer.jsonl. Writes one item per eligible row, in instance_id order.
"""
import sys
from collections import Counter

from common import read_jsonl, write_jsonl

TYPE = {"ansaug": "GSM_AnsAug", "rephrase0": "GSM_Rephrased", "rephrase1": "GSM_Rephrased", "sv": "GSM_SV",
        "fobar": "GSM_FOBAR"}


def render_solution(steps, gold):
    return "\n".join(f"{i + 1}. {s}" for i, s in enumerate(steps)) + f"\nAnswer: {gold}"


def main(answer_path, out_path):
    items, drop = [], Counter()
    for r in read_jsonl(answer_path):
        if r["split"] == "holdout" and r["kind"] == "ansaug":
            drop["holdout_original"] += 1  # the original questions enter the holdout without verification or judging
        elif r.get("corrupt"):
            drop["corrupt_reply"] += 1
        elif not r["match"]:
            drop["answer_mismatch"] += 1
        elif not r["has_answer_line"]:
            drop["no_answer_line"] += 1
        elif len(r["steps"]) < 2:
            drop["under_2_steps"] += 1
        else:
            kind = TYPE[r["kind"]]
            items.append({"instance_id": r["row_id"], "type": kind.replace("GSM_", "MATH_") if r["source"] == "math" else kind,
                          "original_question": r["seed_question"], "gsm8k_solution": r["seed_solution"],
                          "problem": r["question"], "solution": render_solution(r["steps"], r["gold"])})
    items.sort(key=lambda i: i["instance_id"])
    write_jsonl(out_path, items)
    print(f"{len(items)} judge items -> {out_path}; not judged: {dict(drop)}")
    print("by type:", dict(Counter(i["type"] for i in items)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
