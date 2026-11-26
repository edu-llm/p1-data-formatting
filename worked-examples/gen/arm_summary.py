"""Per-arm Pass@N and PassRatio@N with 95% intervals (Table 4 of the paper).

Pass@N gets a Wilson interval that treats prompts as independent, and also a family-cluster bootstrap interval;
PassRatio@N, a mean of per-prompt fractions, gets the family-cluster bootstrap interval (families resampled with
replacement, percentile interval, 5,000 draws). Input is the per-prompt file score_parallel.py writes (--out).

usage: arm_summary.py --out-json summary.json --out-md summary.md NAME=per_prompt.jsonl [NAME=per_prompt.jsonl ...]
"""
import argparse
import json
import math
import random
from collections import defaultdict
from pathlib import Path


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def cluster_ci(rows, key, draws, seed):
    fam = defaultdict(list)
    for r in rows:
        fam[r["family_id"]].append(float(r[key]))
    cl = list(fam.values())
    n = sum(len(c) for c in cl)
    est = sum(sum(c) for c in cl) / n
    rng = random.Random(seed)
    sums = [(sum(c), len(c)) for c in cl]
    est_b = []
    for _ in range(draws):
        s = t = 0
        for _ in sums:
            a, b = sums[rng.randrange(len(sums))]
            s += a
            t += b
        est_b.append(s / t)
    est_b.sort()
    return est, est_b[int(0.025 * draws)], est_b[int(0.975 * draws)], len(cl), n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arms", nargs="+", help="NAME=per_prompt.jsonl")
    ap.add_argument("--draws", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out-json", type=Path, required=True)
    ap.add_argument("--out-md", type=Path, required=True)
    a = ap.parse_args()
    out = {}
    lines = ["| Arm | Pass@8 [95% Wilson] | Pass@8 [95% cluster bootstrap] | PassRatio@8 [95% cluster bootstrap] |",
             "|---|---|---|---|"]
    for spec in a.arms:
        name, path = spec.split("=", 1)
        rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        k = sum(bool(r["any_correct"]) for r in rows)
        wl, wh = wilson(k, len(rows))
        pe, pl, ph, nf, n = cluster_ci(rows, "any_correct", a.draws, a.seed)
        re_, rl, rh, _, _ = cluster_ci(rows, "ratio", a.draws, a.seed)
        out[name] = {"prompts": n, "families": nf, "pass_at_8": pe, "pass_at_8_wilson": [wl, wh],
                     "pass_at_8_cluster": [pl, ph], "passratio_at_8": re_, "passratio_at_8_cluster": [rl, rh]}
        lines.append(f"| {name} | {100 * pe:.2f}% [{100 * wl:.2f}, {100 * wh:.2f}] | [{100 * pl:.2f}, {100 * ph:.2f}] | "
                     f"{100 * re_:.2f}% [{100 * rl:.2f}, {100 * rh:.2f}] |")
    a.out_json.write_text(json.dumps(out, indent=1), encoding="utf-8")
    a.out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
