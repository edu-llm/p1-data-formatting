"""Combine two judges' labels and mark which rows to drop.

usage: compare_judges.py JUDGE_JSONL [OUT_JSONL]
  JUDGE_JSONL: data/judge.jsonl. One row per judged item: instance_id, split, kind, type, A (Claude Sonnet 5.5's
  label), B (Gemini Argon's label) and the flags below. The flags are recomputed from A and B; the rows are written to
  OUT_JSONL when it is given, and the statistics are printed.
Flags: drop_error (either judge says "error"), drop_slip_or_error (either says "error" or "slip"), ill_posed_any
(either says the problem is not well posed).
"""
import sys
from collections import Counter

from common import read_jsonl, write_jsonl


def flag(r):
    sa, sb = r["A"]["severity"], r["B"]["severity"]
    r["drop_error"] = "error" in (sa, sb)
    r["drop_slip_or_error"] = bool({sa, sb} & {"error", "slip"})
    r["ill_posed_any"] = (r["A"]["problem_well_posed"] is False) or (r["B"]["problem_well_posed"] is False)


def main(in_path, out_path=None):
    rows = read_jsonl(in_path)
    for r in rows:
        flag(r)
    if out_path:
        write_jsonl(out_path, rows)
    n = len(rows)
    name_a, name_b = rows[0]["A"]["judge_model"], rows[0]["B"]["judge_model"]
    print(f"{n} items; judge A = {name_a}, judge B = {name_b}")
    for name, key in ((name_a, "A"), (name_b, "B")):
        c = Counter(r[key]["severity"] for r in rows)
        wp = sum(r[key]["problem_well_posed"] is False for r in rows)
        fa = sum(r[key]["final_answer_correct"] is False for r in rows)
        print(f"  {name:18s} none {c['none']:4d}  slip {c['slip']:4d}  error {c['error']:4d} | ill-posed {wp} | final answer judged wrong {fa}")
    cross = Counter((r["A"]["severity"], r["B"]["severity"]) for r in rows)
    print(f"\n  severity A (rows) x B (columns):")
    print("            " + "".join(f"{s:>8s}" for s in ("none", "slip", "error")))
    for sa in ("none", "slip", "error"):
        print(f"  {sa:9s} " + "".join(f"{cross[(sa, sb)]:8d}" for sb in ("none", "slip", "error")))
    agree = sum(r["A"]["severity"] == r["B"]["severity"] for r in rows)
    print(f"  exact agreement {agree}/{n} ({agree / n:.1%}); both none {cross[('none', 'none')]}")
    print(f"\n  drop if either says error: {sum(r['drop_error'] for r in rows)} ({sum(r['drop_error'] for r in rows) / n:.1%})")
    print(f"  drop if either says slip or error: {sum(r['drop_slip_or_error'] for r in rows)} ({sum(r['drop_slip_or_error'] for r in rows) / n:.1%})")
    print("\n  by split/kind (either-error | either-slip-or-error | n):")
    by = Counter((r["split"], r["kind"]) for r in rows)
    for k in sorted(by):
        g = [r for r in rows if (r["split"], r["kind"]) == k]
        print(f"    {k[0]:8s} {k[1]:10s} {sum(r['drop_error'] for r in g):3d} | {sum(r['drop_slip_or_error'] for r in g):3d} | {len(g):3d}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
