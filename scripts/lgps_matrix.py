"""Trace each physical LGPS repeat from the 100 ps baseline to its latest decision."""
import csv
import json
import sys
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from .summarize_diffusion import read_csv

MODELS = ("mace", "chgnet", "m3gnet")
TEMPS = (500, 600, 700, 800, 900)
SEEDS = (1729, 2718, 3141)
COLORS = {"pass": "#127467", "numeric": "#ecb34b", "structure": "#b94b4d",
          "both": "#63345e", "hold": "#8695a4"}


def index(rows):
    result = {}
    for row in rows:
        if row["reference_id"] != "qi_zig2":
            continue
        key = (row["model"], int(row["temperature_K"]), int(row["seed"]))
        model, temp, seed = key
        if key in result or row["run_id"] != f"qi_zig2_{temp}K_{model}_{seed}":
            raise ValueError(key)
        result[key] = row
    if set(result) != set(product(MODELS, TEMPS, SEEDS)):
        raise ValueError("Expected 45 unique LGPS runs")
    return result


def classify(row):
    numeric = row["numerical_status"] != "numeric_checks_pass"
    risk = row["structural_risk"] == "True"
    if row["status"] == "released_per_seed":
        if numeric or risk or not float(row["D_cm2_s"]) > 0:
            raise ValueError(row)
        return "pass"
    if row["D_cm2_s"]:
        raise ValueError(row)
    if risk:
        return "both" if numeric else "structure"
    return "numeric" if numeric else "hold"


def collect(root, baseline):
    rows = index(read_csv(root/"tables/diffusion_results.csv"))
    for model, temp, seed in product(MODELS, TEMPS, SEEDS):
        row = rows[model, temp, seed]
        qc = json.loads(Path(row["qc"]).read_text())
        duration = (qc["total_steps"] - qc["equilibration_steps"])/1000
        diag = qc["structure_diagnostic"]
        if (Path(qc["run"]).name != row["run_id"] or qc["equilibration_steps"] != 10000
                or qc["status"] != row["numerical_status"]
                or str(diag["structural_risk_flag"]) != row["structural_risk"]
                or duration not in ((100,) if baseline else (100, 200))):
            raise ValueError(row["run_id"])
        yield [row["run_id"], model, temp, seed, int(duration), classify(row), row["status"],
               diag["median_framework_coherent_ratio"], diag["max_persistent_shell_change_ps"],
               row["D_cm2_s"], row["qc"]]


def main(number, out):
    root = Path("results/recheck")
    groups = [list(collect(root/f"batch{number}", True)),
              list(collect(root/f"combined{number}"/"current", False))]
    for a, b in zip(*groups):
        if a[:4] != b[:4] or (b[4] == 100 and a[:-1] != b[:-1]):
            raise ValueError(a[0])
    with (out/"lgps_matrix.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("scenario id model T_K seed ps category status order exchange_ps D_cm2_s qc".split())
        for label, rows in zip(["baseline", "current"], groups):
            writer.writerows([[label, *row] for row in rows])
    fig, axes = plt.subplots(1, 2, figsize=(10, 5), sharey=True)
    for ax, rows, title in zip(axes, groups, ["100 ps baseline", "Current   /   * 200 ps"]):
        for _, model, temp, seed, length, category, *_ in rows:
            x = TEMPS.index(temp)
            y = 3*MODELS.index(model)+SEEDS.index(seed)
            ax.barh(y, .96, height=.91, left=x-.48, color=COLORS[category])
            if length == 200:
                ax.text(x, y+.16, "*", ha="center", va="center", color="white", fontsize=18)
        ax.set(xticks=range(5), xticklabels=TEMPS, xlabel="Temperature (K)", title=title,
               yticks=range(9), yticklabels=[f"{m.upper()}   {s}" for m in MODELS for s in SEEDS],
               xlim=(-.5,4.5), ylim=(8.5,-.5))
        for boundary in (2.5, 5.5):
            ax.axhline(boundary, color="#283950", lw=1)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    fig.legend(handles=[Patch(color=c, label=l) for c, l in zip(COLORS.values(),
               ["Released", "Numeric flag", "Structure flag", "Both flags", "Group hold"])],
               loc="lower center", ncol=5, frameon=False)
    fig.subplots_adjust(left=.18, bottom=.2, top=.92, right=.98, wspace=.12)
    fig.savefig(out/"lgps_matrix.svg")


if __name__ == "__main__":
    main(int(sys.argv[1]), Path(sys.argv[2]))
