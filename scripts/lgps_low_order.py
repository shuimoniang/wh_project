"""Same-seed LGPS framework trajectories, including equilibration."""
import csv
import json
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .check_framework import sulfur_shells
from .framework_order import intensity, strong_vectors
from .production_local import sample
from .sulfur_registry import distances, sulfur_pairs


def trace(run, initial, seed=1729, temperature=500):
    meta = json.loads((run/"run.json").read_text())
    if (meta["seed"], meta["temperature_K"], meta["step_fs"], meta["stride"],
            meta["coordinate_mode"]) != (seed, temperature, 1, 10, "continuous"):
        raise ValueError(run)
    ref = sample(run, 0)
    for key in ("numbers", "positions", "momenta"):
        np.testing.assert_allclose(ref.arrays[key], initial.arrays[key], atol=1e-9, rtol=0)
    np.testing.assert_allclose(ref.cell.array, initial.cell.array, atol=1e-9, rtol=0)
    mask = ref.numbers != 3
    cell_inverse = np.linalg.inv(ref.cell.array)
    peaks, reference = strong_vectors(ref.positions[mask] @ cell_inverse)
    pairs = sulfur_pairs(ref)
    shells = np.sort(sulfur_shells(ref)[0], axis=1)
    for step in range(0, 110001, 500):
        f = sample(run, step)
        order = intensity(f.positions[mask] @ cell_inverse, peaks).sum()/reference.sum()
        retained = (np.sort(sulfur_shells(f)[0], axis=1) == shells).all(axis=1).mean()
        yield [meta["model"], step/1000, order, np.median(distances(f, ref)),
               np.abs(sulfur_pairs(f)-pairs).mean(), retained]


def main(out, root, temperature=500, seed=1729):
    tag = "order500" if (temperature, seed) == (500, 1729) else f"order{temperature}_{seed}"
    if (out / (tag + ".svg")).exists():
        raise FileExistsError(tag)
    models = ["mace", "chgnet", "m3gnet"]
    colors = ["#2469ac", "#147d65", "#ad4d22"]
    fig, axes = plt.subplots(3, 1, figsize=(8.8, 6), sharex=True, layout="constrained")
    with (out/(tag + ".csv")).open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow("model time_ps order median_site_A pair_W1_A retained".split())
        initial = None
        for model, color in zip(models, colors):
            name = f"qi_zig2_{temperature}K_{model}_{seed}"
            qc = json.loads((root/"qc"/name/"production_qc.json").read_text())
            run = Path(qc["run"])
            if (run.name != name or qc["total_steps"] != 110000 or qc["temperature_K"] != temperature
                    or qc["equilibration_steps"] != 10000):
                raise ValueError(name)
            if initial is None:
                initial = sample(run, 0)
            rows = list(trace(run, initial, seed, temperature))
            if any(r[0] != model for r in rows):
                raise ValueError(name)
            writer.writerows(rows)
            values = np.asarray([row[1:] for row in rows])
            print(model, "last half medians", np.median(values[121:, 1:], axis=0),
                  "below threshold", (values[21:, 1] < .35).sum(), "of 200")
            for i, ax in enumerate(axes, 1):
                ax.plot(values[:, 0], values[:, i], color=color, lw=1.1, label=model.upper())
    for ax, label in zip(axes, ("Framework order", "Nearest S site (Å)", "S–S shift (Å)")):
        ax.set(xlim=(0,110), ylabel=label)
        ax.set_ylim(bottom=0)
        ax.axvspan(0, 10, color="#e4e9ef", zorder=0)
    axes[0].axhline(.35, color="gray", ls="--")
    axes[0].legend(ncol=3, loc="lower center", bbox_to_anchor=(.5, 1), frameon=False)
    axes[-1].set_xlabel("Simulation time (ps)   /   shaded: equilibration")
    fig.savefig(out/(tag + ".svg"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--temperature", type=int, choices=(500, 600, 650, 700, 800, 900), default=500)
    parser.add_argument("--seed", type=int, choices=(1729, 2718, 3141), default=1729)
    args = parser.parse_args()
    main(args.out, args.root, args.temperature, args.seed)
