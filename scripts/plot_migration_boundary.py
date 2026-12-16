"""Plot segmentation sensitivity without treating cuts as independent observations."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt


def main():
    folder = Path("results/recheck/mace700-long")
    with (folder/"boundaries1729.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (folder/"duration1729.csv").open() as f:
        blocks = list(csv.DictReader(f))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.7, 3.6), layout="constrained")
    ax.axhline(30, color="#994419", ls="--", label="30% limit")
    ax.plot([int(r["duration_ps"]) for r in blocks],
            [100*float(r["max_relative_deviation"]) for r in blocks], "o-", color="#2469ac")
    ax.set(xlabel="Production duration (ps)", ylabel="Max. block deviation (%)",
           ylim=(0, 42), title="MACE 700 K   /   seed 1729")
    ax.legend(frameon=False)
    bx.axhline(0, color="grey", lw=.8)
    for lo, color, label in [("20", "#2469ac", "20–50 ps"), ("10", "#147d65", "10–25 ps")]:
        select = [r for r in rows if r["low_ps"] == lo and r["cut"] != "both"]
        for kind, marker in [("control", "o"), ("migration", "D"), ("extension", "s")]:
            entries = [r for r in select if r["cut"] == kind]
            bx.scatter([float(r["production_ps"]) for r in entries],
                       [float(r["change_pct"]) for r in entries], marker=marker, color=color,
                       s=24 if kind == "control" else 52, edgecolors="white", linewidths=.5,
                       label=label if kind == "control" else None)
    bx.set(title="Excluding displacements across a cut", xlabel="Cut in production time (ps)",
           ylabel="Change in D (%)", ylim=(-22, 23))
    bx.legend(frameon=False, ncol=2, fontsize=9)
    fig.savefig(folder/"boundary1729.svg")


if __name__ == "__main__":
    main()
