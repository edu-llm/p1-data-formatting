"""Figure 1 of the paper: open-condition Pass@8 (a) and PassRatio@8 (b) by training arm, from arm_summary.py output.

Bars are the Table 4 values on the full holdout. Error bars are the Table 4 intervals: the family-cluster bootstrap
(families resampled with replacement, 5,000 draws) for both Pass@8 and PassRatio@8.

usage: plot_figure1.py --summary data/analysis_v2/summary_judge_open.json --out figure1.png
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ARMS = [("base", "Base model"), ("bare", "Bare"), ("complete", "Complete"), ("fade_ordered", "Ordered fade"),
        ("fade_shuffled", "Shuffled fade"), ("bare_pm", "Bare, pass-matched"),
        ("complete_pm", "Complete, pass-matched")]
COLORS = {"base": "#9e9e9e", "bare": "#4c72b0", "complete": "#dd8452", "fade_ordered": "#55a868",
          "fade_shuffled": "#8fd19e", "bare_pm": "#4c72b0", "complete_pm": "#dd8452"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--summary", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    s = json.loads(a.summary.read_text(encoding="utf-8"))
    plt.rcParams.update({"font.family": "serif", "font.size": 9})
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 3.4))
    panels = [("pass_at_8", "pass_at_8_cluster", "Pass@8 (%)", "(a) Pass@8"),
              ("passratio_at_8", "passratio_at_8_cluster", "PassRatio@8 (%)", "(b) PassRatio@8")]
    for ax, (key, ci, ylab, title) in zip(axes, panels):
        x = range(len(ARMS))
        vals = [100 * s[n][key] for n, _ in ARMS]
        lo = [v - 100 * s[n][ci][0] for v, (n, _) in zip(vals, ARMS)]
        hi = [100 * s[n][ci][1] - v for v, (n, _) in zip(vals, ARMS)]
        bars = ax.bar(x, vals, yerr=[lo, hi], capsize=2.5, width=0.7, edgecolor="black", linewidth=0.5,
                      color=[COLORS[n] for n, _ in ARMS], error_kw={"elinewidth": 0.7, "capthick": 0.7})
        for b, (n, _) in zip(bars, ARMS):
            if n.endswith("_pm"):
                b.set_hatch("///")
        for xi, v, h in zip(x, vals, hi):
            ax.text(xi, v + h + 0.02 * max(vals), f"{v:.2f}", ha="center", va="bottom", fontsize=6.5)
        ax.set_xticks(list(x))
        ax.set_xticklabels([lab for _, lab in ARMS], fontsize=7, rotation=35, ha="right", rotation_mode="anchor")
        ax.set_ylabel(ylab)
        ax.set_title(title, fontsize=9)
        ax.set_ylim(0, 1.15 * max(v + h for v, h in zip(vals, hi)))
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(a.out, dpi=250)
    print(a.out)


if __name__ == "__main__":
    main()
