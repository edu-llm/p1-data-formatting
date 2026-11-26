# Model Card

## Scope

This model card describes the training runs used for the P1 QA augmentation result.

This repository includes the final q1 and q3 model checkpoint folders.

The ORCD source checkpoint paths are listed in `../results/artifact_index.md`.

The included `model.safetensors` files are research checkpoints, not deployment-ready educational QA models.

## Architecture

Model class:

`GPT2LMHeadModel`

Parameter count:

`162,462,720`

Task:

Causal language modeling over synthetic Stage 1 and educational Stage 2 corpora.

## Runtime Stack

Torch:

`2.6.0+cu124`

Transformers:

`4.48.3`

Stage 2 precision:

bf16 autocast.

Stage 2 sequence length:

`512`.

## Stage 1 Runs

C2 diverse prose:

- Run ID: `stage1_scratch_verify_16x_balanced_c2_20260724`
- W&B project: `p1hypothesis-stage1-scratch`
- W&B group: `stage1-scratch-16x-balanced-orcd`
- W&B run ID: `60e797f52bdd09bf`
- GPU: NVIDIA H100 80GB HBM3
- Tokens consumed: `1,084,577,661`
- Pretrain final loss: `0.3448078036`
- Raw held-out first-answer score: `0 / 12,000 = 0.00%`

C3 diverse QA:

- Run ID: `stage1_scratch_verify_16x_balanced_c3_20260724`
- W&B project: `p1hypothesis-stage1-scratch`
- W&B group: `stage1-scratch-16x-balanced-orcd`
- W&B run ID: `1344aa80355efb0c`
- GPU: NVIDIA H100 80GB HBM3
- Tokens consumed: `967,188,232`
- Pretrain final loss: `0.2138365420`
- Raw held-out first-answer score: `7,081 / 12,000 = 59.01%`

## Stage 2 Base Runs

q0 normal fact:

- Tokens consumed: `300,002,224`
- Final loss: `0.1651674807`
- Held-out first-answer score: `0 / 11,774 = 0.00%`
- W&B run ID: `b1c589dc16e4ba45`

q1 diverse prose:

- Tokens consumed: `330,923,069`
- Final loss: `0.3406253159`
- Held-out first-answer score: `137 / 11,774 = 1.16%`
- W&B run ID: `41b2a78c79a69696`

q3 diverse QA:

- Tokens consumed: `352,465,893`
- Final loss: `0.4242473245`
- Held-out first-answer score: `6,116 / 11,774 = 51.94%`
- W&B run ID: `74b3d72e71682c80`

## Stage 2 Final Continuation Runs

q1 diverse prose:

- Continuation tokens: `190,959,058`
- Total observed tokens: `521,882,127`
- Final continuation loss: `0.2124182135`
- Final held-out first-answer score: `14 / 11,774 = 0.12%`
- W&B project: `p1qa`
- W&B group: `stage2-openstax-v4-final-q1q3-continue-200m-orcd-r1`
- W&B run ID: `9dec5bb6e32fa6ef`
- Included checkpoint: `q1_diverse_prose_final/`
- `model.safetensors` SHA256: `84a78f8379f6d912f01e1206856df00a9c8e7a0a7d8d907120398b34b247261b`

q3 diverse QA:

- Continuation tokens: `203,389,251`
- Total observed tokens: `555,855,144`
- Final continuation loss: `0.3213637769`
- Final held-out first-answer score: `7,681 / 11,774 = 65.24%`
- Exact q3 training-probe score: `23,193 / 23,544 = 98.51%`
- W&B project: `p1qa`
- W&B group: `stage2-openstax-v4-final-q1q3-continue-200m-orcd-r1`
- W&B run ID: `045ca59f34b90fda`
- Included checkpoint: `q3_diverse_qa_final/`
- `model.safetensors` SHA256: `8fad206f3fbe2e460cfd3ee7c143f3b1d4f54d99c293128475079140f500e2d7`

## Use Limitation

These models were research probes.

They are not deployment-ready educational QA models.

The supported result is a format-comparison result, not a broad model-quality claim.
