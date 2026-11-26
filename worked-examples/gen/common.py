"""Shared paths and MetaMath helpers for the worked-example data rebuild.

MetaMath code and prompts are used unchanged from metamath_src/ (pinned commit in metamath_src/COMMIT).
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MM = ROOT / "metamath_src"
WORK = ROOT / "work"
DATA = ROOT / "data"
# The dry run used the first split (families_dryrun_v1.jsonl); set FAMILIES_FILE=families_dryrun_v1.jsonl to rebuild it.
FAMILIES = DATA / os.environ.get("FAMILIES_FILE", "families.jsonl")

sys.path.insert(0, str(MM / "code"))
from utils.answer_clean_utils import _strip_string, answer_cleansing  # noqa: E402  (MetaMath, unchanged)

# From MetaMath's main_backward_reasoning.py (note: "half" maps to "50" there).
STRING_NUMBER = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
                 "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifth": 5, "sixteen": 16, "half": "50"}

SYSTEM_MESSAGE = "Follow the given examples and answer the question."  # MetaMath's chat system message


def ds_name(source):
    return "GSM8K" if source == "gsm" else "MATH"


def suffix(source):
    return "gsm8k" if source == "gsm" else "math"


def prompt_text(name):
    return (MM / "configs" / name).read_text(encoding="utf-8").strip()


def select_families(subset, fams):
    """Families a builder works on: dry* = the dry-run subset flagged in the families file, refillN = the
    the buffer families that replaced a failed slot (every non-primary occupant in data/slots.json), anything else =
    all train and holdout."""
    if subset.startswith("dry"):
        return [f for f in fams if f["dry"]]
    if subset.startswith("refill"):
        slots = json.loads((DATA / "slots.json").read_text())["slots"]
        ids = {o for s in slots.values() for o in s["occupants"][1:]}
        return [f for f in fams if f["fid"] in ids]
    if subset.startswith("holdout"):  # the evaluation side only, so the base evaluation can start early
        return [f for f in fams if f["split"] == "holdout"]
    if subset.startswith("train"):  # the primary training families only (buffer families come in refill rounds)
        return [f for f in fams if f["split"] == "train"]
    return [f for f in fams if f["split"] in ("train", "holdout")]


def request_text(prompt_file, tail):
    """The complete user message MetaMath sends: the few-shot prompt file, a blank line, then the item's tail."""
    return prompt_text(prompt_file) + "\n\n" + tail


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def boxed_content(solution):
    """Content of the last \\boxed{...} in a MATH solution, unnormalized (balanced braces)."""
    i = solution.rfind("boxed")
    if i < 0:
        return None
    rest = solution[i + len("boxed"):]
    if not rest.startswith("{"):
        return rest.split("$")[0].strip()
    depth, out = 1, []
    for c in rest[1:]:
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        out.append(c)
    return "".join(out)


def masked_gold(inverse_question_answer, source):
    """The value of the masked token, as MetaMath's backward script computes it."""
    a = inverse_question_answer
    if a in STRING_NUMBER:
        a = str(STRING_NUMBER[a])
    return answer_cleansing(a, ds_name=ds_name(source))


def sv_parts(inverse_question, answer, source):
    """MetaMath's SV rewrite split (main_self_verification.py wrap): the last clause is rewritten as a
    declarative statement given the seed answer; the text before it is kept as base_text."""
    text = inverse_question.replace(",", ".")
    pos = text[::-1].find(".")
    clause = text[len(text) - pos:].strip()
    base = inverse_question[: len(text) - pos].strip()
    return base, clause, answer_cleansing(answer, ds_name=ds_name(source))
