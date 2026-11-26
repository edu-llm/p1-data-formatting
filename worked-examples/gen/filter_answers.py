"""Stage 2: MetaMath's filter. Parse each reply's final answer with MetaMath's own answer_cleansing and
keep a row only if it equals the gold. Also split the reply into solution steps for the training arms.

usage: filter_answers.py ANSWER_JSONL OUT_JSONL
  ANSWER_JSONL: rows with the request fields (make_answer_items.py) plus `reply` and `writer_model`, the writer's
  answer, as in data/answer.jsonl. Recomputes everything derived from the reply (pred, match, steps, final_line,
  has_answer_line, corrupt, eq_*) and writes it to OUT_JSONL. `corrupt` is why the reply looks damaged by a shell
  that expanded "$", or null.
Numeric answers compare as exact fractions; non-numeric (MATH) answers compare after MetaMath's string
normalization, then by math-verify when it can be imported.
"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction

from common import _strip_string, answer_cleansing, ds_name, read_jsonl, write_jsonl
from eqcheck import check_equations

_NUM = re.compile(r"^[-+]?\d+(\.\d+)?(/\d+)?$")


def as_frac(s):
    s = s.replace(",", "").strip()
    if _NUM.match(s):
        try:
            return Fraction(s)
        except (ValueError, ZeroDivisionError):
            return None
    return None


def try_math_verify():
    try:
        from math_verify import ExprExtractionConfig, LatexExtractionConfig, parse, verify
    except Exception:
        return None
    cfg = [LatexExtractionConfig(), ExprExtractionConfig()]
    return lambda g, p: bool(verify(parse("$" + g + "$", extraction_config=cfg, parsing_timeout=None),
                                    parse("$" + p + "$", extraction_config=cfg, parsing_timeout=None),
                                    timeout_seconds=None))


MV = try_math_verify()


def same(gold, pred, source):
    if pred in ("", None):
        return False
    if gold == pred:
        return True
    gf, pf = as_frac(gold), as_frac(pred)
    if gf is not None and pf is not None:
        return gf == pf
    if source == "math":
        if _strip_string(gold) == _strip_string(pred):
            return True
        if MV is not None and len(gold) < 200 and len(pred) < 200:
            try:
                return MV(gold, pred)
            except Exception:
                return False
    return False


BLANK = re.compile(r"=\s*\.(\s|$)|\*\s*=|\+\s*=|\(\s*\)")
AMOUNT = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)")


def corruption(question, reply, source="gsm"):
    """A shell that expands "$" silently deletes dollar amounts, leaving blanks such as "9+5 = ." in the reply.
    Flagged: a blank-amount pattern, or (GSM8K) every money amount of the question missing from the reply. A reply
    that merely avoids the "$" sign (plain-text math, "x dollars") is fine: the first version of this check
    flagged any reply without a "$" and was wrong for MATH SV replies, which are plain text. On the first two dry
    runs this rule flags exactly the 8 truly damaged rows and nothing else."""
    if BLANK.search(reply):
        return "blank_amounts"
    if source == "gsm":
        amounts = [m.replace(",", "") for m in AMOUNT.findall(question)]
        if amounts:
            present = {x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", reply)}
            if all(a not in present for a in amounts):
                return "amounts_lost"
    return None


def split_solution(reply):
    """Solution steps = reply lines before the final answer line; no number stripping."""
    lines = [l.strip() for l in reply.strip().splitlines() if l.strip()]
    for i in range(len(lines) - 1, -1, -1):
        if re.match(r"^(the answer is|the value of)", lines[i], re.I):
            return lines[:i], lines[i]
    return lines, ""


def main(in_path, out_path):
    rows = read_jsonl(in_path)
    res, stats = [], Counter()
    for r in rows:
        reply = r["reply"]
        pred = answer_cleansing(reply, ds_name=ds_name(r["source"]), split_str=r["split_str"])
        steps, final_line = split_solution(reply)
        ok = same(r["gold"], pred, r["source"])
        bad = corruption(r["question"], reply, r["source"])
        eq_checked, eq_wrong, eq_bad = check_equations(chr(10).join(steps))  # informational, not part of the filter
        res.append({**r, "pred": pred, "match": ok, "steps": steps, "final_line": final_line,
                    "has_answer_line": bool(final_line), "corrupt": bad,
                    "eq_checked": eq_checked, "eq_wrong": eq_wrong, "eq_bad": eq_bad})
        stats[(r["split"], r["kind"], "match" if ok else "no_match")] += 1
        stats["corrupt"] += bad is not None
        stats["eq_rows"] += eq_wrong > 0
    write_jsonl(out_path, res)
    print(f"{len(res)} replies read; "
          f"{stats.pop('corrupt', 0)} replies look damaged by shell expansion; "
          f"{stats.pop('eq_rows', 0)} rows have an all-numeric equation that does not hold (informational); "
          f"math-verify: {'on' if MV else 'off'}")
    by = Counter()
    for r in res:
        by[(r["split"], r["kind"])] += 1
    for (sp, kind), n in sorted(by.items()):
        m = stats[(sp, kind, "match")]
        print(f"  {sp:8s} {kind:10s} {m:5d}/{n:5d} match ({m / n:.1%})")


if __name__ == "__main__":
    main(*sys.argv[1:3])
