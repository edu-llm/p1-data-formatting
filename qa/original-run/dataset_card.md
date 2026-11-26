# Dataset Card

## Dataset Name

`openstax_stage2_v4_llm_augmented_k4_no_pack_300m`

## Purpose

This dataset was built to test whether QA-form augmentation improves retrieval of educational claims compared with matched diverse prose.

It is the Stage 2 real educational-passage release for the P1 QA augmentation experiment.

## Source Material

The release is based on OpenStax-derived educational passages.

Each source record contains educational content, source-grounded claims, accepted answers, and held-out evaluation questions.

The training rewrites are generated from source claims.

Held-out questions are not used as training variants.

## Conditions

q0 normal fact:

- Direct fact rendering.
- Used as a simple baseline.

q1 diverse prose:

- LLM-generated diverse prose rewrites.
- Same claim release as q3.
- No QA formatting.

q3 diverse QA:

- LLM-generated diverse question-answer renderings.
- Same claim release as q1.
- Main treatment condition.

q4 source-grounded tutorial:

- Not included in the final Stage 2 continuation.
- Still needed if the claim is that QA beats other structured educational formats.

## Counts

- Source passages: `1,962`
- Claims: `5,886`
- Training documents: `70,632`
- Documents per included arm: `23,544`
- Held-out eval questions: `11,774`
- Exact q3 training-probe questions: `23,544`
- Variants per claim: `4`
- Sequence length: `512`
- Packing: disabled

## One-Pass Target Tokens

q0 normal fact:

- Documents: `23,544`
- Target tokens: `530,692`

q1 diverse prose:

- Documents: `23,544`
- Target tokens: `585,401`

q3 diverse QA:

- Documents: `23,544`
- Target tokens: `623,510`

## Generation

q1 and q3 were generated with TrueFoundry `openai-group/gpt-5.4-mini`.

The generation run accepted `5,886` claims and rejected `67` rewrites.

The run used `20` workers and took about `402.9` seconds.

## Tokenizer

Tokenizer:

`allenai/OLMo-Ladder-760M-0.5xC@c8f6875e640a985de0709e8be1f38eef0cb4bc48`

Tokenizer backend:

- `transformers_auto_tokenizer`
- `transformers==4.48.3`
- `tokenizers==0.21.4`

## Validation

Validation checked:

- Source grounding.
- Coverage.
- Condition structure.
- Held-out wording leakage.
- Source ledger integrity.
- Evaluation manifest integrity.

Validation boundary:

Token-budget matching and GPU training were separate gates.

## Hash Anchors

Source ledger:

`bcfc3da330f58c1812fe04414b22da2aa3bb6a04a4650ca65c6a9f6423448780`

Rendered corpus:

`e6efd59bd9785ef86b19e29e91b0a52d504ec45818342aa9d6dc590b283389cb`

Evaluation manifest:

`7ecb9e94ef6067c7c0a0241112b443879bc8bc69ae84b99137d1034bae1272c1`

## Included Files

The frozen dataset artifacts are included in:

`openstax_stage2_v4_llm_augmented_k4_no_pack_300m/`

The rewrite audit records are included in:

`openstax_stage2_v4_llm_augmented_k4_gpt54mini_rewrites/`

Included dataset files:

- `source_ledger.jsonl`
- `rendered_corpus.jsonl`
- `evaluation_manifest.jsonl`
- `exact_training_manifest.jsonl`
- `build_report.json`
- `validation_report.json`
- `generation_report.json`
- `accepted_rewrites.jsonl`
- `rejected_rewrites.jsonl`

The raw provider response envelope file is not included.

If the team publishes the dataset publicly, confirm the licensing and attribution requirements for the OpenStax-derived material.
