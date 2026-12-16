"""Compare discrete seed choices with extrema from the digitization intervals."""
import argparse
import csv
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .analyze_transport import arrhenius
from .summarize_diffusion import read_csv


def bounds(temperatures, intervals):
    """For fixed T the fitted slope is linear in log(D), so endpoints suffice."""
    if len(temperatures) != len(intervals) or not all(0 < lo <= hi for lo, hi in intervals):
        raise ValueError("One ordered positive interval per temperature required")
    slopes = [arrhenius(temperatures, ds)["Ea_eV"] for ds in product(*intervals)]
    return min(slopes), max(slopes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="?", default=Path("results/recheck/combined42"))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    root = args.root
    out = args.out or root
    reference = {int(row["temperature_K"]): row for row in
                 read_csv(root / "current/tables/benchmark_errors.csv")
                 if row["model"] == "chgnet" and row["reference_id"] == "qi_zig2"}
    rows = read_csv(out / "chg_temperature.csv")
    fig, ax = plt.subplots(figsize=(8.3, 4.2), layout="constrained")
    labels = []
    with (out / "chg_bounds.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("T_K seed_min_eV seed_max_eV read_min_eV read_max_eV intervals_overlap".split())
        for i, row in enumerate(rows):
            ts = list(map(int, row["T_K"].split("/")))
            missing = sorted(set(reference) - set(ts))
            labels.append(f"omit {missing[0]} K" if missing else "all five")
            pairs = [(float(reference[t]["reference_display_low_cm2_s"]),
                      float(reference[t]["reference_display_high_cm2_s"])) for t in ts]
            lo, hi = bounds(ts, pairs)
            a, b = float(row["seed_min_eV"]), float(row["seed_max_eV"])
            writer.writerow([row["T_K"], a, b, lo, hi, max(a, lo) <= min(b, hi)])
            for y, left, right, key, color, name in [
                (i-.12, a, b, "Ea_eV", "#036975", "CHGNet seed range"),
                (i+.12, lo, hi, "reference_eV", "#bd4d1b", "Qi digitization range"),
            ]:
                ax.hlines(y, left, right, lw=3, color=color)
                ax.scatter(float(row[key]), y, color=color, s=42, label=name if i == 0 else None)
    ax.set_yticks(np.arange(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Apparent activation energy (eV)")
    ax.grid(axis="x", alpha=.2)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=2, frameon=False)
    fig.savefig(out / "chg_bounds.svg")


if __name__ == "__main__":
    main()
