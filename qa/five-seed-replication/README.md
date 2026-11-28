# Stage 2 V5 QA augmentation results

Diverse Q&A training improved retrieval of trained OpenStax claims through the standard QA prompt.
Across five paired seeds, Q&A averaged **57.51%** accuracy and diverse prose averaged **0.79%**, a gain of **56.72 percentage points** (paired 95% interval **54.22 to 59.22**).

**Protocol caveat.** Every run stopped after the first complete optimizer update that crossed the shared 600 million-token cap.
The written protocol required identical final observed token counts.
The frozen trainer produced different final totals and different optimizer step counts across conditions, so the results below use the recorded token-cap execution semantics.

## Five-seed comparison

We trained 15 GPT-2-style models from scratch, using the same architecture and five seeds per condition.
Each model saw 5,608 claims from 1,959 OpenStax source passages.
Evaluation used 11,218 held-out question wordings about those trained claims.
The primary metric was normalized exact match of the first nonempty generated line against the frozen answer key.
The paired training seed was the unit of inference.

| Training condition | Mean accuracy | Final observed tokens per seed | Optimizer steps per seed |
| --- | ---: | ---: | ---: |
| Q1 diverse prose | 0.79% | 600,000,700 | 188,904 |
| Q3 diverse Q&A | 57.51% | 600,000,234 | 176,912 |
| Q4 source-grounded tutorials | 0.25% | 600,004,882 | 118,393 |

![Mean accuracy across five seeds for each training format](figures/five-seed-accuracy.png)

Q&A beat prose in all five pairs.
The paired t-test gave a two-sided p-value of 3.81e-7, and a source-clustered sensitivity check gave a 95% interval of 55.95 to 57.47 percentage points.
With five pairs, the exact two-sided sign-flip check gives p = 0.0625.
Q&A beat the tutorial control by 57.26 percentage points (paired 95% interval 54.90 to 59.61 points, Holm-adjusted p = 1.44e-6).

## Prompt formats

We tested the ten prose and Q&A checkpoints on the same held-out questions under five prompt formats.
The Q&A advantage was largest under standard QA and was positive after Holm correction under question-only and chat prompts.

| Prompt | Q&A minus prose | Paired 95% interval | Holm-adjusted p |
| --- | ---: | ---: | ---: |
| Standard QA | +56.72 pp | +54.22 to +59.22 pp | Primary comparison |
| Question only | +45.71 pp | +43.03 to +48.39 pp | 4.75e-6 |
| Chat | +36.74 pp | +20.52 to +52.96 pp | 0.00979 |
| Short answer | +1.46 pp | -0.80 to +3.73 pp | 0.14760 |
| Answer is | -0.48 pp | -0.87 to -0.09 pp | 0.05574 |

![Signed accuracy differences by prompt format](figures/prompt-format-effects.png)

The source-span completion diagnostic used a source prefix in place of the question and is recorded in the metrics.
The findings apply to the tested task, trained claims, and prompt interfaces.
Unseen-claim transfer, unseen-source transfer, broad reasoning, and compute efficiency remain open questions.

## V5.3 exploratory mixture pilot

Each mixture used one seed and the same held-out evaluation set.
The two mixtures containing Q&A used a 50% Q&A token target.

| Training mixture | Correct out of 11,218 | Accuracy |
| --- | ---: | ---: |
| 100% unchanged facts | 0 | 0.00% |
| 50% Q&A, 50% prose | 4,054 | 36.14% |
| 50% Q&A, 25% prose, 25% facts | 5,244 | 46.75% |

![Single-seed mixture scores alongside the five-seed Q&A reference](figures/mixture-pilot.png)

The five-seed all-Q&A result is a reference point for the pilot.
The mixture results are directional and require replication before ranking the training recipes.

## Verification and provenance

An artifact audit recomputed both exact-match metrics from 841,350 V5 prediction records and 33,654 V5.3 prediction records.
The audit reproduced the per-seed scores, paired intervals, and format results.
The frozen holdout audit found zero answer-in-question or lexical-overlap failures under its rules for the same trained claim.
The blinded error review and an exact training replay from frozen inputs remain open.

The [machine-readable metrics](metrics.json) include per-seed counts, paired statistics, and SHA-256 digests for the source evidence.
The [file checksums](SHA256SUMS) cover the write-up, metrics, figures, guides, and verifier in this directory.
The [artifact index](ARTIFACTS.md) maps the results to their inputs, evaluations, and checkpoints.
The [reproducibility guide](REPRODUCE.md) shows how to rescore the archived predictions.
The source passages are derived from OpenStax, Rice University, via the [OpenStax paragraphs dataset](https://huggingface.co/datasets/HuggingFaceTB/openstax_paragraphs).
See the [V5 data license notice](DATA_LICENSE.md) for attribution and the correction covering six textbooks.
