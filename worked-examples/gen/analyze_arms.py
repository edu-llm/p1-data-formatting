"""Paired family-cluster comparison of the worked-example arms, with Holm correction for the primary contrasts.

Input is the per-prompt file score_samples.py / score_parallel.py write (--out): one row per prompt with family_id, type,
any_correct (Pass@N), ratio (PassRatio@N) and maj (maj@N). The bootstrap and the cluster sign-flip test are the
released analyze_passn_eval.py procedures (edu-llm/p1-scaffolding-results): families are resampled with replacement
(percentile 95% interval, 5,000 draws) and cluster sums are sign-flipped (two-sided p, 5,000 permutations).

Contrasts
  primary    Pass@N on the chosen source, six pairs (complete, fade_ordered and fade_shuffled against bare;
             fade_ordered against complete; fade_ordered against fade_shuffled; and, for H4, complete_pm against
             bare_pm); two-sided p values are Holm-adjusted across these six.
  secondary  PassRatio@N and maj@N for the same pairs, and every contrast below whose arms were given; all unadjusted:
             pass-matched controls (fade_ordered - bare_pm, fade_ordered - complete_pm, bare - bare_pm,
             complete - complete_pm), fade_shuffled - complete (kept in the released output, not in the paper) and
             each arm against the base model.

usage: analyze_arms.py --arm bare=per_prompt_bare.jsonl --arm complete=... [--base base=per_prompt_base.jsonl]
                       [--source gsm|math|all] --out-json report.json --out-md report.md
"""
import argparse
import json
import random
from pathlib import Path

PRIMARY = [("complete", "bare"), ("fade_ordered", "bare"), ("fade_shuffled", "bare"),
           ("fade_ordered", "complete"), ("fade_ordered", "fade_shuffled"), ("complete_pm", "bare_pm")]
SECONDARY = [("fade_ordered", "bare_pm"), ("fade_ordered", "complete_pm"),
             ("bare", "bare_pm"), ("complete", "complete_pm"), ("fade_shuffled", "complete")]
METRICS = [("any_correct", "Pass@N"), ("ratio", "PassRatio@N"), ("maj", "maj@N")]


def mean(v):
    return sum(v) / max(len(v), 1)


def quantile(sorted_values, q):
    pos = q * (len(sorted_values) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] * (1 - (pos - lo)) + sorted_values[hi] * (pos - lo)


def bootstrap_diff(rng, clusters, left, right, samples):
    rows = [(sum(left[i] - right[i] for i in idx), len(idx)) for idx in clusters.values()]
    draws = []
    for _ in range(samples):
        total = count = 0
        for _ in rows:
            s, c = rng.choice(rows)
            total += s
            count += c
        draws.append(total / max(count, 1))
    draws.sort()
    return {"diff": mean([a - b for a, b in zip(left, right)]), "ci95_low": quantile(draws, 0.025),
            "ci95_high": quantile(draws, 0.975)}


def signflip_p(rng, clusters, left, right, samples):
    sums = [sum(left[i] - right[i] for i in idx) for idx in clusters.values()]
    obs = abs(sum(sums))
    hits = 0
    for _ in range(samples):
        if abs(sum(s if rng.random() < 0.5 else -s for s in sums)) >= obs:
            hits += 1
    return (hits + 1) / (samples + 1)


def holm(pvals):
    """Holm step-down adjusted p values, in the input order."""
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adj, running = [0.0] * len(pvals), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvals) - rank) * pvals[i]))
        adj[i] = running
    return adj


def load(path, source):
    rows = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if source == "all" or r["type"].lower().startswith(source):
                rows[r["instance_id"]] = r
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", action="append", default=[], help="NAME=per_prompt.jsonl (bare, complete, fade_ordered, ...)")
    ap.add_argument("--base", default=None, help="base=per_prompt.jsonl for the base model")
    ap.add_argument("--source", default="gsm", choices=["gsm", "math", "all"])
    ap.add_argument("--bootstrap-samples", type=int, default=5000)
    ap.add_argument("--permutation-samples", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261102)
    ap.add_argument("--out-json", type=Path, required=True)
    ap.add_argument("--out-md", type=Path, required=True)
    a = ap.parse_args()
    arms = {s.split("=", 1)[0]: load(s.split("=", 1)[1], a.source) for s in a.arm}
    if a.base:
        arms["base"] = load(a.base.split("=", 1)[1], a.source)
    ids = None
    for rows in arms.values():
        ids = set(rows) if ids is None else ids & set(rows)
    ids = sorted(ids)
    print(f"{len(arms)} arms, {len(ids)} prompts in common ({a.source})")
    first = next(iter(arms.values()))
    clusters = {}
    for k, i in enumerate(ids):
        clusters.setdefault(str(first[i]["family_id"]), []).append(k)
    vec = {n: {m: [rows[i][m] if isinstance(rows[i][m], (int, float)) and not isinstance(rows[i][m], bool)
                   else float(rows[i][m]) for i in ids] for m, _ in METRICS} for n, rows in arms.items()}
    pairs = [(l, r, "primary") for l, r in PRIMARY if l in arms and r in arms]
    pairs += [(l, r, "secondary") for l, r in SECONDARY if l in arms and r in arms]
    pairs += [(n, "base", "secondary") for n in arms if n != "base" and "base" in arms]
    report = {"source": a.source, "prompts": len(ids), "families": len(clusters),
              "arms": {n: {lab: mean(vec[n][m]) for m, lab in METRICS} for n in arms}, "contrasts": []}
    rng = random.Random(a.seed)
    for l, r, kind in pairs:
        for m, lab in METRICS:
            b = bootstrap_diff(rng, clusters, vec[l][m], vec[r][m], a.bootstrap_samples)
            p = signflip_p(rng, clusters, vec[l][m], vec[r][m], a.permutation_samples)
            report["contrasts"].append({"left": l, "right": r, "metric": lab, "kind": kind, **b, "p": p,
                                        "primary": kind == "primary" and m == "any_correct"})
    prim = [c for c in report["contrasts"] if c["primary"]]
    for c, adj in zip(prim, holm([c["p"] for c in prim])):
        c["p_holm"] = adj
    a.out_json.write_text(json.dumps(report, indent=1), encoding="utf-8")
    lines = [f"# Arm comparison ({a.source}, {len(ids)} prompts, {len(clusters)} families)", "",
             "| Arm | " + " | ".join(lab for _, lab in METRICS) + " |", "|---|" + "---|" * len(METRICS)]
    for n in arms:
        lines.append(f"| {n} | " + " | ".join(f"{100 * report['arms'][n][lab]:.2f}%" for _, lab in METRICS) + " |")
    lines += ["", "| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |", "|---|---|---|---|---|"]
    for c in report["contrasts"]:
        hp = f"{c['p_holm']:.4f}" if "p_holm" in c else ""
        lines.append(f"| {c['left']} - {c['right']} | {c['metric']} | {100 * c['diff']:.2f} "
                     f"[{100 * c['ci95_low']:.2f}, {100 * c['ci95_high']:.2f}] | {c['p']:.4f} | {hp} |")
    a.out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main()
