import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description="Compare the tetrahedral motion measured in matched Zig_2 runs")
    parser.add_argument("output", type=Path)
    parser.add_argument("--series", action="append", nargs=2, required=True, metavar=("LABEL", "CSV"))
    parser.add_argument("--frame-fs", type=float, required=True)
    args = parser.parse_args()
    figure, axes = plt.subplots(2, 2, figsize=(9.4, 5.3), sharex=True, layout="constrained")
    metrics = (("rotation_deg", "Fitted rotation (°)"), ("angular_rmsd_deg", "Internal angle RMSD (°)"))
    for label, source in args.series:
        grouped = defaultdict(list)
        with open(source, newline="") as stream:
            for row in csv.DictReader(stream):
                grouped[row["element"], int(row["frame"])].append(row)
        for column, element in enumerate(("P", "Ge")):
            indices = sorted(frame for species, frame in grouped if species == element)
            times = np.array(indices) * args.frame_fs / 1000
            for row, (metric, _) in enumerate(metrics):
                medians = []
                for index in indices:
                    observed = [float(item[metric]) for item in grouped[element, index] if item[metric]]
                    medians.append(np.median(observed) if observed else np.nan)
                axes[row, column].plot(times, medians, label=label, linewidth=1, alpha=0.85)
    for column, title in enumerate(("PS₄", "GeS₄")):
        axes[0, column].set_title(title)
        axes[-1, column].set_xlabel("Time (ps)")
    for row, (_, label) in enumerate(metrics):
        axes[row, 0].set_ylabel(label)
        for axis in axes[row]:
            axis.axvspan(0, 10, color="0.93", zorder=0)
            axis.grid(alpha=0.18)
    axes[0, 1].legend(frameon=False, loc="upper left", fontsize="small")
    figure.suptitle("Zig_2 LGPS · 700 K")
    figure.savefig(args.output, bbox_inches="tight")


if __name__ == "__main__":
    main()
