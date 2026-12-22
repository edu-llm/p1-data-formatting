# QA formatting

Code and records for the QA-formatting experiment: does a language model answer questions about trained facts more
reliably when the facts are trained as question-answer pairs rather than as prose?

The claims come from 1,759 passages of 54 OpenStax textbooks (5,277 claims, four renderings each). Each arm trains a 162,462,720-parameter
GPT-2-style model from scratch on one rendering of every claim:

| Arm | Condition id | Rendering |
| --- | --- | --- |
| Normal fact | `q0_normal_fact` | the claim stated once, plainly |
| Diverse prose | `q1_diverse_prose` | LLM-written prose rewrites |
| Diverse QA | `q3_diverse_qa` | LLM-written question-answer pairs |

Each arm has a base run and a continuation from the base's final checkpoint. Models are scored on 10,556 held-out
questions about the trained claims (new wording, same claims) and on the 21,108 training QA questions.

## Data and checkpoints

| What | Where |
| --- | --- |
| Passages, training documents, held-out and training-probe questions, rewrites, build reports | [nzhao721/qa-formatting-data](https://huggingface.co/datasets/nzhao721/qa-formatting-data) |
| Each arm's base and continuation checkpoints (currently the November retrain on all 60 titles, which the 54-title rerun's will replace) | [nzhao721/qa-formatting-models](https://huggingface.co/nzhao721/qa-formatting-models) |

`original-run/README.md` maps the released files to the names used in the original run's records and gives the
SHA-256 of the 60-title versions.

## Layout

| Path | Contents |
| --- | --- |
| `retrain/train_qa.py` | Trains one phase of one arm from the released training documents |
| `retrain/train_qa.sbatch` | The Slurm job that runs it (one GPU, 2 CPUs, 13 GB for a base run and 11 GB for a continuation) |
| `retrain/tok_targets_54.py` | Replays the batch order to get each arm's token totals and writes the QA arm's token-matched save points |
| `retrain/eval_qa.py` | Format evaluation (six prompt templates), containment split, log-probability readout |
| `retrain/results/` | Evaluation results of the 54-title rerun: one `summary.json` per checkpoint (rates, item counts, prompt strings) and `summaries.csv`, which collects them |
| `original-run/` | Model card, dataset card, metrics summary and build reports of the original run |
| `synthetic-preflight/` | Configurations, summaries and logged histories of the two synthetic-data preflight runs (corpus, code and checkpoints lost) |
| `LICENSE` | License of the OpenStax-derived data and of the checkpoints trained on it |

## Runs

**Original run (July 2026).** Trained with code that was not released. Its settings are in the W&B project `eduLLM/p1qa`
(groups `stage2-openstax-v4-llm-k4-nopack-300m-orcd-r1` for the base runs and
`stage2-openstax-v4-final-q1q3-continue-200m-orcd-r1` for the continuations), and its results are in
`original-run/metrics_summary.json`.

**Retrain (November 2026).** All three arms, base and continuation, trained again on all 60 titles from the training documents released
at the time with `retrain/train_qa.py`, which reimplements the original training loop from the logged settings (the script's
docstring lists them). One seed per arm.

| Arm | Base (103,978 steps) | Continuation (60,000 steps) |
| --- | --- | --- |
| Normal fact | trained, evaluated | trained, evaluated |
| Diverse prose | trained, evaluated | trained, evaluated |
| Diverse QA | trained, evaluated | trained, evaluated |

November held-out first-answer accuracy (11,774 questions; the first `Answer:` field of one greedy continuation must match an
accepted answer). Its `summary.json` files are in this repository's history (commit 85715ae):

| Arm | Checkpoint | Standard QA | Question only | Chat | Prose prefix | Short answer | "Answer is" |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal fact | base | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Normal fact | continuation | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse prose | base | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse prose | continuation | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse QA | base | 53.66% | 36.10% | 0.03% | 0.01% | 0.00% | 9.50% |
| Diverse QA | continuation | 63.66% | 39.55% | 0.20% | 0.13% | 0.04% | 10.72% |

**Rerun on 54 titles (December 2026).** The six titles that OpenStax had already licensed under CC BY-NC-SA 4.0
(see `LICENSE`) were removed from the data, and all three arms were trained again with the same code, seeds and
learning rates. The step counts keep the November retrain's passes over the training documents: 93,220 base steps
(565.3 passes) and 53,792 continuation steps (891.5 cumulative passes). These are the runs the paper reports. Their
results are in `retrain/results/`, and their checkpoints will replace the November retrain's in
`nzhao721/qa-formatting-models`.

Held-out first-answer accuracy of the rerun (10,556 questions, same rule), from `retrain/results/`:

| Arm | Checkpoint | Standard QA | Question only | Chat | Prose prefix | Short answer | "Answer is" |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal fact | base | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Normal fact | continuation | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse prose | base | 0.01% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse prose | continuation | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse QA | base | 57.74% | 45.97% | 0.07% | 0.04% | 0.02% | 14.82% |
| Diverse QA | continuation | 63.84% | 49.47% | 0.14% | 0.07% | 0.02% | 8.65% |

**Synthetic preflight (July 2026).** Diverse prose and diverse QA models trained from scratch on facts about
fictional people, then instruction fine-tuned on QA pairs. Only the W&B records survive; `synthetic-preflight/` holds
them with the recipe and results.

## Reproducing

Download the data and a tokenizer:

```
hf download nzhao721/qa-formatting-data --repo-type dataset --local-dir qa-data
hf download nzhao721/qa-formatting-models --include "q3_diverse_qa/base/*token*" --local-dir qa-models
```

Training (one GPU; `RUN` holds `scripts/train_qa.py`, `data/training_documents.jsonl` and `tokenizer/`, the tokenizer
files from `q3_diverse_qa/base/`):

```
sbatch --partition=gpu --gres=gpu:1 --time=06:30:00 --job-name=prosebase --export=ALL,COND=q1_diverse_prose,PHASE=base retrain/train_qa.sbatch
sbatch --partition=gpu --gres=gpu:1 --time=04:00:00 --mem=24G --job-name=prosecont --dependency=afterok:<base job id> --export=ALL,COND=q1_diverse_prose,PHASE=continue retrain/train_qa.sbatch
```

On 54 titles, the QA and prose base runs took about 4.5 hours each on one L40S. On all 60 titles, a continuation took about 3 hours. `PREFLIGHT=1` runs a 12-step CPU check
of the same phase first. The QA arm also saves checkpoints at the prose arm's token totals (`--save-at-tokens`, see
the script's docstring).

Evaluation (CPU or GPU):

```
py retrain/eval_qa.py --ckpt runs/q3_diverse_qa/continue/ckpt-step53792 --data qa-data/data --tokenizer-dir qa-models/q3_diverse_qa/base --out evals
py retrain/eval_qa.py --summarize evals
```

The training runs used Python 3.12.3, torch 2.13.0, transformers 5.14.1 and tokenizers 0.22.2. The evaluations used
Python 3.14.0, torch 2.13.0 (CPU), transformers 4.57.6 and tokenizers 0.22.2.

## License

The code is covered by the Apache License 2.0 in the repository's top-level `LICENSE`. The data and the checkpoints
trained on it are covered by `LICENSE` in this directory. The data covers only titles licensed under CC BY 4.0;
six CC BY-NC-SA 4.0 titles were removed.
