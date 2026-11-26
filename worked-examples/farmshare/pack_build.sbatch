#!/usr/bin/env bash
#SBATCH --job-name=packbuil
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=12G
#SBATCH --time=01:30:00
# Build the six training streams on the cluster from the 4 MB of training rows (pack_arms.py is seeded, so the
# result is byte-identical to the local build; compare the sha256 lines with the local files), then check them.
set -Eeuo pipefail
RUN=${RUN:-/scratch/users/$USER/agent-runs/we-redo}
WE=$RUN/we2
TOK=$RUN/base/gpt-neox-olmo-dolma-v1_5/tokenizer.json
echo "host=$(hostname) job=${SLURM_JOB_ID:-none} start=$(date -Is)"
mkdir -p "$WE/pack_v2"
"$RUN/venv/bin/python" "$WE/scripts/pack_arms.py" "$TOK" "$WE/train_rows.jsonl" "$WE/pack_v2/tokenized"
"$RUN/venv/bin/python" "$WE/scripts/check_pack.py" "$TOK" "$WE/train_rows.jsonl" "$WE/pack_v2/tokenized"
mkdir -p "$WE/pack_v2/eval" && cp "$WE/pack/eval/holdout_bare.jsonl" "$WE/pack_v2/eval/"
( cd "$WE/pack_v2" && sha256sum tokenized/*/shard-00000.npy tokenized/*/label_mask-00000.npy > SHA256SUMS-built.txt && cat SHA256SUMS-built.txt )
echo "end=$(date -Is)"
