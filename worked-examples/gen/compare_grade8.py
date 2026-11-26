"""Compare the grade8 LLM judge with the rule grader, sample by sample, and check the recomputed rule counts against
the scored per-prompt files. Run it with the grader venv (math-verify).
usage: compare_grade8.py WE_DIR RUN_NAME ITEMS_DIR:FIRST:LAST [...] --disagree OUT.jsonl"""
import json, sys, multiprocessing as mp
from collections import Counter
from pathlib import Path


def eq(args):
    import math_equiv
    g, a = args
    try:
        return bool(math_equiv.equivalent(g, a))
    except Exception:
        return False


def main():
    we, run_name = Path(sys.argv[1]), sys.argv[2]
    specs = [s for s in sys.argv[3:sys.argv.index("--disagree")]]
    dis_path = sys.argv[sys.argv.index("--disagree") + 1]
    sys.path.insert(0, str(we / "gen" / "grader"))
    import math_equiv
    rows = []  # (items_dir, item, judge_out)
    problems = Counter()
    for spec in specs:
        idir, first, last = spec.split(":")
        items = {}
        for line in open(we / "items" / idir / "all_items.jsonl", encoding="utf-8"):
            it = json.loads(line)
            items[it["item_id"]] = it
        for b in range(int(first), int(last) + 1):
            want = [json.loads(l)["item_id"] for l in open(we / "items" / idir / f"batch_{b:03d}.jsonl", encoding="utf-8")]
            of = we / "out" / idir / run_name / f"batch_{b:03d}.jsonl"
            if not of.exists():
                continue
            if sum(1 for l in open(of, encoding="utf-8") if l.strip()) < len(want):
                problems["incomplete batch skipped"] += 1
                continue
            problems["batches used"] += 1
            got = {}
            for l in open(of, encoding="utf-8"):
                o = json.loads(l)
                if o["item_id"] in got:
                    problems["duplicate item line"] += 1
                got[o["item_id"]] = o
            for iid in want:
                if iid not in got:
                    problems["missing item"] += 1
                    continue
                o = got[iid]
                labels = [g.get("label") for g in o.get("grades", [])]
                if sorted(labels) != list("ABCDEFGH"):
                    problems["labels not A-H"] += 1
                    continue
                if any(g.get("grade") not in ("correct", "incorrect") for g in o["grades"]):
                    problems["bad grade value"] += 1
                    continue
                problems["judge_model=" + str(o.get("judge_model"))] += 1
                rows.append((idir, items[iid], o))
    # rule grader
    pairs, recs = set(), []
    for idir, it, o in rows:
        strict = it["condition"] == "open"
        jg = {g["label"]: g for g in o["grades"]}
        for s in it["samples"]:
            a = math_equiv.first_answer(s["reply"], strict)
            if a:
                pairs.add((it["gold"], a))
            recs.append((idir, it, s, a, jg[s["label"]], o.get("gold_issue")))
    with mp.Pool(7) as pool:
        todo = sorted(pairs)
        res = {}
        asyncs = [(p, pool.apply_async(eq, (p,))) for p in todo]
        for p, r in asyncs:
            try:
                res[p] = r.get(timeout=30)
            except mp.TimeoutError:
                res[p] = False
                problems["math-verify timeout"] += 1
    # per-sample tables and check against the scored per-prompt files
    tab = Counter()
    per_item = {}
    dis = []
    for idir, it, s, a, g, gi in recs:
        rule = bool(a) and res[(it["gold"], a)]
        judge = g["grade"] == "correct"
        cond = it["condition"]
        tab[(cond, rule, judge)] += 1
        k = (idir, it["item_id"])
        pi = per_item.setdefault(k, {"it": it, "rule": 0, "judge": 0})
        pi["rule"] += rule
        pi["judge"] += judge
        if rule != judge:
            dis.append({"items_dir": idir, "item_id": it["item_id"], "run": it["run"], "instance_id": it["instance_id"],
                        "condition": cond, "label": s["label"], "gold": it["gold"], "rule": rule, "judge": judge,
                        "rule_answer": a, "judge_stated": g.get("stated_answer"), "cut_off": s["cut_off"],
                        "reply": s["reply"][:1500], "problem": it["problem"][:600]})
    scored = {}
    for idir, it, _ in rows:
        r = it["run"]
        f = we / (f"data/open_eval/{r}_open_scored.jsonl" if it["condition"] == "open" else f"data/direct_eval/{r}_direct_scored.jsonl")
        if (r, it["condition"]) not in scored:
            scored[(r, it["condition"])] = {json.loads(l)["instance_id"]: json.loads(l) for l in open(f, encoding="utf-8")}
    mism = 0
    for (idir, _), pi in per_item.items():
        it = pi["it"]
        if round(scored[(it["run"], it["condition"])][it["instance_id"]]["ratio"] * 8) != pi["rule"]:
            mism += 1
    print("checks:", dict(problems), "| prompts whose recomputed rule count differs from the scored file:", mism)
    for cond in ("direct", "open"):
        n = sum(v for (c, *_), v in tab.items() if c == cond)
        if not n:
            continue
        both = tab[(cond, True, True)]; neither = tab[(cond, False, False)]
        r_only = tab[(cond, True, False)]; j_only = tab[(cond, False, True)]
        items_c = [pi for pi in per_item.values() if pi["it"]["condition"] == cond]
        flip_up = sum(pi["rule"] == 0 and pi["judge"] > 0 for pi in items_c)
        flip_dn = sum(pi["rule"] > 0 and pi["judge"] == 0 for pi in items_c)
        print(f"\n{cond}: {len(items_c)} prompts, {n} samples")
        print(f"  both correct {both}, both incorrect {neither}, rule only {r_only}, judge only {j_only}; "
              f"agreement {(both + neither) / n:.2%}")
        print(f"  correct rate: rule {(both + r_only) / n:.2%}, judge {(both + j_only) / n:.2%}")
        print(f"  Pass@8 per prompt: rule {sum(pi['rule'] > 0 for pi in items_c)}, judge {sum(pi['judge'] > 0 for pi in items_c)} "
              f"(rule 0 -> judge >0: {flip_up}; rule >0 -> judge 0: {flip_dn})")
        runs = Counter(pi["it"]["run"] for pi in items_c)
        print("  prompts per run:", dict(runs))
    gi = Counter(bool(o.get("gold_issue")) for _, _, o in rows)
    print("\ngold_issue flagged on", gi[True], "of", len(rows), "items")
    with open(dis_path, "w", encoding="utf-8", newline="\n") as f:
        for d in dis:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    print(len(dis), "disagreements written to", dis_path)


if __name__ == "__main__":
    main()
