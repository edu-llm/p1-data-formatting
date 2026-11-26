#!/usr/bin/env bash
#SBATCH --job-name=evalarm
#SBATCH --nodes=1
#SBATCH --ntasks=1
# Sample from a trained arm (or the base) in the Open and Direct conditions on one GPU. The submit command sets
# partition, GPU, cpus, memory and time:
#   sbatch --partition=gpu --gres=gpu:1 --cpus-per-task=4 --mem=24G --time=05:00:00 \
#     --export=ALL,NAME=bare farmshare/eval_arm.sbatch          (arm: converts <runs>/<NAME>-seed0's last checkpoint)
#   sbatch ... --export=ALL,NAME=base,KIND=base farmshare/eval_arm.sbatch   (the base model, no conversion)
# Optional environment: RUNDIR (checkpoint folder, default $WE/runs/$NAME-seed0), SETS (space-separated subset of
# "dev holdout_open holdout_direct near_open gsm8k_open", default all but dev). Sampling resumes where it
# stopped if the job is resubmitted. Samples are written to $WE/evals/$NAME/<set>.jsonl for score_arm.sbatch.
set -Eeuo pipefail
RUN=${RUN:-/scratch/users/$USER/agent-runs/we-redo}
WE=$RUN/we2
NAME=${NAME:?set NAME}
EXP=$RUN/base/olmo-core-experiment-config.json
export HF_HOME="$RUN/hf-cache" HF_HUB_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
echo "host=$(hostname) job=${SLURM_JOB_ID:-none} name=$NAME start=$(date -Is)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>&1 | head -1 || true
if [ "${KIND:-arm}" = base ]; then
  HF=$RUN/base/datadecide-no-flan-300M-llama
else
  RUNDIR=${RUNDIR:-$WE/runs/$NAME-seed0}
  CKPT=$(ls -d "$RUNDIR"/step* | sort -V | tail -1)
  echo "checkpoint $CKPT"
  HF=$WE/hf/$NAME
  if [ ! -f "$HF/model.safetensors" ]; then
    (cd "$RUN/OLMo-core" && "$RUN/venv/bin/python" "$WE/scripts/olmo_core_to_llama.py" "$CKPT" \
      "$RUN/base/datadecide-no-flan-300M-llama" "$HF" "$EXP" --dtype float32)
  fi
fi
OUT=$WE/evals/$NAME; mkdir -p "$OUT"
run() { # set prompts mode
  local set=$1 prompts=$2 mode=$3
  [[ " ${SETS:-holdout_open holdout_direct near_open gsm8k_open} " == *" $set "* ]] || return 0
  local extra=(--prompt-mode direct --stop newline --cap 128)
  [ "$mode" = open ] && extra=(--prompt-mode open --stop rules --cap 512)
  echo "== $set ($mode) $(date -Is)"
  "$RUN/venv/bin/python" "$WE/scripts/sample_eval.py" "$HF" "$prompts" "$OUT/$set.jsonl" "${extra[@]}" \
    --device cuda --dtype float32 --max-prompts 32 --threads 4 --seed 0
}
run dev "$WE/evalsets/dev_buffer.jsonl" open
run holdout_open "$WE/pack_v2/eval/holdout_bare.jsonl" open
run holdout_direct "$WE/pack_v2/eval/holdout_bare.jsonl" direct
run near_open "$WE/evalsets/near_transfer.jsonl" open
run gsm8k_open "$WE/evalsets/gsm8k_test.jsonl" open
echo "end=$(date -Is)"
