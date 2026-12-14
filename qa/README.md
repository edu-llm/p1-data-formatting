# QA formatting

Code and records for the QA-formatting experiment: does a language model answer questions about trained facts more
reliably when the facts are trained as question-answer pairs rather than as prose?

The claims come from 1,962 OpenStax passages (5,886 claims, four renderings each). Each arm trains a 162,462,720-parameter
GPT-2-style model from scratch on one rendering of every claim:

| Arm | Condition id | Rendering |
| --- | --- | --- |
| Normal fact | `q0_normal_fact` | the claim stated once, plainly |
| Diverse prose | `q1_diverse_prose` | LLM-written prose rewrites |
| Diverse QA | `q3_diverse_qa` | LLM-written question-answer pairs |

Each arm has a base run and a continuation from the base's final checkpoint. Models are scored on 11,774 held-out
questions about the trained claims (new wording, same claims) and on the 23,544 training QA questions.

## Data and checkpoints

| What | Where |
| --- | --- |
| Passages, training documents, held-out and training-probe questions, rewrites, build reports | [nzhao721/qa-formatting-data](https://huggingface.co/datasets/nzhao721/qa-formatting-data) |
| The six retrain checkpoints the paper reports (each arm's base and continuation) | [nzhao721/qa-formatting-models](https://huggingface.co/nzhao721/qa-formatting-models) |

`original-run/README.md` maps the released files to the names used in the original run's records and gives their
SHA-256.

## Layout

| Path | Contents |
| --- | --- |
| `retrain/train_qa.py` | Trains one phase of one arm from the released training documents |
| `retrain/train_qa.sbatch` | The Slurm job that ran it (one GPU, 4 CPUs, 16 GB) |
| `retrain/eval_qa.py` | Format evaluation (six prompt templates), containment split, log-probability readout |
| `retrain/results/` | Retrain evaluation results: one `summary.json` per evaluated checkpoint (rates, item counts, prompt strings) and `summaries.csv`, which collects them |
| `original-run/` | Model card, dataset card, metrics summary and build reports of the original run |
| `synthetic-preflight/` | Configurations, summaries and logged histories of the two synthetic-data preflight runs (corpus, code and checkpoints lost) |
| `five-seed-replication/` | Results of the five-seed replication: write-up, metrics, figures, checkpoint hashes, checksums and a verifier for its archived predictions |
| `LICENSE` | License of the OpenStax-derived data and of the checkpoints trained on it |

## Runs

**Original run (July 2026).** Trained with code that was not released. Its settings are in the W&B project `eduLLM/p1qa`
(groups `stage2-openstax-v4-llm-k4-nopack-300m-orcd-r1` for the base runs and
`stage2-openstax-v4-final-q1q3-continue-200m-orcd-r1` for the continuations), and its results are in
`original-run/metrics_summary.json`.

**Retrain (November 2026).** All three arms, base and continuation, trained again from the released training documents
with `retrain/train_qa.py`, which reimplements the original training loop from the logged settings (the script's
docstring lists them). One seed per arm.

| Arm | Base (103,978 steps) | Continuation (60,000 steps) |
| --- | --- | --- |
| Normal fact | trained, evaluated | trained, evaluated |
| Diverse prose | trained, evaluated | trained, evaluated |
| Diverse QA | trained, evaluated | trained, evaluated |

Held-out first-answer accuracy (11,774 questions; the first `Answer:` field of one greedy continuation must match an
accepted answer), from `retrain/results/`:

| Arm | Checkpoint | Standard QA | Question only | Chat | Prose prefix | Short answer | "Answer is" |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal fact | base | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Normal fact | continuation | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse prose | base | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse prose | continuation | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Diverse QA | base | 53.66% | 36.10% | 0.03% | 0.01% | 0.00% | 9.50% |
| Diverse QA | continuation | 63.66% | 39.55% | 0.20% | 0.13% | 0.04% | 10.72% |

**Synthetic preflight (July 2026).** Diverse prose and diverse QA models trained from scratch on facts about
fictional people, then instruction fine-tuned on QA pairs. Only the W&B records survive; `synthetic-preflight/` holds
them with the recipe and results.

**Five-seed replication (August 2026).** A second version of the experiment with a different training implementation:
five paired seeds each of diverse prose, diverse QA and a source-grounded tutorial arm, each trained in a single run to
a 600M-token cap on a re-filtered release (5,608 claims from 1,959 passages, 11,218 held-out questions), plus three
single-seed mixture runs. It has no normal-fact arm or continuation. Diverse QA averaged 57.51% and diverse prose 0.79%
(first nonempty line, exact match). `five-seed-replication/` holds its results, copied unchanged from
[edu-llm/p1-qa-results at commit 363209d](https://github.com/edu-llm/p1-qa-results/tree/363209d0c09a9dd1ab17322f0b15f4fbdfb8789c/results/v5),
so `SHA256SUMS` still verifies; paths in its `REPRODUCE.md` that start with `results/v5/` refer to
`qa/five-seed-replication/` here. Its training code, prompt templates, per-question records and checkpoints are not in
this repository; `five-seed-replication/ARTIFACTS.md` lists them.

## Reproducing

Download the data and a tokenizer:

```
hf download nzhao721/qa-formatting-data --repo-type dataset --local-dir qa-data
hf download nzhao721/qa-formatting-models --include "q3_diverse_qa/base/*token*" --local-dir qa-models
```

Training (one GPU; `RUN` holds `scripts/train_qa.py`, `data/training_documents.jsonl` and `tokenizer/`, the tokenizer
files from `q3_diverse_qa/base/`):

```
sbatch --partition=gpu --gres=gpu:1 --time=08:00:00 --job-name=prosebase --export=ALL,COND=q1_diverse_prose,PHASE=base retrain/train_qa.sbatch
sbatch --partition=gpu --gres=gpu:1 --time=05:00:00 --job-name=prosecont --dependency=afterok:<base job id> --export=ALL,COND=q1_diverse_prose,PHASE=continue retrain/train_qa.sbatch
```

A base run took 5 to 6 hours and a continuation about 3.5 hours on one GPU. `PREFLIGHT=1` runs a 12-step CPU check
of the same phase first. The QA arm also saves checkpoints at the prose arm's token totals (`--save-at-tokens`, see
the script's docstring).

Evaluation (CPU or GPU):

```
py retrain/eval_qa.py --ckpt runs/q3_diverse_qa/continue/ckpt-step60000 --data qa-data/data --tokenizer-dir qa-models/q3_diverse_qa/base --out evals
py retrain/eval_qa.py --summarize evals
```

The training runs used Python 3.12.3, torch 2.13.0, transformers 5.14.1 and tokenizers 0.22.2. The evaluations used
Python 3.14.0, torch 2.13.0 (CPU), transformers 4.57.6 and tokenizers 0.22.2.

## License

The code is covered by the Apache License 2.0 in the repository's top-level `LICENSE`. The data and the checkpoints
trained on it are covered by `LICENSE` in this directory: CC BY 4.0, except material from six titles under
CC BY-NC-SA 4.0.
