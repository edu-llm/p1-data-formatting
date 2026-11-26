"""Check a pack built by pack_arms.py against the properties the plan requires.

usage: check_pack.py TOKENIZER_JSON TRAIN_ROWS_JSONL PACK_DIR [--arms a,b,...]
For each arm: shard and label mask have equal length, a whole number of 64-window batches, every window starts at a
document start, ends its documents with a trained EOS, pads with masked EOS only, holds at most one document per
family, and a fade arm's loss fraction per fifth of the run is printed (rising for fade_ordered, flat for
fade_shuffled). Exits non-zero on any violation.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer

EOS, WINDOW, BATCH = 50279, 2048, 64


def main(tokenizer, rows_path, pack, arms):
    tok = Tokenizer.from_file(tokenizer)
    fam = {}
    for line in open(rows_path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            assert fam.setdefault(r["question"], r["family_id"]) == r["family_id"], "question shared by two families"
    start_id = tok.encode("Problem:", add_special_tokens=False).ids[0]
    bad = 0
    for arm in arms:
        d = Path(pack) / arm
        ids = np.fromfile(d / "shard-00000.npy", dtype=np.uint32)
        mask = np.fromfile(d / "label_mask-00000.npy", dtype=bool)
        m = json.loads((d / "manifest.json").read_text())
        problems = []
        if len(ids) != len(mask) or len(ids) % (WINDOW * BATCH):
            problems.append(f"length {len(ids)} / mask {len(mask)} is not whole batches")
        W = ids.reshape(-1, WINDOW)
        M = mask.reshape(-1, WINDOW)
        if int(ids.max()) >= 50304:
            problems.append("token id out of range")
        multi, nodoc, split = 0, 0, 0
        loss_frac = M.mean(axis=1)
        for w in range(len(W)):
            row, mk = W[w], M[w]
            ends = np.flatnonzero((row == EOS) & mk)  # trained EOS = end of a document
            if len(ends) == 0:
                nodoc += 1
                continue
            if row[0] != start_id:
                split += 1
            first, fams = 0, []
            for e in ends:
                text = tok.decode([int(x) for x in row[first:e]])
                cuts = [text.find(m) for m in ("\nSolution:\n", "\nAnswer: ") if text.find(m) > 0]
                q = text[len("Problem: "): min(cuts)] if cuts else text
                fams.append(fam.get(q))
                first = e + 1
            if None in fams or len(set(fams)) != len(fams):
                multi += 1
            tail = row[first:]
            if (tail != EOS).any() or mk[first:].any():
                split += 1  # tokens after the last document that are not masked EOS filler
        if nodoc or split or multi:
            problems.append(f"windows without a document {nodoc}, not starting at / ending in whole documents {split}, "
                            f"with an unknown or repeated family {multi}")
        fifths = [round(float(x.mean()), 3) for x in np.array_split(loss_frac, 5)]
        print(f"{arm}: {len(W)} windows ({len(W) // BATCH} steps), loss fraction {mask.mean():.4f}, "
              f"per fifth of the run {fifths}, passes {m.get('passes')}, "
              f"{'OK' if not problems else 'PROBLEMS: ' + '; '.join(problems)}")
        bad += bool(problems)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    a = sys.argv[1:]
    arms = a[a.index("--arms") + 1].split(",") if "--arms" in a else \
        "bare,complete,fade_ordered,fade_shuffled,bare_pm,complete_pm".split(",")
    main(a[0], a[1], a[2], arms)
