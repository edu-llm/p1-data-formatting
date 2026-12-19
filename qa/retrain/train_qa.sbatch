#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=13G
#SBATCH --output=logs/%x-%j.out
# One phase of one QA arm. COND = q0_normal_fact | q1_diverse_prose | q3_diverse_qa; PHASE = base | continue.
# PREFLIGHT=1 runs train_qa.py --preflight (12 steps at batch 4, CPU) into preflight/ instead of the real run.
# A rerun with the same COND and PHASE resumes from runs/<COND>/<PHASE>/state.pt.
# RUN (default: the submit directory) holds scripts/train_qa.py, data/training_documents.jsonl and tokenizer/;
# PY is the Python with torch, transformers and tokenizers. Submit from RUN, with logs/ created there.
set -euo pipefail
R=${RUN:-$PWD}
PY=${PY:-python}
: "${COND:?}" "${PHASE:?}"
if [ "${PREFLIGHT:-0}" = 1 ]; then BASEOUT=$R/preflight/$COND-base; BASECK=$BASEOUT/ckpt-step12; else BASEOUT=$R/runs/$COND/base; BASECK=$BASEOUT/ckpt-step93220; fi
if [ "$PHASE" = base ]; then
  OUT=$BASEOUT; ARGS=(--steps 93220 --lr 1e-3 --warmup 2000 --seed 20260725)
else
  OUT=${BASEOUT%/base}/continue; [ "${PREFLIGHT:-0}" = 1 ] && OUT=$R/preflight/$COND-continue
  [ -f "$BASECK/model.safetensors" ] || { echo "missing base checkpoint $BASECK"; exit 3; }
  ARGS=(--steps 53792 --lr 3e-4 --warmup 500 --seed 20260726 --init-from "$BASECK")
fi
if [ "${PREFLIGHT:-0}" = 1 ]; then rm -rf "$OUT" 2>/dev/null || true; ARGS+=(--preflight); fi
echo "host $(hostname) job ${SLURM_JOB_ID:-none} cond $COND phase $PHASE out $OUT"
nvidia-smi --query-gpu=name,memory.total --format=csv 2>/dev/null || true
"$PY" -X utf8 "$R/scripts/train_qa.py" --docs "$R/data/training_documents.jsonl" --condition "$COND" \
  --tokenizer-dir "$R/tokenizer" --out "$OUT" "${ARGS[@]}"
