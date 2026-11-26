"""Retrain one arm of the QA-formatting experiment (OpenStax main study) from the released training documents.

Reimplements the original stage2_train_eval training loop, which was not released, from the settings logged in W&B (eduLLM/p1qa, groups
stage2-openstax-v4-llm-k4-nopack-300m-orcd-r1 and stage2-openstax-v4-final-q1q3-continue-200m-orcd-r1):
  model      GPT2LMHeadModel from scratch, the released checkpoints' config (12 layers, width 768, 12 heads,
             gelu_new, 512 positions, vocab 100,278, no dropout, tied embeddings): 162,462,720 parameters
  data       every document of one condition, tokenized with the released Dolma2 (OLMo-Ladder) tokenizer, plus
             <|endoftext|>; one document per sequence, no packing, right-padded with <|pad|>, pads carry no loss
             (this reproduces the logged one-pass token counts: 530,692 / 585,401 / 623,510)
  order      a fresh seeded permutation of the documents per pass; batches run on across pass boundaries
  optimizer  AdamW (betas 0.9/0.999, eps 1e-8), weight decay 0.1 on all weights except biases and LayerNorm,
             gradient clipping at norm 1.0, bf16 autocast (the original's optimizer class was not logged)
  schedule   linear warmup to the peak learning rate, then constant
  base       103,978 steps x 128 documents (565.3 passes), peak 1e-3, 2,000 warmup steps, seed 20260725
  continue   --init-from the base's final checkpoint, fresh optimizer, 60,000 steps (to 891.5 passes in all),
             peak 3e-4, 500 warmup steps, seed 20260726

Checkpoints (Hugging Face format, safetensors, with the tokenizer) go to OUT/ckpt-step<N> at every --save-every
steps and at the last step. A resumable state (model, optimizer, step, RNG) is written to OUT/state.pt every
--state-every steps and at exit, and a rerun with the same OUT resumes from it. Losses go to OUT/train_log.jsonl.

Token-matched checkpoints: --save-at-tokens T1,T2,... (or, when the flag is absent, a JSON list of integers in
OUT/../save_at_tokens.<OUT name>.json) also saves OUT/ckpt-step<N> at the first step whose cumulative token count
(this run only, non-pad tokens) reaches each T, and writes OUT/tokmatch-<T>.json with that step and count. The
QA arm uses it to save at the prose arm's token totals: QA renderings are 6.51% longer, so a pass-matched QA
checkpoint has seen more tokens than its prose counterpart.

usage: train_qa.py --docs training_documents.jsonl --condition q3_diverse_qa --tokenizer-dir DIR --out OUT
                   [--steps 103978] [--lr 1e-3] [--warmup 2000] [--seed 20260725] [--init-from CKPT_DIR]
                   [--save-every 10000] [--state-every 2000] [--batch 128] [--device cuda|cpu] [--threads N]
                   [--benchmark N] [--preflight]
  --benchmark N  time N steps from scratch at the real batch size, print seconds per step and the projected
                 run time, and write nothing
  --preflight    a 12-step run at batch 4 on CPU into OUT, then reload the saved checkpoint, check the parameter
                 count and config, compare logits with the in-memory model, and generate from a QA prompt
"""
import argparse
import json
import math
import os
import random
import shutil
import sys
import time
from pathlib import Path

import torch
from tokenizers import Tokenizer
from transformers import GPT2Config, GPT2LMHeadModel

EOS, PAD = 100257, 100277
CONFIG = dict(vocab_size=100278, n_positions=512, n_ctx=512, n_embd=768, n_layer=12, n_head=12, n_inner=None,
              activation_function="gelu_new", resid_pdrop=0.0, embd_pdrop=0.0, attn_pdrop=0.0,
              layer_norm_epsilon=1e-5, initializer_range=0.02, scale_attn_weights=True, use_cache=False,
              bos_token_id=EOS, eos_token_id=EOS, pad_token_id=PAD, tie_word_embeddings=True)
TOKENIZER_FILES = ["tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "vocab.json", "merges.txt"]


def load_docs(path, condition, tok):
    ids = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["condition"] == condition:
                ids.append(tok.encode(r["text"], add_special_tokens=False).ids[:511] + [EOS])
    assert ids, f"no documents for condition {condition}"
    return ids


class Batches:
    """Deterministic stream of document-index batches: pass p uses permutation Random(seed + p)."""

    def __init__(self, n_docs, batch, seed):
        self.n, self.b, self.seed = n_docs, batch, seed

    def at(self, step):
        start = step * self.b
        out = []
        while len(out) < self.b:
            p, off = divmod(start + len(out), self.n)
            perm = self._perm(p)
            take = min(self.b - len(out), self.n - off)
            out.extend(perm[off:off + take])
        return out

    def _perm(self, p):
        if getattr(self, "_cache_p", None) != p:
            perm = list(range(self.n))
            random.Random(self.seed + p).shuffle(perm)
            self._cache_p, self._cache = p, perm
        return self._cache


def collate(docs, idx, device):
    seqs = [docs[i] for i in idx]
    L = max(len(s) for s in seqs)
    inp = torch.full((len(seqs), L), PAD, dtype=torch.long)
    att = torch.zeros((len(seqs), L), dtype=torch.long)
    for j, s in enumerate(seqs):
        inp[j, :len(s)] = torch.tensor(s)
        att[j, :len(s)] = 1
    lab = inp.masked_fill(att == 0, -100)
    return inp.to(device), att.to(device), lab.to(device), int(att.sum())


def make_optimizer(model, lr, wd):
    decay, no_decay = [], []
    for n, p in model.named_parameters():
        (no_decay if n.endswith(".bias") or ".ln_" in n or n.startswith("transformer.ln_f") else decay).append(p)
    return torch.optim.AdamW([{"params": decay, "weight_decay": wd}, {"params": no_decay, "weight_decay": 0.0}],
                             lr=lr, betas=(0.9, 0.999), eps=1e-8)


def lr_at(step, peak, warmup):
    return peak * min(1.0, (step + 1) / warmup) if warmup else peak


def save_ckpt(model, tok_dir, out, step):
    d = out / f"ckpt-step{step}"
    tmp = out / f".tmp-ckpt-step{step}"
    shutil.rmtree(tmp, ignore_errors=True)
    model.save_pretrained(tmp, safe_serialization=True)
    for f in TOKENIZER_FILES:
        if (tok_dir / f).exists():
            shutil.copy2(tok_dir / f, tmp / f)
    shutil.rmtree(d, ignore_errors=True)
    tmp.rename(d)
    return d


def save_state(model, opt, step, tokens, out):
    tmp = out / "state.pt.tmp"
    torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "step": step, "tokens": tokens,
                "torch_rng": torch.get_rng_state(),
                "cuda_rng": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None}, tmp)
    os.replace(tmp, out / "state.pt")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--docs", required=True)
    ap.add_argument("--condition", required=True, choices=["q0_normal_fact", "q1_diverse_prose", "q3_diverse_qa"])
    ap.add_argument("--tokenizer-dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--steps", type=int, default=103978)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--warmup", type=int, default=2000)
    ap.add_argument("--wd", type=float, default=0.1)
    ap.add_argument("--clip", type=float, default=1.0)
    ap.add_argument("--batch", type=int, default=128)
    ap.add_argument("--seed", type=int, default=20260725)
    ap.add_argument("--init-from", type=Path, default=None)
    ap.add_argument("--save-every", type=int, default=10000)
    ap.add_argument("--state-every", type=int, default=2000)
    ap.add_argument("--log-every", type=int, default=500)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--no-bf16", action="store_true")
    ap.add_argument("--benchmark", type=int, default=0)
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--save-at-tokens", default=None, help="comma-separated cumulative token counts to save at")
    a = ap.parse_args()
    if a.preflight:
        a.steps, a.batch, a.device, a.warmup, a.save_every, a.state_every, a.log_every = 12, 4, "cpu", 4, 6, 5, 2
    if a.threads:
        torch.set_num_threads(a.threads)
    dev = torch.device(a.device)
    tok = Tokenizer.from_file(str(a.tokenizer_dir / "tokenizer.json"))
    assert tok.get_vocab_size() == CONFIG["vocab_size"], tok.get_vocab_size()
    t0 = time.time()
    docs = load_docs(a.docs, a.condition, tok)
    print(f"{len(docs)} documents, {sum(map(len, docs))} tokens per pass with EOS, max {max(map(len, docs))}; "
          f"{a.steps} steps x {a.batch} = {a.steps * a.batch / len(docs):.1f} passes ({time.time() - t0:.0f} s)",
          flush=True)
    torch.manual_seed(a.seed)
    if a.init_from:
        model = GPT2LMHeadModel.from_pretrained(a.init_from)
    else:
        model = GPT2LMHeadModel(GPT2Config(**CONFIG))
    n_params = sum(p.numel() for p in model.parameters())
    assert n_params == 162462720, n_params
    model.to(dev).train()
    opt = make_optimizer(model, a.lr, a.wd)
    batches = Batches(len(docs), a.batch, a.seed)
    bf16 = not a.no_bf16
    step, tokens = 0, 0
    if not a.benchmark:
        a.out.mkdir(parents=True, exist_ok=True)
        if (a.out / "state.pt").exists():
            st = torch.load(a.out / "state.pt", map_location="cpu", weights_only=False)
            model.load_state_dict(st["model"])
            opt.load_state_dict(st["opt"])
            step, tokens = st["step"], st["tokens"]
            torch.set_rng_state(st["torch_rng"])
            if st.get("cuda_rng") and torch.cuda.is_available():
                torch.cuda.set_rng_state_all(st["cuda_rng"])
            print(f"resumed at step {step}", flush=True)
        else:
            (a.out / "run_config.json").write_text(json.dumps({**{k: str(v) for k, v in vars(a).items()},
                                                               "n_params": n_params, "model_config": CONFIG},
                                                              indent=1) + "\n")
    save_at = []
    if not a.benchmark:
        if a.save_at_tokens:
            save_at = [int(x) for x in a.save_at_tokens.split(",") if x.strip()]
        else:
            f = a.out.parent / f"save_at_tokens.{a.out.name}.json"
            if f.exists():
                save_at = [int(x) for x in json.loads(f.read_text(encoding="utf-8"))]
        save_at = sorted(t for t in save_at if t > tokens)
        if save_at:
            print(f"token-matched saves at {save_at} (now {tokens} tokens)", flush=True)
    log = None if a.benchmark else open(a.out / "train_log.jsonl", "a", encoding="utf-8")
    end = a.benchmark if a.benchmark else a.steps
    t_start, tok_win, t_win, loss_win = time.time(), 0, time.time(), []
    while step < end:
        for g in opt.param_groups:
            g["lr"] = lr_at(step, a.lr, a.warmup)
        inp, att, lab, ntok = collate(docs, batches.at(step), dev)
        with torch.autocast(device_type=dev.type, dtype=torch.bfloat16, enabled=bf16):
            loss = model(input_ids=inp, attention_mask=att, labels=lab).loss
        opt.zero_grad(set_to_none=True)
        loss.backward()
        gn = float(torch.nn.utils.clip_grad_norm_(model.parameters(), a.clip))
        opt.step()
        step += 1
        tokens += ntok
        tok_win += ntok
        loss_win.append(float(loss))
        if a.benchmark:
            if step in (1, 2, 3) or step % 5 == 0 or step == end:
                el = time.time() - t_start
                print(f"step {step}: loss {float(loss):.3f}, {el / step:.2f} s/step so far", flush=True)
            continue
        if step % a.log_every == 0 or step == a.steps:
            dt = time.time() - t_win
            rec = {"step": step, "loss": sum(loss_win) / len(loss_win), "lr": opt.param_groups[0]["lr"],
                   "grad_norm": gn, "tokens": tokens, "passes": step * a.batch / len(docs),
                   "tokens_per_s": tok_win / max(dt, 1e-9), "elapsed_s": time.time() - t_start}
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(json.dumps(rec), flush=True)
            tok_win, t_win, loss_win = 0, time.time(), []
        hit = False
        while save_at and tokens >= save_at[0]:
            t_target = save_at.pop(0)
            (a.out / f"tokmatch-{t_target}.json").write_text(json.dumps(
                {"target_tokens": t_target, "step": step, "tokens": tokens,
                 "passes": step * a.batch / len(docs)}) + "\n")
            print(f"token-matched save: target {t_target}, step {step}, tokens {tokens}", flush=True)
            hit = True
        if hit or step % a.save_every == 0 or step == a.steps:
            save_ckpt(model, a.tokenizer_dir, a.out, step)
        if step % a.state_every == 0 or step == a.steps:
            save_state(model, opt, step, tokens, a.out)
        if not math.isfinite(float(loss)):
            sys.exit(f"non-finite loss at step {step}")
    if a.benchmark:
        warm = (time.time() - t_start) / end
        print(f"BENCHMARK {a.condition} batch {a.batch} device {a.device} bf16 {bf16}: {warm:.2f} s/step; "
              f"103,978 base steps ~ {warm * 103978 / 3600:.1f} h, 60,000 continuation steps ~ "
              f"{warm * 60000 / 3600:.1f} h", flush=True)
        return
    (a.out / "DONE").write_text(json.dumps({"step": step, "tokens": tokens}) + "\n")
    print(f"done: {step} steps, {tokens} tokens", flush=True)
    if a.preflight:
        ck = a.out / f"ckpt-step{a.steps}"
        m2 = GPT2LMHeadModel.from_pretrained(ck).eval()
        model.eval().float()
        x = torch.tensor([tok.encode("Question: What is a logarithm?\nAnswer:").ids])
        with torch.no_grad():
            d = (m2(x).logits - model.cpu()(x).logits).abs().max().item()
            gen = m2.generate(x, max_new_tokens=8, do_sample=False, pad_token_id=PAD)
        assert d < 1e-4, d
        assert sum(p.numel() for p in m2.parameters()) == 162462720
        print(f"PREFLIGHT OK: reload max |dlogit| {d:.2e}, greedy continuation {tok.decode(gen[0, x.shape[1]:].tolist())!r}",
              flush=True)


if __name__ == "__main__":
    main()
