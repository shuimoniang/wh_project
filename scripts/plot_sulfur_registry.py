"""Plot all completed batch34 core conditions, including withheld runs."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    out = parser.parse_args().out
    root = out or Path("results/recheck")
    with (root / "sulfur_registry34.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len({(r["model"], r["T_K"], r["seed"]) for r in rows}) == len(rows) == 23
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6), layout="constrained")
    for ax, key, title in zip(axes, ["median_A", "pair_W1_A", "order"],
                              ["Nearest initial S site (Å)", "S–S distribution shift (Å)",
                               "Framework coherence"]):
        for offset, model, label, color, marker in [
            (-10, "mace", "MACE", "#005e73", "o"),
            (0, "chgnet", "CHGNet", "#c05924", "^"),
            (10, "m3gnet", "M3GNet", "#7444a5", "s"),
        ]:
            subset = [r for r in rows if r["model"] == model]
            x = [int(r["T_K"]) + offset + (["1729", "2718", "3141"].index(r["seed"]) - 1)*3 for r in subset]
            ax.scatter(x, [float(r[key]) for r in subset], color=color, label=label,
                       alpha=.78, marker=marker, s=30)
        ax.set(title=title, xlabel="Temperature (K)", xticks=[600, 700, 800], xlim=(560, 840))
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=.2)
    axes[0].legend(frameon=False, fontsize=8)
    axes[2].axhline(.35, color="gray", ls="--", lw=1)
    fig.savefig(root / "sulfur_registry34.svg")


if __name__ == "__main__":
    main()
