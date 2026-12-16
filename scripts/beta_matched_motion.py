"""Compare equal-seed beta trajectories at fixed 10 ps lag, without release decisions."""
import csv
import json
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .audit_initial_states import check
from .check_framework import sulfur_shells
from .production_local import sample
from .run_pilot import sha256


def displacement(xyz, atoms, lag=10):
    delta = xyz[lag:] - xyz[:-lag]
    fw = atoms.numbers != 3
    drift = np.average(delta[:, fw], axis=1, weights=atoms.get_masses()[fw])
    return delta - drift[:, None, :]


def analyze(qc, initial, seed=1729):
    record = json.loads(qc.read_text())
    run = Path(record["run"])
    meta = json.loads((run/"run.json").read_text())
    if (record["total_steps"], record["equilibration_steps"], meta["step_fs"],
            meta["coordinate_mode"], meta["seed"]) != (110000, 10000, 1, "continuous", seed):
        raise ValueError(run)
    if sha256(Path(meta["structure"])) != meta["structure_sha256"]:
        raise ValueError(run)
    check(run/"run.json")
    ref = sample(run, 0)
    for name in ("numbers", "positions", "momenta"):
        np.testing.assert_allclose(ref.arrays[name], initial.arrays[name], atol=1e-9, rtol=0)
    np.testing.assert_allclose(ref.cell.array, initial.cell.array, atol=1e-9, rtol=0)
    frames = [sample(run, step) for step in range(10000, 110001, 1000)]
    delta = displacement(np.stack([f.positions for f in frames]), ref)
    squares = np.sum(delta**2, axis=-1)
    parts = [squares[:, ref.numbers == z].mean() for z in (3, 15, 16)]
    li = squares[:, ref.numbers == 3]
    frac = (li[::10] >= 25).mean(axis=1)
    np.testing.assert_allclose(frac, record["long_range_fraction_per_10ps"])
    shell = np.sort(sulfur_shells(ref)[0])
    keep = np.mean([(np.sort(sulfur_shells(f)[0]) == shell).all(axis=1) for f in frames[1:]])
    diag = record["structure_diagnostic"]
    return [meta["temperature_K"], meta["model"], *parts, parts[2]/parts[1], keep,
            diag["median_framework_coherent_ratio"], diag["max_persistent_shell_change_ps"],
            int((frac >= .25).sum()), record["status"], diag["structural_risk_flag"]]


def compare(root, temp, seed=1729):
    initial = None
    for model in ("mace", "chgnet", "m3gnet"):
        name = f"beta_li3ps4_{temp}K_{model}_{seed}"
        qc = root/"qc"/name/"production_qc.json"
        run = Path(json.loads(qc.read_text())["run"])
        if initial is None:
            initial = sample(run, 0)
        row = analyze(qc, initial, seed)
        if run.name != name or row[:2] != [temp, model]:
            raise ValueError(run)
        yield row


def main(root, out, seed=1729):
    rows = [r for temp in (598, 648) for r in compare(root, temp, seed)]
    with (out/"matched_motion.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow("T_K model Li_A2 P_A2 S_A2 S_over_P shell_retained order exchange_ps long_windows numeric risk".split())
        writer.writerows(rows)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True, layout="constrained")
    for i, ax in enumerate(axes):
        for j, row in enumerate(rows[3*i:3*i+3]):
            ax.bar(np.arange(3)+(j-1)*.24, row[2:5], width=.23, label=row[1].upper(),
                   color=["#2469ac", "#147d65", "#ad4d22"][j])
        ax.set(xticks=range(3), xticklabels=["Li", "P", "S"], yscale="log", title=f"{int(row[0])} K")
        ax.grid(which="major", axis="y", alpha=.25)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("MSD at 10 ps (Å²)")
    axes[0].legend(frameon=False)
    fig.suptitle(f"β-Li₃PS₄    /    seed {seed}    /    1 ps origin spacing")
    fig.savefig(out/"matched_motion.svg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, choices=(1729, 2718, 3141), default=1729)
    args = parser.parse_args()
    main(args.root, args.out, args.seed)
