#!/usr/bin/env bash
#SBATCH --job-name=scorearm
#SBATCH --nodes=1
#SBATCH --ntasks=1
# Score the samples eval_arm.sbatch wrote for NAME with the first-answer grader (gen/score_parallel.py, math-verify with a
# 20 s kill per answer) and write $WE/evals/$NAME/per_<set>.jsonl (one row per prompt) and score_<set>.txt.
#   sbatch --partition=normal --cpus-per-task=8 --mem=16G --time=02:00:00 --exclude=barley-[01-04] \
#     --export=ALL,NAME=bare farmshare/score_arm.sbatch
set -Eeuo pipefail
RUN=${RUN:-/scratch/users/$USER/agent-runs/we-redo}
WE=$RUN/we2
NAME=${NAME:?set NAME}
VG=$RUN/venv-grade
echo "host=$(hostname) job=${SLURM_JOB_ID:-none} name=$NAME start=$(date -Is)"
if [ ! -x "$VG/bin/python" ]; then
  python3.12 -m venv "$VG" && "$VG/bin/pip" install -q math-verify
fi
"$VG/bin/python" -c "import math_verify; print('math-verify ok')"
OUT=$WE/evals/$NAME
score() { # set gold mode
  [ -f "$OUT/$1.jsonl" ] || { echo "no samples for $1"; return 0; }
  echo "== $1 ($3) $(date -Is)"
  "$VG/bin/python" -X utf8 "$WE/scripts/score_parallel.py" "$OUT/$1.jsonl" "$2" --out "$OUT/per_$1.jsonl" --mode "$3" --workers 7 \
    2>&1 | grep -v '^Timeout' | tee "$OUT/score_$1.txt" | tail -n 14
}
score dev "$WE/evalsets/dev_buffer.jsonl" open
score holdout_open "$WE/pack_v2/eval/holdout_bare.jsonl" open
score holdout_direct "$WE/pack_v2/eval/holdout_bare.jsonl" direct
score near_open "$WE/evalsets/near_transfer.jsonl" open
score gsm8k_open "$WE/evalsets/gsm8k_test.jsonl" open
echo "end=$(date -Is)"
