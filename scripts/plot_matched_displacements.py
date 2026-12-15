import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def observations(directory):
    return np.genfromtxt(directory / "matched_displacements.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Compare pooled displacement distributions and per-ion MSD in matched windows")
    parser.add_argument("output", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--series", action="append", nargs=2, required=True, metavar=("LABEL", "DIRECTORY"))
    args = parser.parse_args()
    samples = []
    common = None
    reference = None
    for label, name in args.series:
        directory = Path(name)
        data = observations(directory)
        metadata = json.loads((directory / "matched_transport.json").read_text())
        condition = tuple(metadata[key] for key in ("aimd", "temperature_K", "aimd_skip_ps", "model_skip_ps", "sampled_duration_ps"))
        reference_data = data[data["dataset"] == "aimd"]
        if common is None:
            common, reference = condition, reference_data
            samples.append(("AIMD", reference))
        elif common != condition or not np.array_equal(reference, reference_data):
            raise ValueError(f"{label} does not use the same AIMD sample and observation window")
        samples.append((label, data[data["dataset"] == "model"]))

    figure, (distribution, ions) = plt.subplots(1, 2, figsize=(9.2, 3.7), layout="constrained")
    distribution.set(xlabel="Li displacement (Å)", ylabel="Cumulative fraction", title="All ions and time origins")
    ions.set(xlabel="Li ion rank", ylabel=r"Per-ion MSD ($\mathrm{\AA}^2$)", title="Each ion averaged over time origins")
    summary = []
    lags = np.unique(reference["lag_ps"])
    if len(lags) != 1:
        raise ValueError("Provide one matched lag per comparison figure")
    for label, data in samples:
        distances = np.sort(data["displacement_A"])
        atoms = np.unique(data["atom_index"])
        per_ion = np.sort([np.mean(data["displacement_A"][data["atom_index"] == atom] ** 2) for atom in atoms])
        top = max(1, len(atoms) // 4)
        median, q90 = np.quantile(distances, [0.5, 0.9])
        total = per_ion.sum()
        trimmed = np.mean(per_ion[:-top]) if len(per_ion) > top else ""
        top_fraction = per_ion[-top:].sum() / total if total > 0 else ""
        plot, = distribution.step(distances, np.arange(1, len(distances) + 1) / len(distances), where="post", label=label)
        ions.plot(np.arange(1, len(per_ion) + 1), per_ion, marker=".", color=plot.get_color())
        summary.append([label, len(atoms), len(np.unique(data["time_origin_index"])), lags[0],
                        median, q90, np.mean(distances >= 3), np.mean(per_ion), trimmed, top_fraction])
    for axis in (distribution, ions):
        axis.grid(alpha=0.2)
    distribution.legend(frameon=False, fontsize="small")
    figure.suptitle(f"LGPS · {common[1]:g} K · {common[4]:g} ps observation · {lags[0]:g} ps delay")
    figure.savefig(args.output, bbox_inches="tight")
    with args.summary.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["series", "lithium_ions", "time_origins", "lag_ps", "median_A", "q90_A", "fraction_at_least_3A",
                         "mean_msd_A2", "mean_msd_without_highest_quarter_of_ions_A2", "fraction_msd_from_highest_quarter"])
        writer.writerows(summary)


if __name__ == "__main__":
    main()
