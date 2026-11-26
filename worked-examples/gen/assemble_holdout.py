"""Assemble the holdout (evaluation) set from the verified and judged holdout rows.

Per holdout family: the original question is always included; each rewrite (two rephrasings, SV, FOBAR) is included
only if its verification answer matched the gold, the reply is not damaged, and no judge called it a slip or an error
(rows that cannot be judged because they have fewer than 2 steps are accepted on the match alone). Rephrasings that
duplicate the original or a sibling (exact after normalizing, or difflib similarity >= 0.9) are dropped.

Gold answers are never truncated: original and rephrased prompts carry the seed's full gold (GSM8K number, MATH boxed
content), SV and FOBAR prompts carry the masked number.

usage: assemble_holdout.py [--train DIR] [--out DIR] [--partial]
  --train DIR: the assemble_train.py output; the holdout must share no family and no normalized question with it
  --partial: leave out rewrites that are not judged yet instead of stopping
Writes <out>/pack/eval/holdout_bare.jsonl (+ .sha256) and <out>/holdout_summary.json.
"""
import difflib
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from common import DATA, FAMILIES, read_jsonl, write_jsonl
from refill import load_records

PRIORITY = ["ansaug", "rephrase0", "rephrase1", "sv", "fobar"]
NAME = {"ansaug": "AnsAug", "rephrase0": "Rephrased", "rephrase1": "Rephrased", "sv": "SV", "fobar": "FOBAR"}


def norm(q):
    return " ".join(q.lower().split())


def row_ok(r, judge):
    """-> 'ok' / 'pending' / a failure reason."""
    if r.get("corrupt"):
        return "corrupt_reply"
    if not r["match"]:
        return "answer_mismatch"
    if not r["has_answer_line"]:
        return "no_answer_line"
    j = judge.get(r["row_id"])
    if j is None:
        return "ok" if len(r["steps"]) < 2 else "pending"
    return "judge_flag" if j["drop_slip_or_error"] else "ok"


def main(train_dir=None, out_dir=None, partial=False, candidates=False):
    # candidates=True (--candidates): write holdout_candidates.jsonl, treating rewrites that are not judged yet as
    # accepted. The CPU generation can run on this superset while the judges work: the judges only remove prompts
    # afterwards and never change a prompt's text, so completions for a prompt that is later dropped are not scored.
    out = Path(out_dir) if out_dir else DATA / "final"
    rows, judge = load_records()
    fams = {f["fid"]: f for f in read_jsonl(FAMILIES) if f["split"] == "holdout"}
    by_fam = {}
    for r in rows.values():
        if r["split"] == "holdout":
            by_fam.setdefault(r["fid"], {})[r["kind"]] = r
    items, dropped, pending = [], Counter(), 0
    for fid, f in sorted(fams.items()):
        have = by_fam.get(fid, {})
        kept = []
        for kind in PRIORITY:
            r = have.get(kind)
            if r is None and candidates and kind == "ansaug":  # the original needs no answer row to be a candidate
                r = {"row_id": f"{fid}:ansaug", "question": f["question"], "match": True}
            if r is None:
                dropped[f"{kind}:no_row"] += 1
                continue
            if kind == "ansaug":  # the original question needs no verification to be included
                ok = "ok"
            else:
                ok = row_ok(r, judge)
            if ok == "pending" and candidates:
                ok = "ok"
            if ok == "pending":
                pending += 1
                dropped[f"{kind}:pending"] += 1
                continue
            if ok != "ok":
                dropped[f"{kind}:{ok}"] += 1
                continue
            q = r["question"]
            if kind.startswith("rephrase"):
                dup = any(norm(q) == norm(k["question"]) or
                          difflib.SequenceMatcher(None, norm(q), norm(k["question"])).ratio() >= 0.9
                          for k in kept if k["kind"] in ("ansaug", "rephrase0", "rephrase1"))
                if dup:
                    dropped[f"{kind}:duplicate_of_sibling"] += 1
                    continue
            gold = f["gold_raw"] if kind in ("ansaug", "rephrase0", "rephrase1") else r["gold"]
            kept.append({"kind": kind, "question": q, "row": r, "gold": gold})
        for k in kept:
            r = k["row"]
            items.append({"family_id": fid, "instance_id": r["row_id"],
                          "type": f"{'GSM' if f['source'] == 'gsm' else 'MATH'}_{NAME[k['kind']]}",
                          "prompt": f"Problem: {k['question']}\nAnswer:", "final_answer": k["gold"],
                          "question": k["question"], "original_question": f["question"],
                          "verified": bool(r["match"]), "source": f["source"]})
    if pending and not partial:
        sys.exit(f"{pending} holdout rewrites are not judged yet; finish the judging or pass --partial")
    # leak check against the final training set
    if train_dir:
        tr = read_jsonl(Path(train_dir) / "train_rows.jsonl")
        tf = {t["family_id"] for t in tr}
        tq = {norm(t["question"]) for t in tr} | {norm(t["seed_question"]) for t in tr}
        assert not ({i["family_id"] for i in items} & tf), "holdout and training share a family"
        assert not ({norm(i["question"]) for i in items} & tq), "a holdout question equals a training question"
        print("leak check passed against", len(tr), "training instances")
    pq = Counter(norm(i["question"]) for i in items)
    assert max(pq.values()) == 1, "duplicate holdout prompts"
    fname = "holdout_candidates.jsonl" if candidates else "holdout_bare.jsonl"
    path = out / "pack" / "eval" / fname
    write_jsonl(path, items)
    digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    (path.parent / (fname + ".sha256")).write_text(f"{digest}  {fname}\n")
    summary = {"families": len(fams), "prompts": len(items), "by_type": dict(sorted(Counter(i["type"] for i in items).items())),
               "by_source": dict(Counter(i["source"] for i in items)), "dropped": dict(sorted(dropped.items())),
               "pending_excluded": pending, "sha256": digest}
    (out / ("holdout_candidates_summary.json" if candidates else "holdout_summary.json")).write_text(
        json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[a.index("--train") + 1] if "--train" in a else None, a[a.index("--out") + 1] if "--out" in a else None,
         "--partial" in a, "--candidates" in a)
