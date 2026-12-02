"""Figure 2 of the paper: the training-document formats for one four-step problem under each arm (bare, complete,
and the five fade documents of one instance, support 1.0 down to 0.0). Filled boxes carry loss; hatched boxes are
shown as context with no loss. The figure is a schematic and reads no data.

usage: plot_figure2.py --out figure2_formats.pdf
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

BLUE, EDGE = "#4c72b0", "#2f4b7c"
W = {"Problem": 1.25, "Step": 0.95, "Answer": 1.0}
GAP, H = 0.06, 0.62


def row(ax, y, label, boxes):
    ax.text(-0.15, y, label, ha="right", va="center", fontsize=8)
    x = 0.0
    for name, hatched in boxes:
        w = W["Step" if name.startswith("Step") else name]
        if hatched:
            ax.add_patch(Rectangle((x, y - H / 2), w, H, facecolor="white", edgecolor="#555555", hatch="////",
                                   linewidth=0.6))
            ax.text(x + w / 2, y, name, ha="center", va="center", fontsize=7.5, color="#222222",
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85))
        else:
            ax.add_patch(Rectangle((x, y - H / 2), w, H, facecolor=BLUE, edgecolor=EDGE, linewidth=0.6))
            ax.text(x + w / 2, y, name, ha="center", va="center", fontsize=7.5, color="white")
        x += w + GAP
    return x


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    plt.rcParams.update({"font.family": "serif", "font.size": 9, "hatch.color": "#888888", "hatch.linewidth": 0.5})
    fig, ax = plt.subplots(figsize=(6.8, 3.45))
    steps = [f"Step {i}" for i in range(1, 5)]
    row(ax, 7.0, "Bare", [("Problem", False), ("Answer", False)])
    row(ax, 6.0, "Complete", [("Problem", False)] + [(s, False) for s in steps] + [("Answer", False)])
    ys = [4.65, 3.65, 2.65, 1.65, 0.65]
    for y, support in zip(ys, [1.0, 0.75, 0.5, 0.25, 0.0]):
        shown = round(support * 4)
        label = f"Fade, support {support:.1f}" if support in (1.0, 0.0) else f"Fade, support {support:g}"
        xr = row(ax, y, label, [("Problem", False)] + [(s, i < shown) for i, s in enumerate(steps)] + [("Answer", False)])
    xb = xr + 0.08
    top, bot = ys[0] + H / 2, ys[-1] - H / 2
    ax.plot([xb, xb + 0.12, xb + 0.12, xb], [top, top, bot, bot], color="#555555", linewidth=0.7)
    ax.text(xb + 0.3, (top + bot) / 2, "One fade instance:\nfive documents", ha="left", va="center", fontsize=8)
    ly = -0.45
    ax.add_patch(Rectangle((0.3, ly - 0.12), 0.5, 0.24, facecolor=BLUE, edgecolor=EDGE, linewidth=0.6))
    ax.text(0.95, ly, "Trained (carries loss)", ha="left", va="center", fontsize=8)
    ax.add_patch(Rectangle((4.05, ly - 0.12), 0.5, 0.24, facecolor="white", edgecolor="#555555", hatch="////",
                           linewidth=0.6))
    ax.text(4.7, ly, "Shown as context (no loss)", ha="left", va="center", fontsize=8)
    ax.set_xlim(-2.6, xb + 2.6)
    ax.set_ylim(-0.8, 7.45)
    ax.axis("off")
    fig.tight_layout(pad=0.2)
    fig.savefig(a.out, dpi=300)
    print(a.out)


if __name__ == "__main__":
    main()
