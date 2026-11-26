"""Recompute the sign-flip p values of an analyze_arms.py report with more permutations, keeping its intervals.

With B permutations the smallest p the test can return is 1/(B+1), and the Holm adjustment multiplies the smallest of
the six primary p values by 6, so 5,000 permutations cannot show an adjusted p below 0.0012. This script reruns only
the cluster sign-flip test of analyze_arms.py (same statistic, same two-sided rule, same (hits + 1) / (B + 1) estimate)
with B permutations drawn from its own seed, re-applies Holm across the primary contrasts, and leaves each contrast's
difference and bootstrap interval as analyze_arms.py wrote them.

usage: repermute.py --report contrasts.json --arm bare=... [--base base=...] --source gsm --permutations 100000
                    --out-json new.json --out-md new.md
"""
import argparse
import json
from pathlib import Path

import numpy as np

from analyze_arms import METRICS, holm, load


def signflip_p(rng, sums, samples, chunk=5000):
    obs = abs(sums.sum())
    hits = done = 0
    while done < samples:
        k = min(chunk, samples - done)
        signs = rng.integers(0, 2, size=(k, sums.size), dtype=np.int8) * 2 - 1
        hits += int((np.abs(signs @ sums) >= obs - 1e-9).sum())
        done += k
    return (hits + 1) / (samples + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", type=Path, required=True, help="analyze_arms.py JSON whose p values are recomputed")
    ap.add_argument("--arm", action="append", default=[])
    ap.add_argument("--base", default=None)
    ap.add_argument("--source", default="gsm", choices=["gsm", "math", "all"])
    ap.add_argument("--permutations", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=20261113)
    ap.add_argument("--out-json", type=Path, required=True)
    ap.add_argument("--out-md", type=Path, required=True)
    a = ap.parse_args()
    report = json.loads(a.report.read_text(encoding="utf-8"))
    assert report["source"] == a.source, (report["source"], a.source)
    arms = {s.split("=", 1)[0]: load(s.split("=", 1)[1], a.source) for s in a.arm}
    if a.base:
        arms["base"] = load(a.base.split("=", 1)[1], a.source)
    ids = None
    for rows in arms.values():
        ids = set(rows) if ids is None else ids & set(rows)
    ids = sorted(ids)
    first = next(iter(arms.values()))
    clusters = {}
    for k, i in enumerate(ids):
        clusters.setdefault(str(first[i]["family_id"]), []).append(k)
    assert (len(ids), len(clusters)) == (report["prompts"], report["families"])
    idx = list(clusters.values())
    vec = {n: {m: np.array([float(rows[i][m]) for i in ids]) for m, _ in METRICS} for n, rows in arms.items()}
    rng = np.random.default_rng(a.seed)
    lab2m = {lab: m for m, lab in METRICS}
    for c in report["contrasts"]:
        d = vec[c["left"]][lab2m[c["metric"]]] - vec[c["right"]][lab2m[c["metric"]]]
        assert abs(d.mean() - c["diff"]) < 1e-12
        sums = np.array([d[g].sum() for g in idx])
        c["p_5000"] = c["p"]
        c["p"] = signflip_p(rng, sums, a.permutations)
        c.pop("p_holm", None)
    prim = [c for c in report["contrasts"] if c["primary"]]
    for c, adj in zip(prim, holm([c["p"] for c in prim])):
        c["p_holm"] = adj
    report["permutations"] = a.permutations
    report["permutation_seed"] = a.seed
    a.out_json.write_text(json.dumps(report, indent=1), encoding="utf-8")
    lines = [f"# Arm comparison ({a.source}, {report['prompts']} prompts, {report['families']} families; "
             f"p from {a.permutations:,} sign flips)", "",
             "| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |", "|---|---|---|---|---|"]
    for c in report["contrasts"]:
        hp = f"{c['p_holm']:.5f}" if "p_holm" in c else ""
        lines.append(f"| {c['left']} - {c['right']} | {c['metric']} | {100 * c['diff']:.2f} "
                     f"[{100 * c['ci95_low']:.2f}, {100 * c['ci95_high']:.2f}] | {c['p']:.5f} | {hp} |")
    a.out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{a.source}: {len(report['contrasts'])} contrasts, floor {1 / (a.permutations + 1):.6f}")


if __name__ == "__main__":
    main()
