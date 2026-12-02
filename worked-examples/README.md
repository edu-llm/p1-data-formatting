# Worked examples and faded scaffolds

Code and results for the worked-example experiment: continued pretraining on math word problems written as final
answers only, as complete worked solutions, or as solutions whose steps fade out, under a fixed token budget.

## The experiment

- **Base model.** The public DataDecide no-FLAN 300M checkpoint, `allenai/DataDecide-dolma1_7-no-FLAN-300M` at commit
  `cefd15e4` (Apache-2.0). Its weights' SHA-256 and those of the six trained checkpoints are in
  `models/model_summary.json`.
- **Training data.** 5,000 GSM8K seed families with two instances each (10,000 instances: 3,333 answer-augmented, 3,333
  rephrased, 1,667 self-verification, 1,667 FOBAR), written with MetaMathQA's prompts and code (commit `fe667b14`, see
  `metamath_src/`) with Claude Sonnet 5.5 as the writer. An instance was kept only if its final answer matched the gold
  answer and neither of two LLM judges (Claude Sonnet 5.5 and Gemini 4 Argon) flagged a reasoning error or slip.
  `docs/data_rebuild.md` describes every stage.
- **Arms.** One epoch over a pre-built token stream, global batch 131,072 tokens (64 windows of 2,048 tokens).

  | Arm | Document | Passes over its corpus | Tokens |
  | --- | --- | ---: | ---: |
  | `bare` | problem and final answer | 298 | 200,015,872 |
  | `complete` | problem, full steps, answer | 97 | 200,015,872 |
  | `fade_ordered` | five support levels in decreasing order | 19.43 | 200,015,872 |
  | `fade_shuffled` | the same documents in random order | 19.43 | 200,015,872 |
  | `bare_pm` | bare, pass-matched to the fade arms | 19.43 | 12,976,128 |
  | `complete_pm` | complete, pass-matched to the fade arms | 19.43 | 39,976,960 |

- **Evaluation sets.** The holdout: 5,606 prompts from 1,488 families (3,247 GSM8K prompts from 742 families, 2,359
  MATH prompts from 746), sharing no family with training. The pipeline built 5,626 prompts from 1,500 families; the
  20 prompts of 12 families with wrong gold answers are left out. Two further sets: near transfer (1,667 prompts) and
  the GSM8K test set (1,319).
- **Sampling.** Eight samples per prompt at temperature 0.7 and top-p 0.95, in two conditions: *Open* (the problem
  alone, 512-token cap with stop rules) and *Direct* (`Problem: q` then `Answer:`, stop at the first newline, 128-token
  cap).
- **Grading.** Each prompt's eight samples are graded by an LLM judge (Claude Sonnet 5.5, prompt in
  `leaf_instructions/grade_prompt_8samples.md`) and by a rule grader (`gen/grader/math_equiv.py`: the first answer
  field against the full gold, plain numbers exactly, anything else with math-verify). The reported results use the
  judge's grades; the rule grader's are in the `*_rule_*` files.
- **Metrics.** Pass@8 (any of the eight samples correct), PassRatio@8 (the fraction correct) and maj@8.

## Results

Holdout, judge grades (`results/holdout/summary_judge_open.md` and `summary_judge_direct.md`). Pass@8 intervals are
95% Wilson intervals; PassRatio@8 intervals are 95% family-cluster bootstrap intervals (5,000 draws). Each arm was
trained once, so the intervals reflect only the sampling of evaluation items.

| Arm | Open Pass@8 | Open PassRatio@8 | Direct Pass@8 | Direct PassRatio@8 |
| --- | --- | --- | --- | --- |
| base | 4.69% [4.17, 5.28] | 0.68% [0.58, 0.78] | 6.58% [5.96, 7.26] | 1.07% [0.91, 1.23] |
| bare | 8.01% [7.33, 8.75] | 4.09% [3.62, 4.59] | 7.97% [7.29, 8.71] | 4.12% [3.63, 4.62] |
| complete | 16.61% [15.66, 17.60] | 3.22% [2.92, 3.53] | 3.34% [2.90, 3.84] | 1.38% [1.09, 1.70] |
| fade_ordered | 15.91% [14.98, 16.89] | 2.72% [2.50, 2.95] | 4.66% [4.13, 5.24] | 2.07% [1.66, 2.52] |
| fade_shuffled | 16.57% [15.62, 17.57] | 3.12% [2.83, 3.42] | 4.01% [3.53, 4.56] | 1.63% [1.31, 1.98] |
| bare_pm | 16.68% [15.73, 17.68] | 2.91% [2.68, 3.14] | 17.96% [16.98, 18.99] | 3.20% [2.96, 3.44] |
| complete_pm | 17.75% [16.77, 18.77] | 3.29% [3.02, 3.58] | 7.12% [6.47, 7.82] | 1.83% [1.51, 2.17] |

| File | Contents |
| --- | --- |
| `results/holdout/summary_{judge,rule}_{open,direct}.{md,json}` | Per-arm results on the holdout |
| `results/holdout/contrasts_{judge,rule}_{open,direct}_{all,gsm,math}.{md,json}` | Paired contrasts with family-cluster bootstrap intervals and sign-flip p values (100,000 permutations), on all prompts and by source |
| `results/extra/summary_judge_{near_transfer,gsm8k_test}_{open,direct}.{md,json}` | Per-arm results on the two further sets |
| `results/extra/contrasts_judge_{near_transfer,gsm8k_test}_open.{md,json}` | Paired contrasts on the two further sets (each prompt its own cluster) |

## Data, samples and checkpoints

| What | Where |
| --- | --- |
| Training instances, evaluation sets, every sample and both graders' grades, the judge prompt and the rule grader | [nzhao721/worked-examples-data](https://huggingface.co/datasets/nzhao721/worked-examples-data) |
| The six trained checkpoints (Hugging Face Llama format) | [nzhao721/worked-examples-models](https://huggingface.co/nzhao721/worked-examples-models) |

`data/dataset_manifest.json` gives the SHA-256 and size of each file the pipeline wrote, including the six token
streams, so a rebuilt copy can be checked against it.

## Layout

| Path | Contents |
| --- | --- |
| `gen/` | Data pipeline, packer, sampler, graders, judge-item builders and analysis scripts |
| `gen/grader/` | The rule grader, its regression tests and the scripts it was adapted from |
| `farmshare/` | Slurm jobs and helpers for packing, training, checkpoint conversion and scoring |
| `leaf_instructions/` | Instructions and prompts for the writer, the data judges and the grading judge (`<WORKDIR>` is this directory) |
| `metamath_src/` | The pinned MetaMath commit and its license (the code itself is not copied) |
| `data/` | Split, training and pack summaries, per-arm pack manifests, and `dataset_manifest.json` |
| `models/model_summary.json` | Base and trained checkpoint hashes and the training settings |
| `results/` | The analysis outputs listed above |
| `docs/data_rebuild.md` | How the training and evaluation data were produced, stage by stage |

## Reproducing

Commands run from this directory with Python 3.12 or later. Scripts that need math-verify (0.9.0) run in an
environment with it installed. `holdout.jsonl` is the released `data/holdout.jsonl` (5,606 prompts); the pipeline's
own `data/final/pack/eval/holdout_bare.jsonl` has the same fields and all 5,626 prompts.

```
py gen/pack_arms.py <GPT-NeoX tokenizer.json> data/final_train/train_rows.jsonl data/final_train/pack_v2/tokenized
sbatch --partition=gpu --gres=gpu:1 --export=ALL,ARM=bare farmshare/train_arm.sbatch
py gen/sample_eval.py <HF Llama-format checkpoint> holdout.jsonl bare_open.jsonl --prompt-mode open --stop rules --cap 512
py gen/score_parallel.py bare_open.jsonl holdout.jsonl --out bare_open_rule.jsonl --mode open
py gen/make_grade8_items.py --holdout holdout.jsonl --out-dir items/grade8 bare=bare_open.jsonl:open --batch-size 8
# one Claude Sonnet 5.5 session per batch file, following leaf_instructions/grade_judge.md, writes the verdicts
py gen/judge_per_prompt.py --holdout holdout.jsonl --run-name sonnet --out-dir judged items/grade8
py gen/arm_summary.py --out-json summary.json --out-md summary.md bare=judged/bare_open_judge.jsonl complete=judged/complete_open_judge.jsonl
py gen/analyze_arms.py --arm bare=judged/bare_open_judge.jsonl --arm complete=judged/complete_open_judge.jsonl --source gsm --out-json report.json --out-md report.md
py gen/repermute.py --report report.json --arm bare=judged/bare_open_judge.jsonl --arm complete=judged/complete_open_judge.jsonl --source gsm --permutations 100000 --out-json report100k.json --out-md report100k.md
py gen/plot_figure1.py --summary results/holdout/summary_judge_open.json --out figure1_pass8_passratio8.pdf
py gen/plot_figure2.py --out figure2_formats.pdf
```

The released samples and grades on the Hugging Face Hub let the scoring and analysis steps run without sampling.
`farmshare/` jobs take their run directory from `RUN` (default `/scratch/users/$USER/agent-runs/we-redo`) and the
OLMo-core worked-example scripts from `WE_CORE`.

## License

The code is covered by the Apache License 2.0 in the repository's top-level `LICENSE`. See `NOTICE.md` for
third-party material.
