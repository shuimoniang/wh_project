"""Compare fixed-temperature local and global structural metrics in matched seed triplets."""
import csv
import json
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .lgps_low_order import sample, trace


def summarize(rows):
    values = np.asarray([row[1:] for row in rows], dtype=float)
    np.testing.assert_array_equal(values[:, 0], np.arange(221)/2)
    if not np.isfinite(values).all():
        raise ValueError("Invalid structural measurement")
    production = values[values[:, 0] > 10]
    late = production[production[:, 0] > 60]
    return [*np.median(late[:, 1:4], axis=0), np.mean(production[:, 4]),
            int((production[:, 1] < .35).sum())]


def main(root, out, temperature=500):
    models = ["mace", "chgnet", "m3gnet"]
    seeds = [1729, 2718, 3141]
    data = []
    for seed in seeds:
        initial = None
        for model in models:
            name = f"qi_zig2_{temperature}K_{model}_{seed}"
            qc = json.loads((root/"qc"/name/"production_qc.json").read_text())
            run = Path(qc["run"])
            if run.name != name or qc["total_steps"] != 110000 or qc["equilibration_steps"] != 10000:
                raise ValueError(name)
            if initial is None:
                initial = sample(run, 0)
            rows = list(trace(run, initial, seed, temperature))
            if any(r[0] != model for r in rows):
                raise ValueError(name)
            data.append([seed, model, *summarize(rows)])
    with (out/f"lgps{temperature}.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("seed model late_order late_site_A late_pair_W1_A shell_fraction below_of_200".split())
        writer.writerows(data)
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.5), layout="constrained")
    for j, ax in enumerate(axes):
        for i, seed in enumerate(seeds):
            ax.plot(range(3), [row[j+2] for row in data if row[0] == seed],
                    marker=["o", "^", "s"][i], lw=1, color=["#17655d","#be561e","#544689"][i],
                    label=str(seed))
        ax.set_xticks(range(3), ["MACE", "CHGNet", "M3GNet"])
        ax.set_ylabel(["Framework coherence", "Nearest S site (Å)", "S–S distribution W₁ (Å)"][j])
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=.2)
    axes[1].legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(.5,1))
    fig.savefig(out/f"lgps{temperature}.svg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--temperature", type=int, default=500, choices=(500, 600, 650, 700, 800, 900))
    args = parser.parse_args()
    main(args.root, args.out, args.temperature)
