"""Plot 10 ps lithium and framework motion for each matched beta initial state."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .beta_matched_motion import compare


def main(root, temperature, out):
    records = []
    seeds = [1729, 2718, 3141]
    for seed in seeds:
        records.extend([[seed, *r] for r in compare(root, temperature, seed)])
    with (out/f"triplets{temperature}.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("seed T_K model Li_A2 P_A2 S_A2 S_over_P shell_retained order exchange_ps long_windows numeric risk".split())
        writer.writerows(records)
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8), layout="constrained")
    for ax, label, col in zip(axes, ["Li", "P", "S"], (3, 4, 5)):
        for j, model in enumerate(["MACE", "CHGNet", "M3GNet"]):
            ax.bar(np.arange(3)+(j-1)*.25, [r[col] for r in records[j::3]], .23,
                   label=model, color=["#2469ac", "#147d65", "#ad4d22"][j])
        ax.set_xticks(range(3), seeds)
        ax.set(title=label, xlabel="Seed", ylabel="MSD at 10 ps (Å²)")
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=.2)
    axes[1].legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(.5,1.1))
    fig.savefig(out/f"triplets{temperature}.svg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("temperature", type=int, choices=(498, 548, 573, 598, 648))
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    main(args.root, args.temperature, args.out)
