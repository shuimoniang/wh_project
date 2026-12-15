import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


PRELIMINARY = (
    ("zig2_BO_NVT_1cpu", "VASP BO-AIMD"),
    ("qi_zig2_700K_mace_1729_rust", "MACE-MP-0 (Rust/XLA)"),
    ("qi_zig2_700K_chgnet_1729", "CHGNet"),
    ("qi_zig2_700K_m3gnet_1729", "M3GNet"),
)
MATCHED = (
    ("zig2_700K_matched_vasp", "VASP BO-AIMD"),
    ("zig2_700K_matched_mace", "MACE-MP-0 (Rust/XLA)"),
    ("zig2_700K_matched_chgnet", "CHGNet"),
    ("zig2_700K_matched_m3gnet", "M3GNet"),
)


def main():
    parser = argparse.ArgumentParser(description="Plot measured single-core BO-AIMD and MLIP costs and speed ratios")
    parser.add_argument("runtime_csv", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--matched", action="store_true", help="Require all three dedicated same-core retests")
    args = parser.parse_args()
    with args.runtime_csv.open(newline="") as stream:
        runs = {row["id"]: row for row in csv.DictReader(stream)}
    series = MATCHED if args.matched else PRELIMINARY
    unavailable = [identifier for identifier, _ in series if identifier not in runs]
    if unavailable:
        parser.error("Missing measured timings: " + ", ".join(unavailable))
    rows = [runs[identifier] for identifier, _ in series]
    if any((row["atoms"], row["cpu_count"]) != ("50", "1") for row in rows):
        raise ValueError("Expected single-core timing of the 50-atom Zig_2 cell")

    labels = [f"{label} · {float(row['step_fs']):g} fs" for (_, label), row in zip(series, rows)]
    indices = np.arange(len(rows))[::-1]
    figure, axes = plt.subplots(1, 2, figsize=(9.3, 3.5), sharey=True, layout="constrained")
    for axis, unit, scale_steps, ratio_key in (
        (axes[0], "Wall time per step (s)", False, "BO_AIMD_speed_ratio_per_step"),
        (axes[1], "Wall time per physical ps (s)", True, "BO_AIMD_speed_ratio_per_ps"),
    ):
        for index, row in zip(indices, rows):
            factor = 1000 / float(row["step_fs"]) if scale_steps else 1
            low, value, high = (
                float(row[key]) * factor for key in ("q25_s_per_step", "median_s_per_step", "q75_s_per_step")
            )
            axis.errorbar(value, index, xerr=[[value - low], [high - value]], fmt="o",
                          color="#22598b" if index == indices[0] else "#b45924", capsize=3)
            ratio = row[ratio_key]
            if ratio:
                axis.annotate(f"{float(ratio):.1f}×", (high, index), xytext=(7, 0), textcoords="offset points", va="center")
        axis.set(xscale="log", xlabel=unit)
        axis.grid(axis="x", alpha=0.22)
    axes[0].set_yticks(indices, labels)
    axes[0].set_ylim(-0.45, 3.55)
    boundary = "matched same-core NVT retests" if args.matched else "conditional NVT timing comparison"
    figure.suptitle(f"50-atom Zig_2 LGPS · 700 K · {boundary}")
    axes[1].set_title("Points: median   Whiskers: IQR", fontsize=9, loc="right")
    figure.savefig(args.output, bbox_inches="tight")


if __name__ == "__main__":
    main()
