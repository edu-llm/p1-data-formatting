"""Arithmetic check of solution steps, ported from the earlier training-solution audit.

Every all-numeric chain "a = b = c" in the steps (numbers, + - * / x and parentheses only) is evaluated and compared
with its right side (exact, or within 0.5% to allow rounding). Chains touching variables or words are skipped. It is
informational: notation such as "20/6 = 3" is flagged although it is not an error (in the earlier audit only 9 of 30
flagged equations were real slips), so the judges decide and this only reports.
"""
import ast
import operator
import re
from fractions import Fraction

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
SPAN = re.compile(r"[\d$.,()+\-*/×÷=\s]+")


def _ev(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return Fraction(str(node.value))
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_ev(node.left), _ev(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_ev(node.operand)
    raise ValueError


def _value(part):
    expr = part.strip().rstrip(".").replace("$", "").replace(",", "").replace("×", "*").replace("÷", "/")
    if not expr or not re.search(r"\d", expr) or expr[0] in "*/+" or expr[-1] in "*/+-":
        raise ValueError  # a fragment of a longer expression (for example one with a variable)
    return _ev(ast.parse(expr, mode="eval").body)


def _close(a, b):
    return a == b or (b != 0 and abs(float(a - b) / float(b)) <= 0.005)


def check_equations(steps_text):
    """-> (chains checked, chains wrong, list of the wrong spans)."""
    checked = wrong = 0
    bad = []
    for line in steps_text.split("\n"):
        line = re.sub(r"(?<=[\d)])\s+x\s+(?=[\d($])", " * ", line)  # "3 x 4" means times
        for m in SPAN.finditer(line):
            span = m.group(0)
            if "=" not in span:
                continue
            s0 = m.start() + len(span) - len(span.lstrip())
            s1 = m.end() - (len(span) - len(span.rstrip()))
            before = line[s0 - 1] if s0 > 0 else ""
            after = line[s1] if s1 < len(line) else ""
            if before.isalpha() or before in "^_" or after.isalpha() or after in "^_%":
                continue  # touching a variable or unit, e.g. "2x = 10", "= 5x", "= 20%"
            try:
                vals = [_value(p) for p in span.split("=")]
            except (ValueError, SyntaxError, ZeroDivisionError):
                continue
            if len(vals) < 2 or not any(re.search(r"[-+*/]", p.strip().lstrip("-")) for p in span.split("=")):
                continue  # need at least one actual computation
            checked += 1
            if not all(_close(v, vals[-1]) for v in vals[:-1]):
                wrong += 1
                bad.append(span.strip())
    return checked, wrong, bad
