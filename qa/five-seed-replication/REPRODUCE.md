# Verify the V5 results

## Verify the files in this results package

From the repository root, run:

```bash
(cd results/v5 && shasum -a 256 -c SHA256SUMS)
```

## Rescore the archived predictions

Obtain both verified recovery archives listed in the [artifact index](ARTIFACTS.md).
This check runs offline with Python 3.11 or later and its standard library.
It streams records directly from the archives.

```bash
python3 results/v5/verify_evaluations.py \
  /path/to/qa-v5-r5-evaluations.tar.gz \
  /path/to/qa-v53-mixture-evaluations.tar.gz
```

The verifier checks the archive hashes and frozen evaluation manifest, then matches each prediction to its evaluation ID, question, source, claim, and accepted answers.
It recomputes normalized exact match for the first nonempty line and whole response and compares the totals with [metrics.json](metrics.json).
Success covers 15 V5 core evaluations, 60 prompt-format evaluations, and three V5.3 mixture evaluations, for 875,004 prediction records.

The primary effect averages the five seed-paired QA-minus-prose accuracy differences.
The reported interval is a paired Student t interval with four degrees of freedom.
See the [results write-up](README.md) for the secondary Holm correction and the source-clustered sensitivity interval.

## Replaying training and inference

The archived runs record NVIDIA H100 GPUs, PyTorch 2.6.0 with CUDA 12.4, and Transformers 4.48.3.
The launcher pinned Tokenizers 0.21.4 and used the OLMo-Ladder 760M 0.5xC tokenizer at revision `c8f6875e640a985de0709e8be1f38eef0cb4bc48`.
The core runs used scratch GPT-2 initialization, sequence length 512, and disabled packing.
The trainer stopped on the first complete optimizer update that reached the shared 600M-token cap.

An exact training replay requires the frozen training streams and tokenization, seed and job manifests, original training and evaluation code, the pinned runtime, and compatible hardware.
Regenerating predictions also requires the matching trained checkpoints and evaluation settings.
The command above starts from saved predictions.
The exact training replay and blinded error review remain open.
