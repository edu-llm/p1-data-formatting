"""Build the writer items for the answer stage from the rewrite stage's outputs.

Rows (one request each; MetaMath's request format, see make_rewrite_items.py):
  ansaug     seed question, ansaug_cot prompt                       gold = seed answer
  rephrase0/1 rephrased question (rewrite output), ansaug_cot prompt  gold = seed answer
              (MetaMath answers rephrased questions with the AnsAug prompt)
  sv         masked question + declarative rewrite + "What is the value of unknown variable x?",
             sv_cot prompt                                           gold = masked value
  fobar      masked question + "If we know the answer to the above question is <seed answer>, what is the
             value of unknown variable x?", fobar_cot prompt         gold = masked value
Training families get the rows their pattern calls for; holdout families get all of them (the answers
only verify the rewrites). The writer sees only `prompt_file` and `tail`, never the gold. The writer was given
one request per leaf for training rows and one per leaf for holdout rows, and a family's rows never shared a leaf
(answers to one family in one conversation came out as copies in the first dry run).

usage: make_answer_items.py SUBSET OUT_JSONL
  SUBSET as in make_rewrite_items.py. Reads the rewrites from data/rewrite.jsonl and writes one row per request:
  the request fields of data/answer.jsonl (row_id ... masked_token), without the reply.
"""
import sys
from collections import Counter

from common import DATA, FAMILIES, read_jsonl, select_families, suffix, write_jsonl


def clean_reply(s):
    return " ".join(s.strip().split()) if s else ""


def rows_for(f, rewrites):
    src, sfx = f["source"], suffix(f["source"])
    var = "x" if src == "gsm" else "$X$"
    special = "" if src == "gsm" else "### "
    split_ans = "The answer is"
    split_val = f"The value of {'x' if src == 'gsm' else '$X$'} is"
    train = f["split"] != "holdout"
    p = f["pattern"]
    out, missing = [], []

    def add(kind, question, prompt_file, gold, split_str, mask=None):
        out.append({"row_id": f"{f['fid']}:{kind}", "fid": f["fid"], "split": f["split"], "source": src, "kind": kind,
                    "pattern": p, "question": question, "prompt_file": prompt_file,
                    "tail": f"Question: {question}\nA: Let's think step by step.\n",
                    "gold": gold, "split_str": split_str, "seed_question": f["question"],
                    "seed_answer": f["answer"], "seed_solution": f["answer_detail"],
                    "masked_token": (mask or {}).get("inverse_question_answer")})

    if (not train) or ("A" in p):
        add("ansaug", f["question"], f"ansaug_cot_{sfx}.txt", f["answer"], split_ans)
    reps = ["rephrase0", "rephrase1"] if not train else (["rephrase0"] if "R" in p else [])
    for kind in reps:
        r = clean_reply(rewrites.get(f"{f['fid']}:{kind}"))
        if not r:
            missing.append(f"{f['fid']}:{kind}")
            continue
        add(kind, r, f"ansaug_cot_{sfx}.txt", f["answer"], split_ans)
    sv = f["sv_variant"] if not train else (f["mask_variant"] if "S" in p else None)
    if sv is not None:
        reply = clean_reply(rewrites.get(f"{f['fid']}:sv_rewrite"))
        if not reply:
            missing.append(f"{f['fid']}:sv_rewrite")
        else:
            inv = f"{sv['sv_base']} {reply}"
            add("sv", f"{inv} What is the value of unknown variable {var}?", f"sv_cot_{sfx}.txt",
                sv["masked_gold"], split_val, sv)
    fo = f["fobar_variant"] if not train else (f["mask_variant"] if "F" in p else None)
    if fo is not None:
        q = (f"{fo['inverse_question']}\n{special}If we know the answer to the above question is {f['answer']}, "
             f"what is the value of unknown variable {var}?")
        add("fobar", q, f"fobar_cot_{sfx}.txt", fo["masked_gold"], split_val, fo)
    return out, missing


def main(subset, out_path):
    fams = select_families(subset, read_jsonl(FAMILIES))
    rewrites = {r["item_id"]: r["completion"] for r in read_jsonl(DATA / "rewrite.jsonl")}
    rows, missing = [], []
    for f in fams:
        r, m = rows_for(f, rewrites)
        rows += r
        missing += m
    rows.sort(key=lambda r: r["row_id"])
    write_jsonl(out_path, rows)
    print(f"{subset}: {len(rows)} answer requests -> {out_path}; {len(missing)} rewrite items missing")
    print("rows by kind:", dict(Counter(r["kind"] for r in rows)))
    if missing:
        print("missing (first 10):", missing[:10])


if __name__ == "__main__":
    main(*sys.argv[1:3])
