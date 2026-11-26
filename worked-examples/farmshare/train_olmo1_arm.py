#!/usr/bin/env python3
"""Run OLMo-core's train_cpt_arm.py for the DataDecide no-FLAN 300M base (OLMo 1 architecture, GPT-NeoX tokenizer).

train_cpt_arm.py hard-codes the dolma2 tokenizer and a model factory; this wrapper leaves the OLMo-core tree
untouched and changes these things before it builds the config:
  - the tokenizer is TokenizerConfig.gpt_neox_olmo_dolma_v1_5() (vocab 50,280, eos 50,279, pad 1)
  - the model is the one in the converted checkpoint's experiment config (base/olmo-core-experiment-config.json)
  - the dataset dtype is uint32, because pack_arms.py writes uint32 and OLMo-core would otherwise assume
    uint16 from the 50,280 vocabulary and misread every shard
  - data-loader shuffling is off (apply_loader_patch) and the run reads the shard once: pack_arms.py already wrote the
    whole run's stream in training order, so the window order is the order trained
  - the two pass-matched arms (bare_pm, complete_pm) are accepted as --arm values

usage: train_olmo1_arm.py --experiment-config JSON [train_cpt_arm.py arguments]   (--dry-run prints the config)
"""
import json
import sys
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = Path(os.environ.get("WE_CORE", "OLMo-core/src/scripts/hypothesis/worked_examples"))
sys.path.insert(0, str(CORE))

import rich  # noqa: E402
import train_cpt_arm as t  # noqa: E402
from olmo_core.data import TokenizerConfig  # noqa: E402
from olmo_core.distributed.utils import get_rank  # noqa: E402
from olmo_core.nn.transformer import TransformerConfig  # noqa: E402
from olmo_core.train import prepare_training_environment, teardown_training_environment  # noqa: E402


def apply_loader_patch():
    """NumpyDataLoaderConfig (0f479cf0) has no `shuffle` field and its build() leaves wrap_numpy_dataset's default
    shuffle=True, so the loader would permute the windows every epoch. Pass shuffle=False instead."""
    import olmo_core.data.data_loader as dl
    original = dl.NumpyDataLoaderBase.wrap_numpy_dataset.__func__

    def wrap(cls, dataset, **kwargs):
        kwargs["shuffle"] = False
        return original(cls, dataset, **kwargs)

    dl.NumpyDataLoaderBase.wrap_numpy_dataset = classmethod(wrap)


def main():
    i = sys.argv.index("--experiment-config")
    exp = json.loads(Path(sys.argv[i + 1]).read_text())
    del sys.argv[i:i + 2]
    t.TokenizerConfig.dolma2 = classmethod(lambda cls: TokenizerConfig.gpt_neox_olmo_dolma_v1_5())
    t.ARMS = t.ARMS + ("bare_pm", "complete_pm")
    apply_loader_patch()
    opts, overrides = t.parser_args()
    config = t.build_config(opts, overrides + ["dataset.dtype=uint32"])
    config.model = TransformerConfig.from_dict(exp["model"])
    # The converted base is a model-only checkpoint (config.json and model_and_optim/ without trainer state). OLMo-core's
    # trainer accepts a model-only checkpoint when `.metadata` sits at the top of the folder it is given, so point it at
    # model_and_optim/ (a missing optimizer state is then skipped with a warning).
    lp = Path(config.load_path)
    if not (lp / ".metadata").exists() and (lp / "model_and_optim" / ".metadata").exists():
        config.load_path = str(lp / "model_and_optim")
    if opts.dry_run:
        if get_rank() == 0:
            rich.print(config)
        return config
    t.train(config)


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    try:
        if not dry:
            prepare_training_environment()
        main()
    finally:
        if not dry:
            teardown_training_environment()
