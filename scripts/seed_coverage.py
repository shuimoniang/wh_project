"""Check all 30 conditions against released seed lists and visualize replication."""
import argparse
import csv
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from .summarize_diffusion import read_csv

MATERIALS = {"qi_zig2": ("LGPS", [500, 600, 700, 800, 900]),
             "prx_li3ps4": ("β-Li₃PS₄", [498, 548, 573, 598, 648])}
MODELS = ("mace", "chgnet", "m3gnet")
SEEDS = ("1729", "2718", "3141")


def key(row):
    return row["reference_id"], row["model"], int(row["temperature_K"])


def coverage(rows, errors):
    groups = {}
    for row in rows:
        group = groups.setdefault(key(row), {})
        if row["seed"] in group:
            raise ValueError("Duplicate seed")
        if bool(row["D_cm2_s"]) != (row["status"] == "released_per_seed"):
            raise ValueError("Inconsistent release")
        group[row["seed"]] = row
    expected = {}
    data = []
    for ref, (_, temperatures) in MATERIALS.items():
        for model, t in product(MODELS, temperatures):
            group = groups.pop((ref, model, t), {})
            if set(group) != set(SEEDS):
                raise ValueError("Missing or unexpected seed")
            released = [s for s in SEEDS if group[s]["D_cm2_s"]]
            complete = sum(bool(r["qc"]) for r in group.values())
            if any(not group[s]["qc"] for s in released):
                raise ValueError("Missing QC")
            if len(released) >= 2:
                expected[ref, model, t] = sorted(released)
            data.append([ref, model, t, complete, len(released), "/".join(released),
                         *(group[s]["status"] for s in SEEDS)])
    actual = {key(r): sorted(r["seeds"].split("/")) for r in errors}
    if groups or len(actual) != len(errors) or actual != expected:
        raise ValueError("Mismatched benchmark groups")
    return data


def main(root, out):
    data = coverage(read_csv(root/"diffusion_results.csv"), read_csv(root/"benchmark_errors.csv"))
    with (out/"coverage.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["reference", "model", "T_K", "reviewed", "released", "seeds", *SEEDS])
        writer.writerows(data)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), layout="constrained")
    for ax, (ref, (title, temperatures)) in zip(axes, MATERIALS.items()):
        ax.set(xlim=(0, 5), ylim=(3, 0), title=title, xlabel="Temperature (K)")
        ax.set_xticks([i+.5 for i in range(5)], temperatures)
        ax.set_yticks([i+.5 for i in range(3)], ["MACE", "CHGNet", "M3GNet"])
        for material, model, t, done, count, *_ in data:
            if material != ref:
                continue
            x, y = temperatures.index(t), MODELS.index(model)
            color = ["#eef0f3", "#ffe1a8", "#95d4c4", "#10685c"][count]
            ax.add_patch(Rectangle((x, y), 1, 1, fc=color, ec="white", lw=2))
            ax.text(x+.5, y+.5, str(count) + ("*" if done < 3 else ""),
                    ha="center", va="center", color="white" if count == 3 else "#1d2939", fontsize=14)
        ax.spines[:].set_visible(False)
    fig.suptitle("Eligible independent seeds per condition (maximum 3)    * incomplete")
    fig.savefig(out/"coverage.svg")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tables", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    main(args.tables, args.out)
