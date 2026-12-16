"""Plot additive log changes for the two paths from baseline to extended D."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .summarize_diffusion import read_csv


def draw(path, target):
    if target.exists():
        raise FileExistsError(target)
    rows = read_csv(path)
    fig, ax = plt.subplots(figsize=(8.7, .32*len(rows)+1.75), layout="constrained")
    labels = []
    for i, row in enumerate(rows):
        material, temperature, model, seed = row["run_id"].rsplit("_", 3)
        labels.append(f"{'LGPS' if material == 'qi_zig2' else 'β-Li₃PS₄'}   {temperature}   "
                      f"{'MACE' if model == 'mace' else 'CHGNet'}   {seed}")
        if (i//3) % 2 == 0:
            ax.axhspan(i-.5, i+.5, color="#eff3f7", zorder=-2)
    y = np.arange(len(rows))
    for field, label, offset, color in (("duration_factor", "Duration", -.16, "#157670"),
                                        ("window_factor", "Lag window", .16, "#be6223")):
        ax.barh(y+offset, np.log([float(r[field]) for r in rows]), height=.27, label=label, color=color)
    ax.scatter(np.log([float(r["protocol_ratio"]) for r in rows]), y, marker="D",
               label="Net change", color="#222b46", s=17, zorder=3)
    ax.set_yticks(y, labels, fontsize=9)
    ax.set_ylim(len(y)-.5, -.5)
    ax.axvline(0, color="#58637a", linewidth=.8)
    ax.set_xlabel("Change in ln D     (negative = lower estimate)")
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(.5, 1), frameon=False)
    fig.suptitle("100 to 200 ps   |   Candidate diffusion estimates", fontsize=14)
    fig.savefig(target)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("svg", type=Path)
    args = parser.parse_args()
    draw(args.csv, args.svg)
