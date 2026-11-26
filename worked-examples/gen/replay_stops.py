"""Replay the Open-condition stop rules on raw generations (sampled with `sample_eval.py --stop eos`, so only
end-of-text and the cap ended them) and report what each rule would have saved and what it would have cost.

For every sample the rules are applied token by token, exactly as sample_eval.py's `--stop rules` applies them:
  problem  a line opens another problem (Problem / Question / Q, optional number, then : . or ))
  answer   the line holding the first #### / Answer: / The answer is is complete
  repeat   a complete line has been seen for the third time
The output has, for each rule alone and cumulatively, the tokens generated and saved, which rule ended each sample first,
and the number of samples a guard (problem, repeat) would have cut BEFORE the first answer line was complete. With
--gold PROMPTS_JSONL (holdout schema) it also grades each sample on its full text and on the text cut at the stop, so
a guard that would have turned a correct sample into a wrong one is counted as a lost correct answer. Run it with the
grader venv's Python for --gold (math-verify).

usage: replay_stops.py SAMPLES_JSONL [--gold PROMPTS_JSONL] [--tokenizer TOKENIZER_JSON]
SAMPLES_JSONL rows need instance_id, ids (generated token ids) and text.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from tokenizers import Tokenizer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "grader"))

ANSWER = re.compile(r"####|Answer:|The answer is:?")
NEW_PROBLEM = re.compile(r"(?m:^(Problem|Question|Q)\s*\d*\s*[:.)])")
RULES = ("answer", "repeat", "problem")


def hits(tok, ids):
    """First token count at which each rule fires on ids[:n], or None."""
    out = {r: None for r in RULES}
    for n in range(1, len(ids) + 1):
        text = tok.decode(ids[:n])
        if out["problem"] is None and NEW_PROBLEM.search(text):
            out["problem"] = n
        if out["answer"] is None:
            m = ANSWER.search(text)
            if m and "\n" in text[m.end():].lstrip(" "):
                out["answer"] = n
        if out["repeat"] is None:
            lines = [ln for ln in text.split("\n")[:-1] if ln.strip()]
            if lines and Counter(lines)[lines[-1]] >= 3:
                out["repeat"] = n
        if all(v is not None for v in out.values()):
            break
    return out


def main(samples, gold=None, tokenizer=None):
    tokenizer = tokenizer or str(HERE.parent / "data" / "tokenizer.json")
    tok = Tokenizer.from_file(tokenizer)
    rows = [json.loads(line) for line in open(samples, encoding="utf-8") if line.strip()]
    gold_by = {}
    if gold:
        import math_equiv
        gold_by = {json.loads(l)["instance_id"]: json.loads(l)["final_answer"] for l in open(gold, encoding="utf-8") if l.strip()}
    base = sum(len(r["ids"]) for r in rows)
    H = [hits(tok, r["ids"]) for r in rows]
    n = [len(r["ids"]) for r in rows]

    def total(rules):
        return sum(min([h[x] for x in rules if h[x]] + [k]) for h, k in zip(H, n))

    print(f"{len(rows)} samples, {base} tokens (mean {base / len(rows):.1f}); ended by EOS "
          f"{sum(1 for r in rows if r.get('stop') == 'eos')}, by the cap {sum(1 for r in rows if r.get('stop') == 'cap')}")
    print("rule alone:")
    for r in RULES:
        t = total([r])
        print(f"  {r:8s} fires in {sum(1 for h in H if h[r]):6d} samples, saves {100 * (1 - t / base):5.1f}%")
    cum = []
    print("cumulative:")
    for r in RULES:
        cum.append(r)
        t = total(cum)
        print(f"  + {r:8s} total {t:9d} mean {t / len(rows):6.1f} saved {100 * (1 - t / base):5.1f}%")
    first = Counter()
    for h, r in zip(H, rows):
        fired = {k: v for k, v in h.items() if v}
        first[min(fired, key=fired.get) if fired else (r.get("stop") or "none")] += 1
    print("first rule to end each sample:", dict(first))
    early = [(r, h) for r, h in zip(rows, H) if h["answer"] and min(h["problem"] or 10**9, h["repeat"] or 10**9) < h["answer"]]
    print(f"guard fires before the first answer line was complete: {len(early)} of "
          f"{sum(1 for h in H if h['answer'])} samples that reach one")
    if gold_by:
        lost = gained = 0
        for r, h in zip(rows, H):
            g = gold_by.get(r["instance_id"])
            if g is None:
                continue
            cut = min([v for v in h.values() if v] + [len(r["ids"])])
            full = math_equiv.is_correct(r["text"], g, strict=True)
            part = math_equiv.is_correct(tok.decode(r["ids"][:cut]), g, strict=True)
            lost += full and not part
            gained += part and not full
        print(f"graded on full text vs text cut at the stop: correct answers lost {lost}, gained {gained}")
    for r, h in early[:8]:
        k = min(("problem", "repeat"), key=lambda x: h[x] or 10**9)
        print(f"  early {k:7s} {r['instance_id']}: {tok.decode(r['ids'][:80])[:110]!r}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[a.index("--gold") + 1] if "--gold" in a else None,
         a[a.index("--tokenizer") + 1] if "--tokenizer" in a else None)
