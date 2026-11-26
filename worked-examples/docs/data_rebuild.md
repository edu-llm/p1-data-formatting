> This document describes how the training and holdout data were produced. The data files are on the Hugging Face Hub (`nzhao721/worked-examples-data`), not in this repository; `data/dataset_manifest.json` lists the SHA-256 of the files this pipeline wrote. `metamath_src/` holds only the pinned commit and license: fetch the MetaMath code at that commit to run the early stages.

# Worked-example dataset rebuild (MetaMath recipe, Claude Sonnet 5.5 as writer)

This folder records how the worked-example datasets were produced: MetaMath's four augmentations (AnsAug, Rephrased,
SV, FOBAR) regenerated with MetaMath's own prompts and code (`metamath_src/`, pinned commit in
`metamath_src/COMMIT`, Apache-2.0) and Claude Sonnet 5.5 as the writer, then verified by answer matching and by two
judges (Claude Sonnet 5.5 and Gemini Argon). It holds the code, the prompts the writer and judge leaves read, one
record file per stage (each request with its reply or verdicts), and the assembled data. The orchestration (batching,
paste-prompts, progress monitors, per-wave logs) was removed after the run; it did not shape the data.

The pipeline writes its files into `data/` and `work/`; this repository keeps only the summaries and manifests in
`data/`. Commands run from this folder with `py -X utf8`. Scripts that
need math-verify (`filter_answers.py`, `score_samples.py`, `score_parallel.py`) run with the grader venv's Python.

## Final datasets
| set | what | file |
|---|---|---|
| training | 5,000 GSM8K families, 2 rows each = 10,000 instances: 3,333 AnsAug, 3,333 Rephrased, 1,667 SV, 1,667 FOBAR | `data/final_train/train_rows.jsonl`, `train_summary.json` |
| holdout | 1,500 families (750 GSM8K, 750 MATH), 5,626 unique prompts (3,262 GSM, 2,364 MATH) | `data/final/pack/eval/holdout_bare.jsonl` (sha256 in `holdout_summary.json`) |
| training streams | six token streams (bare, complete, fade_ordered, fade_shuffled, bare_pm, complete_pm) | `data/final_train/pack_v2/tokenized/` |
| extra eval sets | near-transfer, dev buffer, GSM8K test | `data/evalsets/` |

The analyses and the released holdout leave out the 20 prompts of 12 families whose gold answers are wrong, so they
use 5,606 prompts from 1,488 families. Training and holdout share no family and no normalized question. Base model: the public DataDecide no-FLAN 300M
(`allenai/DataDecide-dolma1_7-no-flan-300M`); its holdout score is in `data/final/eval_base/score.txt`.

## How the data was made
Each stage reads the previous stage's file. Every stage is one file with one row per item, covering training,
holdout and replacement families alike (the leaves ran in waves and rounds; that is not recorded because it did not
affect the data): `data/rewrite.jsonl`, `data/answer.jsonl`, `data/judge.jsonl`. The writer never saw the gold. The
request a leaf received is the prompt file's text (`metamath_src/configs/`), a blank line, then the row's `tail`.

1. **Families and split** (`gen/stage0_families.py`, seed 0). Reads MetaMath's cleaned seeds and backward questions
   from `work/mm_run/data` (made by running `metamath_src/code/main_create_backward_questions.py` unchanged) and
   writes `data/families.jsonl`, `split_summary.json`. Training patterns AR 1666, AS 834, AF 833, RS 833, RF 834 over
   5,000 primary families, plus a buffer of same-pattern families; holdout 750 GSM8K + 750 MATH families.
2. **Rewrite** (`make_rewrite_items.py`). The writer produces the rephrasings and the SV declarative rewrites with
   MetaMath's own rewrite prompts (`metamath_src/configs/`). One problem per leaf (the two holdout rephrasings of a
   question share a leaf). Output: `data/rewrite.jsonl`, 8,980 rows (`item_id`, `fid`, `source`, `kind`,
   `prompt_file`, `tail`, `sv_base_text`, `writer_model`, `completion`). The request a leaf saw is the prompt file's
   text, a blank line, then `tail`; the script regenerates every request field exactly. Training, holdout and
   replacement (refill) families are in the same file.
3. **Answer** (`make_answer_items.py`). The writer solves the original, rephrased, SV and FOBAR questions with
   MetaMath's solution prompts, one request per leaf (a family's rows never shared a leaf).
4. **Filter** (`filter_answers.py`). MetaMath's answer parser; a row is kept only if its answer equals the gold.
   Replies damaged by shell expansion of `$` are flagged and dropped. Output: `data/answer.jsonl`, 16,997 rows: the
   request fields and gold from `make_answer_items.py`, the writer's `reply` and `writer_model`, and what the filter
   derives from the reply (`pred`, `match`, `steps`, `final_line`, `has_answer_line`, `corrupt`, `eq_*`).
   `filter_answers.py data/answer.jsonl <out>` recomputes the derived fields; math-verify (grader venv) decides
   60 MATH rows that fall back to a plain string match without it.
5. **Judge** (`make_judge_items.py`, `compare_judges.py`). Both judges read each solution as a training document would
   show it, in batches of about 25 from different families. GSM rows use `leaf_instructions/judge_prompt_gsm.md`, MATH
   holdout rows use `leaf_instructions/judge_prompt_math.md`. A row is dropped if either judge says `error` or `slip`.
   Output: `data/judge.jsonl`, 14,984 rows with both judges' labels (`A` Claude Sonnet 5.5, `B` Gemini Argon) and the
   drop flags. `make_judge_items.py data/answer.jsonl <out>` rebuilds exactly the items the judges read, and
   `compare_judges.py data/judge.jsonl` recomputes the flags and prints the agreement statistics.
6. **Refill** (`refill.py`). A slot whose family failed gets the next unused buffer family of the same pattern, which
   goes through steps 2 to 5 again; this took three rounds (308, 35 and 2 slots). The replacements are the non-primary
   occupants of each slot in `data/slots.json`, and `make_rewrite_items.py refill` and `make_answer_items.py refill`
   build their requests. `refill.py --state-dir <new dir>` starts from the primary families and finds the first
   round's 308 failed slots again.
7. **Assemble** (`assemble_train.py`, `assemble_holdout.py`). Training rows come from the last occupant of each slot.
   The holdout keeps the original question plus each rewrite that matched, was not flagged, and was not a
   near-duplicate (difflib similarity of 0.9 or more). The holdout script also runs the leak check against the
   training set (`--train data/final_train`).
8. **Streams** (`pack_arms.py`, `check_pack.py`). Render and tokenize the training rows into the six arms. See the
   module docstring of `pack_arms.py` for the document formats, masks and packing, and for what changed from the
   original OLMo-core pipeline (commit 0f479cf0).

```
py -X utf8 gen/assemble_train.py --out data/final_train
py -X utf8 gen/assemble_holdout.py --train data/final_train
py -X utf8 gen/pack_arms.py <GPT-NeoX tokenizer.json> data/final_train/train_rows.jsonl data/final_train/pack_v2/tokenized
py -X utf8 gen/check_pack.py <GPT-NeoX tokenizer.json> data/final_train/train_rows.jsonl data/final_train/pack_v2/tokenized
py -X utf8 gen/make_eval_sets.py data/evalsets [--gsm8k-test test.jsonl]
```
`assemble_train.py` and `assemble_holdout.py` reproduced `train_rows.jsonl` and `holdout_bare.jsonl` (same sha256) byte for
byte from `answer.jsonl` and `judge.jsonl` when this README was written.

## Prompts that wrote the data
- `metamath_src/configs/`: MetaMath's own rewrite, solution and masking prompts, unchanged.
- `leaf_instructions/write.md`: what a writer leaf is told to do (read its batch, answer each request as the writer
  would, no tools, append one JSON line per item).
- `leaf_instructions/judge.md`: what a judge leaf is told to do.
- `leaf_instructions/judge_prompt_gsm.md`: the judging instructions for GSM rows (`judge_prompt.md` of the earlier
  `experiments/worked-examples-judge` audit, used unchanged). That folder was git-ignored and is gone from disk; this
  copy was recovered from the text a session read from it (two identical copies in the session transcript), so it
  matches what that session saw but is not a byte-checked original.
- `leaf_instructions/judge_prompt_math.md`: the MATH adaptation of the judging instructions, used for the MATH holdout rows.

## Evaluation and training tooling
- `gen/sample_eval.py`: 8 samples per prompt at temperature 0.7 and top-p 0.95 on CPU (needs an HF Llama-format
  checkpoint; `gen/olmo1_to_llama.py` converts the DataDecide OLMo 1 base). The Direct condition is the prompt
  `Problem: q\nAnswer:` with a 128-token cap; the Open condition is `Problem: q\n` with a 512-token cap.
- `gen/score_parallel.py` and `gen/score_samples.py`: first-answer grader (`gen/grader/math_equiv.py`, math-verify for
  non-numeric answers). math-verify has no working timeout on Windows, so `score_parallel.py` kills a worker stuck for
  20 s and counts the pair wrong; the pairs are listed in `data/final/eval_base/timeouts.json`.
- `gen/sampler_to_preds.py`, `gen/analyze_arms.py`, `gen/grader/olmo_shim`: files and paired family-cluster analysis in
  the form the released analysis scripts expect.
- `gen/eqcheck.py`: arithmetic check of solution steps (informational).
- `farmshare/`: training and data-check jobs for FarmShare (see the header of `train_arm.sbatch`). Not submitted by
  this folder's pipeline.

## Known quirks and limits
- Leaves must write with a file tool or Python, never inside a shell string: a shell expands `$` and silently deletes
  dollar amounts and LaTeX. `filter_answers.py` flags such replies (`corrupt`).
- Answers to the same family never share a leaf (they came out as copies in the first dry run).
- Writer and judge leaves cannot set a sampling temperature (MetaMath used 0.7).
- `metamath_src/data/` (the two seed files, 11.7 MB) is git-ignored: fetch `data/gsm8k_train.json` and
  `data/MATH_train.json` from github.com/meta-math/MetaMath at the commit in `metamath_src/COMMIT`.
