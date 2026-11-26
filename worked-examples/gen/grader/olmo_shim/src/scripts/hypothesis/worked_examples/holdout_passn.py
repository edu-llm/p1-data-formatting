"""Stand-in for OLMo-core's holdout_passn so the released scripts run unchanged
with the first-answer, math-equivalence rule.

The released score_holdout_passn.py and analyze_passn_eval.py import
`load_holdout`, `is_correct` and `score_generations` from the first
holdout_passn.py they find under <repo>/src/scripts/hypothesis/worked_examples.
Point them here (--olmo-repo grader/olmo_shim, or OLMO_REPO_ROOT) and set
WE_GOLD_FULL to the gold_full.jsonl written by `math_equiv.py golds`. Items then
carry MetaMathQA's full final answer, and samples are graded with
math_equiv.is_correct; everything else is the unmodified released module.
"""
import json
import os
import sys
from pathlib import Path

_GRADER = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_GRADER))
import math_equiv  # noqa: E402

_released = math_equiv.released  # orig/holdout_passn.py, unmodified
HoldoutItem = _released.HoldoutItem
normalize_answer = _released.normalize_answer
pass_at_n_and_ratio = _released.pass_at_n_and_ratio
aggregate_pass_metrics = _released.aggregate_pass_metrics
log_metrics_to_wandb = _released.log_metrics_to_wandb

_GOLD = math_equiv.load_gold_full(Path(os.environ['WE_GOLD_FULL']))


def load_holdout(path, *, max_items=0):
    items = _released.load_holdout(path, max_items=max_items)
    ids = [json.loads(l)['instance_id'] for l in Path(path).open(encoding='utf-8') if l.strip()]
    for it, i in zip(items, ids):
        it.final_answer = _GOLD[i]
    return items


is_correct = math_equiv.is_correct


def score_generations(items, generations):
    if len(items) != len(generations):
        raise ValueError('items and generations length mismatch')
    return _released.aggregate_pass_metrics(
        [[is_correct(g, it.final_answer) for g in gens] for it, gens in zip(items, generations)])
