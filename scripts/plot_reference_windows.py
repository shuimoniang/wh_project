import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description="Compare short-window MLIP slopes with disjoint AIMD windows")
    parser.add_argument("comparison", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", required=True)
    args = parser.parse_args()

    metadata = json.loads((args.comparison / "matched_transport.json").read_text())
    blocks = defaultdict(dict)
    with (args.comparison / "reference_windows.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            blocks[int(row["start_original_frame"])][row["component"]] = row
    keys = ("li_msd_A2", "li_parallel_c_msd_A2", "li_perpendicular_c_msd_A2")
    fits = [metadata["fits"][key]["model"] for key in keys]
    model_slope = fits[0]["slope_A2_per_ps"]
    model_ratio = fits[1]["candidate_D_cm2_per_s"] / fits[2]["candidate_D_cm2_per_s"]
    ordered = [blocks[index] for index in sorted(blocks)]
    total = np.array([float(block[keys[0]]["slope_A2_per_ps"]) for block in ordered])
    ratios = np.array([
        float(block[keys[1]]["candidate_D_cm2_per_s"]) / float(block[keys[2]]["candidate_D_cm2_per_s"])
        for block in ordered
    ])
    local = np.array([float(block[keys[0]]["log_slope"]) for block in ordered])
    valid = (local >= 0.8) & (local <= 1.2)
    observations = np.arange(1, len(ordered) + 1)
    figure, axes = plt.subplots(1, 2, figsize=(8.4, 3.8), layout="constrained")
    panels = (
        (total, model_slope, r"Li MSD slope ($\mathrm{\AA}^2$/ps)"),
        (ratios, model_ratio, r"Directional slope ratio $D_c/D_{\perp c}$"),
    )
    for axis, (values, prediction, ylabel) in zip(axes, panels):
        axis.scatter(observations[valid], values[valid], color="#2c6397", label="AIMD local slope 0.8–1.2", zorder=2)
        axis.scatter(observations[~valid], values[~valid], facecolor="none", edgecolor="#2c6397",
                     label="AIMD outside slope range", zorder=2)
        axis.axhline(prediction, color="#b0511b", linestyle="--", label=args.model)
        axis.set(xlabel="Disjoint AIMD window", ylabel=ylabel, xticks=observations)
        axis.grid(axis="y", alpha=0.2)
    axes[1].axhline(1, color="0.5", linewidth=1, linestyle=":")
    axes[0].legend(frameon=False, fontsize="small")
    temperature, duration = metadata["temperature_K"], metadata["sampled_duration_ps"]
    figure.suptitle(f"LGPS · {temperature:g} K · {duration:g} ps per window")
    figure.savefig(args.output, bbox_inches="tight")


if __name__ == "__main__":
    main()
