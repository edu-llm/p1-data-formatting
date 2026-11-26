#!/usr/bin/env python3
"""CPU checks of the pack through OLMo-core's own dataset class (no GPU needed).

usage: preflight_data.py PACK_DIR TOKENIZER_JSON [ARM ...]
For each arm (default: all six): shard and label mask lengths agree and are whole batches of 64 windows, the token
ids stay below 50,304, and NumpyFSLDatasetConfig, the dataset train_cpt_arm.py builds (dtype uint32, 2,048-token
sequences), has one sequence per window and returns the same input ids and label mask as the file for 25 random windows
plus the first and last. Together with check_pack.py (document and family structure) this is the CPU preflight.
"""
import random
import sys
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer

from olmo_core.data import NumpyDataLoaderConfig, NumpyFSLDatasetConfig, TokenizerConfig

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train_olmo1_arm  # noqa: E402  (the trainer wrapper; importing it does not start anything)

train_olmo1_arm.apply_loader_patch()
pack, tokjson = Path(sys.argv[1]), sys.argv[2]
arms = sys.argv[3:] or ["bare", "complete", "fade_ordered", "fade_shuffled", "bare_pm", "complete_pm"]
tok = Tokenizer.from_file(tokjson)
cfg_tok = TokenizerConfig.gpt_neox_olmo_dolma_v1_5()
W = 2048
for arm in arms:
    d = pack / "tokenized" / arm
    ids = np.memmap(d / "shard-00000.npy", dtype=np.uint32, mode="r")
    mask = np.memmap(d / "label_mask-00000.npy", dtype=np.bool_, mode="r")
    assert len(ids) == len(mask), (arm, len(ids), len(mask))
    assert len(ids) % (W * 64) == 0, (arm, len(ids))
    assert int(ids.max()) < cfg_tok.padded_vocab_size(), (arm, int(ids.max()))
    ds = NumpyFSLDatasetConfig(paths=[str(d / "shard-00000.npy")], label_mask_paths=[str(d / "label_mask-00000.npy")],
                               sequence_length=W, tokenizer=cfg_tok, dtype="uint32",
                               work_dir=f"/tmp/preflight-{arm}").build()
    ds.prepare()
    n = len(ids) // W
    assert len(ds) == n, (arm, len(ds), n)
    for w in [0, n - 1] + random.Random(0).sample(range(n), 25):
        item = ds[w]
        assert np.array_equal(np.asarray(item["input_ids"]), ids[w * W:(w + 1) * W]), (arm, w, "input ids differ")
        assert np.array_equal(np.asarray(item["label_mask"]).astype(bool), mask[w * W:(w + 1) * W]), (arm, w, "mask differs")
    # the data loader the trainer builds (shuffle off): the first batches are the first windows of the file, in order
    loader = NumpyDataLoaderConfig(global_batch_size=W * 64, seed=0, work_dir=f"/tmp/preflight-{arm}-loader",
                                   num_workers=0).build(ds)
    assert loader.shuffle is False, (arm, "the loader still shuffles")
    loader.reshuffle(epoch=1)  # the trainer calls this before every epoch
    batches = iter(loader)
    for b in range(2):
        got = np.asarray(next(batches)["input_ids"])
        assert np.array_equal(got, ids[b * 64 * W:(b + 1) * 64 * W].reshape(64, W)), (arm, b, "loader order differs")
    first = tok.decode([int(x) for x in ds[0]["input_ids"][:60]])
    assert first.startswith("Problem:"), (arm, first[:60])
    print(f"{arm}: {len(ids)} tokens in {n} windows ({n // 64} steps), max id {int(ids.max())}, mask true "
          f"{float(mask.mean()):.4f}; dataset matches the file on 27 windows, loader serves the first 2 batches in "
          f"file order; starts {first[:70]!r}")
print("PREFLIGHT DATA OK")
