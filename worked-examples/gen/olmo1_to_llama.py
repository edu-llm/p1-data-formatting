#!/usr/bin/env python3
"""Rewrite an OLMo 1 (hf_olmo) checkpoint, such as DataDecide's, as a Hugging Face Llama checkpoint.

OLMo 1 fuses q, k and v into ``att_proj`` and the SwiGLU value and gate projections into
``ff_proj`` (first half value, second half gate: ``x, gate = x.chunk(2)`` in olmo/model.py).
Its RoPE rotates the two halves of each head like HF Llama, so q and k need no permutation.
Only the pre-norm, RMSNorm, bias-free, untied, full multi-head layout is supported.

usage: olmo1_to_llama.py SRC_DIR OUT_DIR
"""
import json
import shutil
import sys
from pathlib import Path

from safetensors.torch import load_file, save_file

src, out = map(Path, sys.argv[1:3])
cfg = json.loads((src / "config.json").read_text())
assert cfg["block_type"] == "sequential" and not cfg["norm_after"]
assert not cfg["attention_layer_norm"] and cfg["clip_qkv"] is None
assert cfg["layer_norm_type"] == "rms" and cfg["layer_norm_with_affine"]
assert not cfg["bias_for_layer_norm"] and not cfg["include_bias"]
assert cfg["activation_type"] == "swiglu" and cfg["rope"] and not cfg["alibi"]
assert not cfg["weight_tying"] and not cfg["scale_logits"]
assert cfg["n_kv_heads"] in (None, cfg["n_heads"]) and not cfg["multi_query_attention"]
d, n_layers = cfg["d_model"], cfg["n_layers"]

sd = load_file(src / "model.safetensors")
p = "model.transformer."
new = {
    "model.embed_tokens.weight": sd.pop(p + "wte.weight"),
    "model.norm.weight": sd.pop(p + "ln_f.weight"),
    "lm_head.weight": sd.pop(p + "ff_out.weight"),
}
for i in range(n_layers):
    b, o = f"{p}blocks.{i}.", f"model.layers.{i}."
    q, k, v = sd.pop(b + "att_proj.weight").split(d, dim=0)
    up, gate = sd.pop(b + "ff_proj.weight").chunk(2, dim=0)
    new.update(
        {
            o + "self_attn.q_proj.weight": q,
            o + "self_attn.k_proj.weight": k,
            o + "self_attn.v_proj.weight": v,
            o + "self_attn.o_proj.weight": sd.pop(b + "attn_out.weight"),
            o + "mlp.up_proj.weight": up,
            o + "mlp.gate_proj.weight": gate,
            o + "mlp.down_proj.weight": sd.pop(b + "ff_out.weight"),
            o + "input_layernorm.weight": sd.pop(b + "attn_norm.weight"),
            o + "post_attention_layernorm.weight": sd.pop(b + "ff_norm.weight"),
        }
    )
assert not sd, sorted(sd)
new = {k: t.contiguous() for k, t in new.items()}

out.mkdir(parents=True, exist_ok=True)
save_file(new, out / "model.safetensors", metadata={"format": "pt"})
theta = float(cfg["rope_theta"])
llama = {
    "architectures": ["LlamaForCausalLM"],
    "model_type": "llama",
    "hidden_size": d,
    "intermediate_size": new["model.layers.0.mlp.up_proj.weight"].shape[0],
    "num_hidden_layers": n_layers,
    "num_attention_heads": cfg["n_heads"],
    "num_key_value_heads": cfg["n_heads"],
    "head_dim": d // cfg["n_heads"],
    "hidden_act": "silu",
    "max_position_embeddings": cfg["max_sequence_length"],
    "rms_norm_eps": cfg["layer_norm_eps"],
    "rope_theta": theta,
    "rope_scaling": None,
    "rope_parameters": {"rope_type": "default", "rope_theta": theta},
    "vocab_size": cfg["embedding_size"],
    "tie_word_embeddings": False,
    "attention_bias": False,
    "attention_dropout": 0.0,
    "mlp_bias": False,
    "initializer_range": cfg["init_std"],
    "bos_token_id": None,
    "eos_token_id": cfg["eos_token_id"],
    "pad_token_id": cfg["pad_token_id"],
    "torch_dtype": "float32",
}
(out / "config.json").write_text(json.dumps(llama, indent=2) + "\n")
for f in ("tokenizer.json", "special_tokens_map.json", "generation_config.json"):
    shutil.copy2(src / f, out / f)
# tokenizer_config.json names hf_olmo's OLMoTokenizer; point it at the generic fast class.
tc = json.loads((src / "tokenizer_config.json").read_text())
tc["tokenizer_class"] = "PreTrainedTokenizerFast"
(out / "tokenizer_config.json").write_text(json.dumps(tc, indent=2) + "\n")
print(f"wrote {len(new)} tensors, {sum(t.numel() for t in new.values()):,} parameters to {out}")
