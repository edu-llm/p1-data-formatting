# Original run

Records of the original QA-formatting run (July 2026), copied from the earlier release repository
[edu-llm/p1-qa-results](https://github.com/edu-llm/p1-qa-results) at commit `bc5c845`.

| File | Contents |
| --- | --- |
| `model_card.md` | Architecture, runtime stack, token counts, final losses, scores and W&B run ids of every run |
| `dataset_card.md` | Dataset counts, generation, tokenizer and validation of the release |
| `metrics_summary.json` | The run's results in machine-readable form |
| `model_summary.json` | Checkpoint hashes and run settings |
| `dataset_manifest_summary.json` | Dataset hash anchors |
| `reports/` | Build, validation and rewrite-generation reports |

The cards refer to files under the earlier repository's `data/` and `models/` folders. Those files are now on the
Hugging Face Hub under shorter names, byte for byte the same (SHA-256 checked):

| Original file | Released as | SHA-256 |
| --- | --- | --- |
| `source_ledger.jsonl` | `qa-formatting-data/data/passages.jsonl` | `bcfc3da330f58c1812fe04414b22da2aa3bb6a04a4650ca65c6a9f6423448780` |
| `rendered_corpus.jsonl` | `qa-formatting-data/data/training_documents.jsonl` | `e6efd59bd9785ef86b19e29e91b0a52d504ec45818342aa9d6dc590b283389cb` |
| `evaluation_manifest.jsonl` | `qa-formatting-data/data/heldout_questions.jsonl` | `7ecb9e94ef6067c7c0a0241112b443879bc8bc69ae84b99137d1034bae1272c1` |
| `exact_training_manifest.jsonl` | `qa-formatting-data/data/training_probe_questions.jsonl` | `3dfbb478d8b556cc68779572f3aee376c7d9d0262e0e9c3cd06c94fbdb813ebd` |
| `accepted_rewrites.jsonl` | `qa-formatting-data/data/rewrites.jsonl` | `ec12a48d1d198b644a139c286c62b1af32941f81038a67b5c689096aabe32dea` |
| `rejected_rewrites.jsonl` | `qa-formatting-data/reports/rejected_rewrites.jsonl` | `73aaf4e50502320825c4fcb3665dc10cc08482162466b7b728463746610336d6` |
| `q1_diverse_prose_final/model.safetensors` | `qa-formatting-models/openstax_prose/model.safetensors` | `84a78f8379f6d912f01e1206856df00a9c8e7a0a7d8d907120398b34b247261b` |
| `q3_diverse_qa_final/model.safetensors` | `qa-formatting-models/openstax_qa/model.safetensors` | `8fad206f3fbe2e460cfd3ee7c143f3b1d4f54d99c293128475079140f500e2d7` |

The dataset card's per-row "CC BY 4.0" license is corrected by `../LICENSE`.
