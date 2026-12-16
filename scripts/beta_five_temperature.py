"""Matched beta-phase baseline comparisons at 10 ps, including structural failures."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .beta_matched_motion import compare
from .summarize_diffusion import write_csv

TEMPS = (498, 548, 573, 598, 648)
SEEDS = (1729, 2718, 3141)
MODELS = ("mace", "chgnet", "m3gnet")
FIELDS = "temperature_K model Li_A2 P_A2 S_A2 S_over_P shell_retained order exchange_ps long_windows numeric risk".split()


def matched(root, temperatures):
    for temp in temperatures:
        for seed in SEEDS:
            rows = list(compare(root, temp, seed))
            if tuple(row[1] for row in rows) != MODELS:
                raise ValueError((temp, seed))
            for row in rows:
                if row[0] != temp or len(row) != len(FIELDS) or not all(np.isfinite(x) and x > 0 for x in row[2:5]):
                    raise ValueError(row)
                yield dict(seed=seed, **dict(zip(FIELDS, row)))


def plot(rows, temps, path):
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.1), layout="constrained")
    for ax, field, title in zip(axes, ("Li_A2", "S_A2", "order"),
                                ("Li MSD at 10 ps (Å²)", "S MSD at 10 ps (Å²)", "Framework coherence")):
        for i, (model, name, color) in enumerate(zip(MODELS, ("MACE", "CHGNet", "M3GNet"),
                                                     ("#1c6997", "#00866b", "#ac4b28"))):
            values = np.array([r[field] for r in rows if r["model"] == model]).reshape(len(temps), 3)
            x = np.arange(len(temps)) + .21*(i-1)
            ax.vlines(x, values.min(axis=1), values.max(axis=1), color=color, linewidth=1.4)
            for j, marker in enumerate(("o", "^", "s")):
                ax.scatter(x, values[:, j], color=color, s=19, marker=marker, label=name if j == 0 else None)
        ax.set_xticks(range(len(temps)), temps)
        ax.set(title=title, xlabel="Temperature (K)")
        ax.grid(axis="y", alpha=.22)
        ax.set_axisbelow(True)
        ax.set_ylim(bottom=0)
    axes[2].axhline(.35, ls="--", color="#626262", linewidth=1)
    axes[1].legend(ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.1), frameon=False)
    fig.supxlabel("100 ps per trajectory   |   Seeds: circle 1729, triangle 2718, square 3141", fontsize=9)
    fig.savefig(path)
    plt.close(fig)


def main(base, out, temps):
    rows = list(matched(base, temps))
    out.mkdir(exist_ok=False)
    write_csv(out/"motion.csv", list(rows[0]), rows)
    plot(rows, temps, out/"motion.svg")
    for field in ("Li_A2", "S_A2", "P_A2", "order"):
        x = np.array([r[field] for r in rows]).reshape(-1, 3)
        print(field, "increasing", sum((np.diff(x, axis=1) > 0).all(axis=1)),
              "decreasing", sum((np.diff(x, axis=1) < 0).all(axis=1)), "of", len(x))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--without-498", action="store_true")
    args = parser.parse_args()
    main(args.base, args.out, TEMPS[1:] if args.without_498 else TEMPS)
