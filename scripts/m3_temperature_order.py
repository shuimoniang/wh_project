"""Audit all complete 100 ps Zig_2 M3GNet seeds without fitting a transport law."""
import csv
import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

from .audit_initial_states import check
from .check_framework import sulfur_shells
from .production_local import sample
from .sulfur_registry import distances
from .summarize_diffusion import read_csv


def review(row):
    qc = json.loads(Path(row["qc"]).read_text())
    path = Path(qc["run"])
    meta = json.loads((path/"run.json").read_text())
    temp, seed = int(row["temperature_K"]), int(row["seed"])
    if (meta["model"], meta["temperature_K"], meta["seed"], meta["structure"],
            meta["step_fs"], qc["total_steps"], qc["equilibration_steps"]) != (
                "m3gnet", temp, seed, "data/qi_zig2_relaxed.cif", 1, 110000, 10000):
        raise ValueError(path)
    check(path/"run.json")
    ref = sample(path, 0)
    centers = ref.numbers[np.isin(ref.numbers, [15, 32])]
    old = np.sort(sulfur_shells(ref)[0], axis=1)
    data = []
    for step in range(11000, 110001, 1000):
        f = sample(path, step)
        shell, _ = sulfur_shells(f)
        same = (old == np.sort(shell, axis=1)).all(axis=1)
        data.append([np.median(distances(f, ref)), same[centers == 32].mean(), same[centers == 15].mean()])
    a = np.asarray(data)
    diag = qc["structure_diagnostic"]
    return [temp, seed, diag["median_framework_coherent_ratio"], diag["max_persistent_shell_change_ps"],
            np.median(a[:, 0]), *a[:, 1:].mean(axis=0), qc["status"], row["structure_review"]]


def main(root, out):
    rows = [review(r) for r in read_csv(root/"tables/diffusion_results.csv")
            if r["reference_id"] == "qi_zig2" and r["model"] == "m3gnet" and r["qc"]]
    if len({tuple(r[:2]) for r in rows}) != len(rows):
        raise ValueError("Duplicate condition")
    with (out/"m3_order.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("T_K seed order longest_ps median_site_A Ge_shell P_shell numeric structure".split())
        writer.writerows(rows)
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6), layout="constrained")
    for j, seed in enumerate([1729, 2718, 3141]):
        group = [r for r in rows if r[1] == seed]
        if not group:
            continue
        for ax, col in zip(axes, [2, 4, 3]):
            ax.scatter([r[0]+(j-1)*7 for r in group], [r[col] for r in group], marker=["o","^","s"][j],
                       color=["#126c75","#be5c23","#7154a0"][j], label=str(seed))
    axes[0].axhline(.35, ls="--", color="gray")
    axes[0].legend(frameon=False)
    for ax, label in zip(axes, ["Framework coherence", "Nearest initial S site (Å)", "Longest shell change (ps)"]):
        ax.set(xlabel="Temperature (K)", title=label, xticks=[500,600,700,800,900], xlim=(455,945))
        ax.set_ylim(bottom=0)
        ax.grid(alpha=.18)
    fig.suptitle("Zig_2 LGPS   /   M3GNet   /   100 ps")
    fig.savefig(out/"m3_order.svg")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
