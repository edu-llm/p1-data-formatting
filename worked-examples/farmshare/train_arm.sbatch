#!/usr/bin/env bash
#SBATCH --job-name=weolmo1
#SBATCH --nodes=1
#SBATCH --ntasks=1
# Training run for one arm of the worked-example experiment on the DataDecide no-FLAN 300M base.
# The submit command sets partition, GPU, cpus, memory and time:
#   sbatch --partition=normal --cpus-per-task=4 --mem=16G --time=00:20:00 \
#     --export=ALL,PREFLIGHT=1,ARM=fade_ordered farmshare/train_arm.sbatch   (CPU: config and data checks)
#   sbatch --partition=gpu --gres=gpu:1 --cpus-per-task=8 --mem=24G --time=HH:MM:SS \
#     --export=ALL,ARM=bare farmshare/train_arm.sbatch                      (training, one GPU)
# ARM is one of bare, complete, fade_ordered, fade_shuffled, bare_pm, complete_pm. The token budget is the shard's
# length (pack_arms.py wrote the whole run's stream), so there is no BUDGET to set. Optional environment:
#   MICROBATCH  tokens per GPU step (default 16384; the update is always 131,072 tokens, so this changes speed only)
#   TOKEN_LIMIT stop early after this many tokens (pilot run); SAVE_TAG names the save folder (default seed0)
#   RESUME=1    continue from the checkpoints already in the save folder (otherwise an existing folder is refused,
#               because train_cpt_arm.py would resume from it silently)
#   COMPILE=1   torch.compile the model (off by default: not yet tried on this stack)
set -Eeuo pipefail
RUN=${RUN:-/scratch/users/$USER/agent-runs/we-redo}
WE=$RUN/we2
ARM=${ARM:?set ARM to bare, complete, fade_ordered, fade_shuffled, bare_pm or complete_pm}
PACK=$WE/pack_v2
export HF_HOME="$RUN/hf-cache" HF_HUB_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
echo "host=$(hostname) job=${SLURM_JOB_ID:-none} arm=$ARM start=$(date -Is)"
echo "== driver"; cat /proc/driver/nvidia/version 2>&1 | head -2 || true
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>&1 | head -2 || true
"$RUN/venv/bin/python" -c "import torch; print('torch', torch.__version__, 'cuda build', torch.version.cuda, 'cuda available', torch.cuda.is_available())"
# run length from the pack's manifest: whole batches of 64 windows x 2,048 tokens
read TOKENS STEPS < <("$RUN/venv/bin/python" -c "import json; m=json.load(open('$PACK/tokenized/$ARM/manifest.json')); print(m['tokens'], m['steps'])")
BUDGET=${TOKEN_LIMIT:-$TOKENS}
BUDGET_STEPS=$(( BUDGET / 131072 ))
WARMUP=$(( (BUDGET_STEPS * 5 + 99) / 100 ))
SAVE_EVERY=$(( BUDGET_STEPS / 2 > 0 ? BUDGET_STEPS / 2 : 1 ))
SAVE="$WE/runs/$ARM-${SAVE_TAG:-seed0}"
echo "tokens=$TOKENS steps=$STEPS budget=$BUDGET ($BUDGET_STEPS steps) warmup=$WARMUP save_every=$SAVE_EVERY save_folder=$SAVE"
COMPILE_FLAG=--no-compile-model; [ "${COMPILE:-0}" = 1 ] && COMPILE_FLAG=--compile-model
COMMON=(--experiment-config "$RUN/base/olmo-core-experiment-config.json" "we-olmo1-$ARM" --arm "$ARM" --pack-dir "$PACK"
        --load-path "$RUN/base/datadecide-no-flan-300M-olmo-core" --save-folder "$SAVE" --no-wandb "$COMPILE_FLAG"
        --global-batch-size 131072 --rank-microbatch-size "${MICROBATCH:-16384}" --warmup-steps "$WARMUP"
        --save-interval "$SAVE_EVERY" --token-budget "$BUDGET" --model-factory olmo2_370M --run-tag farmshare)
cd "$RUN/OLMo-core"
if [ "${PREFLIGHT:-0}" = 1 ]; then
  echo "== config (dry run)"
  "$RUN/venv/bin/python" "$WE/scripts/train_olmo1_arm.py" "${COMMON[@]}" --dry-run
  echo "== pack and data path"
  "$RUN/venv/bin/python" "$WE/scripts/check_pack.py" "$RUN/base/gpt-neox-olmo-dolma-v1_5/tokenizer.json" \
    "$WE/train_rows.jsonl" "$PACK/tokenized" --arms "$ARM"
  "$RUN/venv/bin/python" "$WE/scripts/preflight_data.py" "$PACK" "$RUN/base/gpt-neox-olmo-dolma-v1_5/tokenizer.json" "$ARM"
  echo "PREFLIGHT DONE end=$(date -Is)"; exit 0
fi
if [ -e "$SAVE" ] && [ "${RESUME:-0}" != 1 ]; then echo "refusing to start: $SAVE already exists (RESUME=1 continues it)"; exit 2; fi
"$RUN/venv/bin/torchrun" --standalone --nproc-per-node=1 "$WE/scripts/train_olmo1_arm.py" "${COMMON[@]}"
echo "== checkpoints"; ls -d "$SAVE"/step* 2>&1
echo "end=$(date -Is)"
