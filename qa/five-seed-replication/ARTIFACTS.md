# V5 artifact index

The August results cover the five-seed V5 R5 study and the three single-seed V5.3 mixture runs.
The [July V4 release](https://github.com/edu-llm/p1-data-formatting/tree/9f5c465998dd7f4cd9365e502e7e8c69a8de48d1/qa/original-run) has its own dataset, checkpoints, and hashes.

| Artifact | Contents | Availability |
| --- | --- | --- |
| [V5 report and figures](README.md) | Primary QA versus prose result, tutorial control, prompt formats, and mixture pilot | In this directory |
| [Metrics and provenance](metrics.json) | Counts for 15 core runs, 60 prompt evaluations, and three mixtures, with input and result SHA-256 values | In this directory |
| `qa-v5-r5-evaluations.tar.gz` | Frozen V5 inputs, final analysis, core per-question records, and prompt-format records | Verified recovery archive available through the project team |
| `qa-v53-mixture-evaluations.tar.gz` | Per-question records, summaries, and result files for the three pilot runs | Verified recovery archive available through the project team |
| V5 R5 final checkpoints | Five seeds each for diverse prose, diverse Q&A, and tutorials | Project storage, with [weight hashes](checkpoint-sha256.tsv) |
| V5.3 final checkpoints and training state | One seed each for facts only, QA and prose, and QA with prose and facts | Project storage, with [final weight hashes](checkpoint-sha256.tsv) |

## Dataset

The frozen V5 release uses 5,608 trained claims from 1,959 OpenStax passages and 11,218 held-out question wordings.
The held-out questions ask about the trained claims.
The V5 recovery archive contains the source ledger, rendered corpus, held-out and exact-training evaluation manifests, and build and validation reports.
The V5.3 recovery archive uses the same held-out questions.
The full V5.3 run retains the mixture manifests and training configuration in project storage.
See the [V5 data license notice](DATA_LICENSE.md) for attribution and the six-title correction.

## Models

The core runs trained 162,462,720-parameter GPT-2-style models from scratch using a pinned OLMo tokenizer.
The core and pilot results record final checkpoints for each arm and seed.
The [checkpoint manifest](checkpoint-sha256.tsv) identifies the `model.safetensors` file for each of the 18 final checkpoints by experiment, condition, seed, and SHA-256.
The digests were computed against the archived weights on November 28, 2026.
These are research checkpoints for the retrieval experiment.

## Using the checksums

Match an archive to the corresponding `provenance_sha256` entry in [metrics.json](metrics.json).
The core-run entries also record hashes for each result JSON and per-question evaluation file.
The [rescore command](REPRODUCE.md) verifies both recovery archives and checks their recorded scores against the summaries.
