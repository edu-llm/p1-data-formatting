#!/usr/bin/env python3
"""OLMo-core checkpoint -> Hugging Face Llama directory, for the DataDecide-300M architecture.

OLMo-core's own convert_checkpoint_to_hf.py can write a Hugging Face config only for reordered-norm (OLMo 2 style)
blocks and stops with "Block is not a ReorderedNormTransformerBlock" on this model (pre-norm, no QK-norm). Its state
mapping does know Llama, so this script uses the same checkpoint loading and `convert_state_to_hf`, takes the config
and tokenizer files from the Llama directory the base was converted to (the architecture is identical), and writes
model.safetensors. A trained arm's checkpoint (<save_folder>/stepN, which holds model_and_optim/) goes through the
same route before gen/sample_eval.py samples from it.

usage: olmo_core_to_llama.py CHECKPOINT_DIR LLAMA_TEMPLATE_DIR OUT_DIR EXPERIMENT_CONFIG_JSON [--dtype float32]
"""
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import torch
import torch.distributed.checkpoint.state_dict as dist_cp_sd
from safetensors.torch import save_file
from transformers import AutoConfig

from olmo_core.distributed.checkpoint import load_model_and_optim_state
from olmo_core.nn.hf.convert import convert_state_to_hf
from olmo_core.nn.transformer.config import TransformerConfig

ckpt, template, out, exp = (Path(p) for p in sys.argv[1:5])
dtype = getattr(torch, sys.argv[sys.argv.index("--dtype") + 1]) if "--dtype" in sys.argv else torch.float32
model_config = TransformerConfig.from_dict(json.loads(exp.read_text())["model"])
model = model_config.build(init_device="cpu")  # real tensors: the loader fills them in place, a meta model stays empty
with TemporaryDirectory() as work_dir:
    load_model_and_optim_state(str(ckpt / "model_and_optim"), model, work_dir=work_dir)
    state = dist_cp_sd.get_model_state_dict(
        model, options=dist_cp_sd.StateDictOptions(flatten_optimizer_state_dict=True, cpu_offload=True))
hf_config = AutoConfig.from_pretrained(template)
assert hf_config.model_type == "llama", hf_config.model_type
hf_state = convert_state_to_hf(hf_config, state)
out.mkdir(parents=True, exist_ok=True)
tensors = {k: v.detach().to(dtype).contiguous() for k, v in hf_state.items()}
tensors.pop("lm_head.weight", None) if getattr(hf_config, "tie_word_embeddings", False) else None
save_file(tensors, str(out / "model.safetensors"), metadata={"format": "pt"})
for f in ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json"):
    shutil.copy(template / f, out / f)
print(f"wrote {len(tensors)} tensors ({sum(t.numel() for t in tensors.values()):,} parameters) as {dtype} to {out}")
