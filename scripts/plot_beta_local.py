"""Show every time window, without pooling structurally flagged trajectories."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(path):
    groups = defaultdict(list)
    with path.open() as source:
        for row in csv.DictReader(source):
            groups[row["run"]].append(row)
    fig, axes = plt.subplots(1, 2, figsize=(9, 1.8 + len(groups)*.39), sharey=True, layout="constrained")
    labels = []
    for i, (name, rows) in enumerate(sorted(groups.items(), key=lambda item: item[0].split("_")[3:])):
        if [int(r["production_start_ps"]) for r in rows] != list(range(0, 100, 10)):
            raise ValueError(name)
        temp, model, seed = name.split("_")[-3:]
        risk = rows[0]["risk"] == "True"
        labels.append(f"{model.upper()}   {temp}   {seed}" + (" *" if risk else ""))
        color = "#ad4d22" if risk else "#147d65"
        for ax, key in zip(axes, ["median_angle_deg", "rho"]):
            values = [float(r[key]) for r in rows if r[key]]
            ax.scatter(values, np.full(len(values), i), color=color, alpha=.45, s=19)
            if values:
                ax.scatter(np.median(values), i, marker="D", s=42, color=color, edgecolor="white")
    axes[0].set_yticks(range(len(labels)), labels)
    axes[0].invert_yaxis()
    axes[0].set(xlim=(0,180), xlabel="Median reorientation (degrees)")
    axes[1].set(xlim=(-1,1), xlabel="Local Spearman correlation")
    axes[1].axvline(0, color="gray", ls="--", lw=1, zorder=0)
    fig.suptitle("β-Li₃PS₄   /   dots: 10 ps windows     diamonds: median     * framework alert")
    fig.savefig(path.with_suffix(".svg"))


if __name__ == "__main__":
    plot(Path(sys.argv[1]))
