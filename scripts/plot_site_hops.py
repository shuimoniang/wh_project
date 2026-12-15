import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description="Plot capture fractions at the published LGPS lithium sites")
    parser.add_argument("comparisons", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    panels = (
        ("3.99 ps shared samples", ("aimd_3p99ps", "mace_3p99ps", "chgnet_3p99ps", "m3gnet_3p99ps"),
         ("AIMD", "MACE-MP-0", "CHGNet", "M3GNet")),
        ("9.99 ps shared samples", ("aimd_9p99ps", "m3gnet_1729_9p99ps", "m3gnet_2718_9p99ps"),
         ("AIMD", "M3GNet 1729", "M3GNet 2718")),
    )
    figure, axes = plt.subplots(1, 2, figsize=(9, 3.7), sharey=True, layout="constrained")
    figure.suptitle("LGPS · 650 K · Li proximity to published AIMD sites")
    for axis, (title, runs, labels) in zip(axes, panels):
        for run, label in zip(runs, labels):
            summary = json.loads((args.comparisons / run / "site_hops.json").read_text())
            checks = sorted(summary["checks"], key=lambda row: row["capture_radius_A"])
            axis.plot(
                [row["capture_radius_A"] for row in checks],
                [row["assignment_coverage"] * 100 for row in checks],
                "o-", label=label,
            )
        axis.set(title=title, xlabel="Capture radius (Å)", xticks=[0.7, 0.8, 1.0], ylim=(0, 100))
        axis.grid(alpha=0.2)
        axis.legend(frameon=False)
    axes[0].set_ylabel("Li samples assigned to a site (%)")
    figure.savefig(args.output, bbox_inches="tight")


if __name__ == "__main__":
    main()
