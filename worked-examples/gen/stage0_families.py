"""Stage 0: one family per seed problem, one split, type assignments and mask choices (seed 0).

Reads MetaMath's cleaned seeds and backward questions from work/mm_run/data (produced by running
metamath_src/code/main_create_backward_questions.py unchanged) and writes data/families.jsonl.

Training patterns (two rows per family, different types; AnsAug=A, Rephrased=R, SV=S, FOBAR=F):
  AR 1666, AS 834, AF 833, RS 833, RF 834 over 5,000 primary GSM8K families, which gives
  3,333 AnsAug / 3,333 Rephrased / 1,667 SV / 1,667 FOBAR. A buffer of the remaining GSM8K families
  carries the same pattern mix so a failed family is replaced by one with the same pattern.
Holdout: 750 GSM8K + 750 MATH families; each gets the original, 2 rephrasings, 1 SV and 1 FOBAR question.
"""
import json
import random
import sys
from collections import Counter

from common import DATA, MM, WORK, boxed_content, masked_gold, sv_parts, write_jsonl

N_PRIMARY, N_HOLDOUT = 5000, 750
PRIMARY_MIX = {"AR": 1666, "AS": 834, "AF": 833, "RS": 833, "RF": 834}
DRY_TRAIN = {"AR": 50, "AS": 25, "AF": 25, "RS": 25, "RF": 25}
DRY_HOLDOUT = 10  # per source
RNG = random.Random(0)


def load(source):
    d = WORK / "mm_run" / "data" / ("GSM8K" if source == "gsm" else "MATH")
    stem = "gsm8k_train" if source == "gsm" else "MATH_train"
    seeds = json.load(open(d / f"{stem}-cleaned.json", encoding="utf-8"))
    back = json.load(open(d / f"{stem}-cleaned-backward-questions.json", encoding="utf-8"))
    by_q = {}
    for r in back:
        by_q.setdefault(r["question"], []).append(r)
    fams = []
    for idx, s in enumerate(seeds):
        variants = []
        for r in by_q.get(s["question"], []):
            v = {"inverse_question": r["inverse_question"], "inverse_question_answer": r["inverse_question_answer"],
                 "masked_gold": masked_gold(r["inverse_question_answer"], source)}
            base, clause, ans = sv_parts(r["inverse_question"], s["answer"], source)
            v["sv_ok"] = bool(clause) and bool(base is not None)
            # MetaMath finds the clause to rewrite after turning commas into periods, so the split can land
            # mid-sentence (the base text then ends with a comma). SV masks are drawn only from variants whose
            # split is a real sentence boundary; this only changes which of MetaMath's variants we sample.
            v["sv_clean"] = v["sv_ok"] and not base.rstrip().endswith(",")
            v["sv_base"], v["sv_clause"], v["sv_answer"] = base, clause, ans
            variants.append(v)
        if source == "gsm":
            gold_raw = s["answer_detail"].split("####")[-1].strip().replace(",", "")
        else:
            gold_raw = boxed_content(s["answer_detail"])
        fams.append({"fid": f"{source[0]}{idx:05d}", "source": source, "seed_index": idx, "question": s["question"],
                     "answer": s["answer"], "gold_raw": gold_raw, "answer_detail": s["answer_detail"],
                     "level": s.get("level"), "type": s.get("type"), "variants": variants})
    return fams


def pick_variant(fam, need_sv, exclude=None):
    ok = [v for v in fam["variants"] if (v["sv_clean"] or not need_sv) and v is not exclude and v["masked_gold"] != ""]
    return RNG.choice(ok) if ok else None


def assign_patterns(fams, mix):
    """Return {fid: pattern} for len(fams) families with exactly the given pattern mix.

    SV patterns (AS, RS) go to families with a clean-boundary SV variant; FOBAR patterns (AF, RF) need any
    masked variant; families with no variant at all get AR."""
    can_s = lambda f: any(v["sv_clean"] and v["masked_gold"] != "" for v in f["variants"])
    can_f = lambda f: any(v["masked_gold"] != "" for v in f["variants"])
    order = fams[:]
    RNG.shuffle(order)
    s_slots = [p for p, n in mix.items() if "S" in p for _ in range(n)]
    RNG.shuffle(s_slots)
    sv_fams = [f for f in order if can_s(f)][: len(s_slots)]
    assert len(sv_fams) == len(s_slots), (len(sv_fams), len(s_slots))
    out = {f["fid"]: p for f, p in zip(sv_fams, s_slots)}
    rest = [f for f in order if f["fid"] not in out]
    r_slots = [p for p, n in mix.items() if "S" not in p for _ in range(n)]
    assert len(rest) == len(r_slots), (len(rest), len(r_slots))
    RNG.shuffle(r_slots)
    nof = [f for f in rest if not can_f(f)]
    withf = [f for f in rest if can_f(f)]
    ar_idx = [i for i, p in enumerate(r_slots) if p == "AR"]
    assert len(nof) <= len(ar_idx), (len(nof), len(ar_idx))
    used = set(ar_idx[: len(nof)])
    for f, i in zip(nof, ar_idx[: len(nof)]):
        out[f["fid"]] = r_slots[i]
    for f, i in zip(withf, [i for i in range(len(r_slots)) if i not in used]):
        out[f["fid"]] = r_slots[i]
    return out


def main():
    gsm, math_ = load("gsm"), load("math")
    for fams in (gsm, math_):
        RNG.shuffle(fams)
    rows = []
    # holdout families (GSM and MATH)
    for fams in (gsm, math_):
        for order, f in enumerate(fams[:N_HOLDOUT]):
            sv = pick_variant(f, need_sv=True)
            fo = pick_variant(f, need_sv=False, exclude=sv) or sv
            rows.append({**{k: v for k, v in f.items() if k != "variants"}, "split": "holdout", "order": order,
                         "pattern": "H", "n_variants": len(f["variants"]), "sv_variant": sv, "fobar_variant": fo,
                         "dry": order < DRY_HOLDOUT})
    # training families (GSM only): primary + buffer
    pool = gsm[N_HOLDOUT:]
    primary, buffer = pool[:N_PRIMARY], pool[N_PRIMARY:]
    pat = assign_patterns(primary, PRIMARY_MIX)
    scale = len(buffer) / N_PRIMARY
    bmix = {p: round(n * scale) for p, n in PRIMARY_MIX.items()}
    bmix["AR"] += len(buffer) - sum(bmix.values())
    pat.update(assign_patterns(buffer, bmix))
    seen = Counter()
    for split, fams in (("train", primary), ("buffer", buffer)):
        for order, f in enumerate(fams):
            p = pat[f["fid"]]
            mask = pick_variant(f, need_sv=("S" in p)) if p[1] in "SF" else None
            if p[1] in "SF":
                assert mask is not None, f["fid"]
            seen[(split, p)] += 1
            dry = split == "train" and seen[(split, p)] <= DRY_TRAIN[p]
            rows.append({**{k: v for k, v in f.items() if k != "variants"}, "split": split, "order": order,
                         "pattern": p, "n_variants": len(f["variants"]), "mask_variant": mask, "dry": dry})
    write_jsonl(DATA / "families.jsonl", rows)
    summary = {"seed": 0, "families": Counter(r["split"] + "/" + r["source"] for r in rows),
               "train_patterns": Counter(r["pattern"] for r in rows if r["split"] == "train"),
               "buffer_patterns": Counter(r["pattern"] for r in rows if r["split"] == "buffer"),
               "dry": Counter(r["split"] + "/" + r["source"] + "/" + r["pattern"] for r in rows if r["dry"]),
               "metamath_commit": (MM / "COMMIT").read_text().strip()}
    (DATA / "split_summary.json").write_text(json.dumps(summary, indent=1, default=dict), encoding="utf-8")
    print(json.dumps(summary, indent=1, default=dict))
    # overlap check: no family and no normalized question shared between holdout and train/buffer
    h = {r["fid"] for r in rows if r["split"] == "holdout"}
    t = {r["fid"] for r in rows if r["split"] != "holdout"}
    hq = {r["question"].strip().lower() for r in rows if r["split"] == "holdout"}
    tq = {r["question"].strip().lower() for r in rows if r["split"] != "holdout"}
    assert not (h & t) and not (hq & tq), "train/holdout overlap"
    print("OK: zero shared families or seed questions between holdout and train/buffer")


if __name__ == "__main__":
    sys.exit(main())
