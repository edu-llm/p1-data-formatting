# Synthetic preflight

Records of the synthetic-data preflight in the QA-formatting paper (Table 1 and the instruction fine-tuning result in
Section 3.5). Two GPT-2-style models were trained from scratch on facts about fictional people, one on diverse prose
renderings and one on diverse QA renderings, then instruction fine-tuned on QA pairs and scored again. The preflight
was a mechanism and pipeline check run before the OpenStax experiment.

## What is here

| File | Contents |
| --- | --- |
| `diverse_prose_run.json`, `diverse_qa_run.json` | Each run's full configuration and final summary, exported from W&B |
| `diverse_prose_history.csv`, `diverse_qa_history.csv` | Each run's logged history: pretraining every 100 steps, fine-tuning every 100 steps, evaluation scores |

The runs are in the W&B project `eduLLM/p1hypothesis-stage1-scratch`, group `stage1-scratch-16x-balanced-orcd`:

| Arm | Run ID | W&B run |
| --- | --- | --- |
| Diverse prose | `stage1_scratch_verify_16x_balanced_c2_20260724` | `60e797f52bdd09bf` |
| Diverse QA | `stage1_scratch_verify_16x_balanced_c3_20260724` | `1344aa80355efb0c` |

## What is not here

The synthetic corpus, the training and evaluation script (`data/stage1_synthetic/v1/scratch_stage1_verify.py` in the
original repository) and the checkpoints were stored only on the MIT ORCD cluster and were lost with that allocation.
The preflight therefore cannot be rerun from released files; the records above are what remains.

## Recipe (from the run configurations)

| Setting | Value |
| --- | --- |
| Model | GPT-2-small geometry: 12 layers, width 768, 12 heads, 512-token context, no dropout; Dolma2 tokenizer used by OLMo-Ladder (same architecture as the OpenStax runs) |
| Seed | 20260724 |
| Hardware | 1 NVIDIA H100 80GB GPU per run |
| Pretraining | 24,000 steps of 96 sequences (8 per device, 12 accumulation steps); peak learning rate 0.001 with 1,000 linear warmup steps, then cosine decay to 0.0001; weight decay 0.1; gradient clipping at norm 1; bf16 autocast |
| Pretraining tokens | 1,084,577,661 (diverse prose) and 967,188,232 (diverse QA) |
| Instruction fine-tuning | 5,000 steps of 48 sequences (8 per device, 6 accumulation steps); constant learning rate 0.0003, no warmup; weight decay 0.01; gradient clipping at norm 1; sequence length 512; QA pairs for 10,000 training people (`forms_per_person` 5), sampling seed 20260727 |
| Evaluation | 12,000 held-out-wording questions (selection `balanced_1000_cap24_people`); up to 32 new tokens; first-answer-field accuracy and full-continuation exact match |

The optimizer class and decoding settings are not recorded in the configurations.

## Results

| Arm | Raw first-answer accuracy | After instruction fine-tuning | Exact match (both) |
| --- | --- | --- | --- |
| Diverse prose | 0.00% (0 / 12,000) | 2.06% (247 / 12,000) | 0.00% |
| Diverse QA | 59.01% (7,081 / 12,000) | 2.09% (251 / 12,000) | 0.00% |

The same numbers are in `../original-run/metrics_summary.json` under `stage1_synthetic`.
