"""Build the writer requests for the rewrite stage (rephrasings and SV declarative rewrites).

Each item is one MetaMath request: user message = <prompt file text> + blank line + `tail`
(system message: "Follow the given examples and answer the question."). The two holdout rephrasings of a question
were written by one leaf (written in one conversation the second is varied, similarity 0.70; written independently
the two come out nearly identical, 0.95, and we cannot set a sampling temperature).

usage: make_rewrite_items.py SUBSET OUT_JSONL
  SUBSET: dry = the stratified subset flagged "dry" in data/families.jsonl; train / holdout = the primary training /
  the holdout families; refill = the buffer families that replaced a failed slot (data/slots.json); full = train + holdout
  Writes one row per request with the request fields of data/rewrite.jsonl (item_id, fid, source, kind, prompt_file,
  tail, sv_base_text); data/rewrite.jsonl also holds each reply (writer_model, completion).
"""
import sys

from common import FAMILIES, read_jsonl, select_families, suffix, write_jsonl


def items_for(f):
    out = []
    src = f["source"]
    sfx = suffix(src)
    if f["split"] == "holdout":
        reps = [("rephrase", 0), ("rephrase", 1)]
        sv = f["sv_variant"]
    else:
        p = f["pattern"]
        reps = [("rephrase", 0)] if "R" in p else []
        sv = f["mask_variant"] if "S" in p else None
    for kind, k in reps:
        out.append({"item_id": f"{f['fid']}:rephrase{k}", "fid": f["fid"], "source": src, "kind": "rephrase",
                    "prompt_file": f"rephrase_cot_{sfx}.txt",
                    "tail": f"Question: {f['question']}\nRephrase the above question: "})
    if sv is not None:
        out.append({"item_id": f"{f['fid']}:sv_rewrite", "fid": f["fid"], "source": src, "kind": "sv_rewrite",
                    "prompt_file": f"sv_rewrite_question_prompt_{sfx}.txt",
                    "tail": f"Question: {sv['sv_clause']} The answer is {sv['sv_answer']}.\n Result: ",
                    "sv_base_text": sv["sv_base"]})
    return out


def main(subset, out_path):
    fams = select_families(subset, read_jsonl(FAMILIES))
    rows = sorted((it for f in fams for it in items_for(f)), key=lambda r: r["item_id"])
    write_jsonl(out_path, rows)
    print(f"{subset}: {len(rows)} requests -> {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
