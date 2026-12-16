"""Audit M3GNet structural alerts in two independently defined temperature grids."""
import csv
import json
import sys
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .beta_chgnet_order import collect
from .summarize_diffusion import read_csv


GRIDS = {"qi_zig2": (500, 600, 700, 800, 900), "prx_li3ps4": (498, 548, 573, 598, 648)}
SEEDS = (1729, 2718, 3141)


def matrix(rows):
    expected = {(ref, t, seed) for ref, temps in GRIDS.items() for t, seed in product(temps, SEEDS)}
    found = {}
    for r in rows:
        if r["model"] != "m3gnet":
            continue
        key = r["reference_id"], int(r["temperature_K"]), int(r["seed"])
        if key not in expected or key in found or not r["qc"]:
            raise ValueError(key)
        found[key] = r
    if set(found) != expected:
        raise ValueError("Incomplete M3GNet grid")
    return found


def audit(root):
    rows = matrix(read_csv(root/"tables/diffusion_results.csv"))
    windows = {(t, int(s)): values for t, s, *values in collect(root, "m3gnet")}
    for (ref, temp, seed), row in sorted(rows.items()):
        qc = json.loads(Path(row["qc"]).read_text())
        run = Path(qc["run"])
        meta = json.loads((run/"run.json").read_text())
        if (run.name, meta["model"], meta["temperature_K"], meta["seed"], qc["total_steps"],
                qc["equilibration_steps"], qc["status"]) != (
                row["run_id"], "m3gnet", temp, seed, 110000, 10000, row["numerical_status"]):
            raise ValueError(run)
        d = qc["structure_diagnostic"]
        order = d["median_framework_coherent_ratio"]
        exchange = d["max_persistent_shell_change_ps"]
        if d["stride_fs"] != 50 or not np.isfinite([order, exchange]).all():
            raise ValueError(run)
        if (order < .35 or exchange >= .5) != d["structural_risk_flag"]:
            raise ValueError(run)
        low_windows = windows[temp, seed][4] if ref == "prx_li3ps4" else ""
        yield [ref, temp, seed, qc["status"], order, exchange, d["structural_risk_flag"],
               low_windows, row["qc"]]


def main(root, out):
    records = list(audit(root))
    with (out/"m3_full.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("reference T_K seed numeric order exchange_ps risk beta_low_windows qc".split())
        writer.writerows(records)
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.6), sharex="col", sharey="row", layout="constrained")
    for col, (ref, temps) in enumerate(GRIDS.items()):
        for j, seed in enumerate(SEEDS):
            group = [row for row in records if row[0] == ref and row[2] == seed]
            for ax, field in zip(axes[:, col], (4, 5)):
                ax.scatter(np.arange(5)+(j-1)*.16, [r[field] for r in group],
                           marker=["o","^","s"][j], color=["#296998","#197061","#ab4419"][j],
                           label=str(seed), s=32, zorder=3)
                ax.grid(axis="y", alpha=.2)
        axes[0, col].set_title(["LGPS", "β-Li₃PS₄"][col])
        axes[0, col].axhline(.35, color="#655762", ls="--")
        axes[0, col].set_ylim(0, .39)
        axes[1, col].set_yscale("symlog", linthresh=.5)
        axes[1, col].axhline(.5, color="#655762", ls="--")
        axes[1, col].set_yticks([0,.5,1,10,100], ["0","0.5","1","10","100"])
        axes[1, col].set_xticks(range(5), temps)
        axes[1, col].set_xlabel("Temperature (K)")
    axes[0, 0].set_ylabel("Framework coherence")
    axes[1, 0].set_ylabel("Longest shell change (ps)")
    axes[0, 1].legend(ncol=3, frameon=False, loc="center", bbox_to_anchor=(.5,.64))
    fig.savefig(out/"m3_full.svg")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
