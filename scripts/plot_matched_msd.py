import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description="Plot equal-duration AIMD and MLIP MSD")
    parser.add_argument("comparison", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--extra-model", action="append", nargs=2, default=[], metavar=("LABEL", "DIRECTORY"))
    args = parser.parse_args()
    data = np.genfromtxt(args.comparison / "matched_msd.csv", delimiter=",", names=True)
    metadata = json.loads((args.comparison / "matched_transport.json").read_text())
    fit = metadata["fits"]["li_msd_A2"]["aimd"]
    included = data["lag_ps"] <= metadata["sampled_duration_ps"] / 2
    lag = data["lag_ps"][included]

    figure, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharex=True, layout="constrained")
    for axis in axes:
        axis.set(xlabel="Lag (ps)", ylabel=r"MSD ($\mathrm{\AA}^2$)")
        axis.grid(alpha=0.2)
        if fit:
            axis.axvspan(*fit["lag_ps"], color="0.9", zorder=0)
    series = [("aimd", "AIMD", "#1b5791", data), ("model", args.model, "#b15012", data)]
    colors = iter(["#5b418b", "#087659", "#555555"])
    for label, directory in args.extra_model:
        alternate = np.genfromtxt(Path(directory) / "matched_msd.csv", delimiter=",", names=True)
        for name in ("lag_ps", "time_origins", *[key for key in data.dtype.names if key.startswith("aimd_")]):
            if not np.array_equal(alternate[name], data[name]):
                raise ValueError(f"{label} does not have the same matched AIMD window")
        series.append(("model", label, next(colors), alternate))
    for prefix, label, color, curve in series:
        axes[0].plot(lag, curve[f"{prefix}_li_msd_A2"][included], label=label, color=color)
        axes[0].plot(lag, curve[f"{prefix}_framework_msd_A2"][included], linestyle=":", color=color)
        axes[1].plot(lag, curve[f"{prefix}_li_parallel_c_msd_A2"][included], label=f"{label} along c", color=color)
        axes[1].plot(
            lag, curve[f"{prefix}_li_perpendicular_c_msd_A2"][included], label=f"{label} perpendicular",
            linestyle="--", color=color,
        )
    axes[0].set_title("Li total and framework (dotted)")
    axes[1].set_title("Li directional components")
    for axis in axes:
        axis.legend(frameon=False, fontsize="small")
    temperature = metadata["temperature_K"]
    duration = metadata["sampled_duration_ps"]
    figure.suptitle(f"LGPS · {temperature:g} K · {duration:g} ps matched sample")
    figure.savefig(args.output, bbox_inches="tight")


if __name__ == "__main__":
    main()
