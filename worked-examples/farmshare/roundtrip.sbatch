#!/usr/bin/env bash
#SBATCH --job-name=roundtrp
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:40:00
# Converter round-trip: the base's OLMo-core checkpoint (made from the HF Llama copy with convert_checkpoint_from_hf.py)
# goes back to Hugging Face with olmo_core_to_llama.py (OLMo-core's own convert_checkpoint_to_hf.py rejects this
# pre-norm architecture: "Block is not a ReorderedNormTransformerBlock"), then the result is compared with the OLMo 1 reference logits and greedy continuations that already validated
# the Llama copy (scripts/ddconv/check_llama.py). A trained arm's checkpoint takes the same route before sampling.
set -Eeuo pipefail
RUN=${RUN:-/scratch/users/$USER/agent-runs/we-redo}
export HF_HOME="$RUN/hf-cache" HF_HUB_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
OUT=$RUN/we2/roundtrip/hf
echo "host=$(hostname) job=${SLURM_JOB_ID:-none} start=$(date -Is)"
rm -rf "$RUN/we2/roundtrip"; mkdir -p "$RUN/we2/roundtrip"
cd "$RUN/OLMo-core"
"$RUN/venv/bin/python" "$RUN/we2/scripts/olmo_core_to_llama.py" "$RUN/base/datadecide-no-flan-300M-olmo-core"   "$RUN/base/datadecide-no-flan-300M-llama" "$OUT" "$RUN/base/olmo-core-experiment-config.json" --dtype float32
ls -la "$OUT"
[ -f "$OUT/tokenizer.json" ] || cp "$RUN/base/gpt-neox-olmo-dolma-v1_5/tokenizer.json" "$OUT/tokenizer.json"
"$RUN/venv/bin/python" "$RUN/scripts/ddconv/check_llama.py" "$OUT" "$RUN/base/ref_olmo1.pt" \
  "$RUN/base/gpt-neox-olmo-dolma-v1_5/tokenizer.json" "$RUN/base/datadecide-no-flan-300M-hf_olmo/README.md"
echo "end=$(date -Is)"
