import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


MODELS = {"mace": ("MACE-MP-0", "#2469ac"), "chgnet": ("CHGNet", "#147d65"), "m3gnet": ("M3GNet", "#ad4d22")}
MATERIALS = {"qi_zig2": "Zig_2 LGPS", "prx_li3ps4": "β-Li₃PS₄"}


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def interval(rows, center, low, high):
    values = np.array([float(row[center]) for row in rows])
    bounds = np.array([[float(row[key]) for row in rows] for key in (low, high)])
    return values, np.array([values - bounds[0], bounds[1] - values])


def plot_group(cohort, errors, reference, activation, output):
    figure, axes = plt.subplots(2, 2, figsize=(9.7, 7.1), layout="constrained")
    dt, arrhenius, error_axis, ea_axis = axes.flat
    diffusivity = r"Li tracer $D$ ($\mathrm{cm}^2$/s)"
    dt.set(xlabel="Temperature (K)", ylabel=diffusivity, yscale="log", title="Temperature dependence")
    arrhenius.set(xlabel=r"$1000/T$ ($\mathrm{K}^{-1}$)", ylabel=diffusivity, yscale="log", title="Arrhenius comparison")
    error_axis.set(xlabel="Temperature (K)", ylabel="Signed relative D error (%)", title="Matched AIMD deviation")
    ea_axis.set(xlabel=r"$E_a$ deviation (eV)", title="Matched-temperature activation energies")

    reference = sorted(reference, key=lambda row: float(row["temperature_K"]))
    temperatures = np.array([float(row["temperature_K"]) for row in reference])
    values, limits = interval(reference, "D_cm2_s", "display_low", "display_high")
    grades = "/".join(sorted({row["reference_grade"] for row in reference}))
    for axis, x in ((dt, temperatures), (arrhenius, 1000 / temperatures)):
        axis.errorbar(x, values, yerr=limits, fmt="s", color="0.27", capsize=3, label=f"AIMD grade {grades}")

    data = {}
    for model, (label, color) in MODELS.items():
        rows = sorted((row for row in errors if row["model"] == model), key=lambda row: int(row["temperature_K"]))
        if not rows:
            continue
        temperatures = np.array([int(row["temperature_K"]) for row in rows])
        values, limits = interval(rows, "D_geomean_cm2_s", "D_min_cm2_s", "D_max_cm2_s")
        data[model] = dict(zip(temperatures, values))
        for axis, x in ((dt, temperatures), (arrhenius, 1000 / temperatures)):
            axis.errorbar(x, values, yerr=limits, fmt="o", color=color, capsize=3, label=label)
        error_axis.scatter(temperatures, [float(row["relative_error"]) * 100 for row in rows], color=color)
    error_axis.axhline(0, linewidth=1, color="0.5")

    plotted = set()
    reference_values = {int(float(row["temperature_K"])): float(row["D_cm2_s"]) for row in reference}
    for index, row in enumerate(activation):
        model = row["model"]
        temperature_label = row["temperature_K"]
        temperature = np.array([int(value) for value in temperature_label.split("/")])
        x = 1000 / temperature
        label, color = MODELS[model]
        for provider, values, line_color in ((model, data[model], color), ("aimd", reference_values, "0.25")):
            key = provider, temperature_label
            if key in plotted:
                continue
            plotted.add(key)
            slope, intercept = np.polyfit(x, np.log([values[int(temp)] for temp in temperature]), 1)
            arrhenius.plot(x, np.exp(intercept + slope * x), "--", color=line_color, alpha=0.65)
        offset = float(row["signed_Ea_error_eV"])
        ref_ea = float(row["reference_Ea_eV"])
        extremes = [float(row[key]) - ref_ea for key in ("seed_combination_Ea_min_eV", "seed_combination_Ea_max_eV")]
        ea_axis.plot(extremes, [index, index], color=color, linewidth=1.5)
        ea_axis.scatter(offset, index, color=color, zorder=3)
        labels = "/".join(MODELS[name][0] for name in row["comparison_pair"].split("/"))
        ea_axis.text(0.02, index - 0.22, f"{label} · {labels} · {temperature_label} K",
                     transform=ea_axis.get_yaxis_transform(), fontsize=8)
    ea_axis.axvline(0, linewidth=1, color="0.5")
    ea_axis.set_yticks([])
    if activation:
        ea_axis.set_ylim(-0.5, len(activation) - 0.4)
    else:
        ea_axis.text(0.5, 0.5, "Awaiting matched activation energies", transform=ea_axis.transAxes, ha="center")
    dt.legend(frameon=False, fontsize="small")
    for axis in axes.flat:
        axis.grid(alpha=0.18)
    figure.suptitle(MATERIALS[cohort])
    figure.savefig(output, bbox_inches="tight")
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description="Plot released repeated trajectories against matching AIMD only")
    parser.add_argument("production_tables", type=Path)
    parser.add_argument("published_reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    errors = read_rows(args.production_tables / "benchmark_errors.csv")
    if not errors:
        print("No released repeated production trajectories with matched AIMD; no comparison figure generated")
        return
    reference = read_rows(args.published_reference)
    activation = read_rows(args.production_tables / "activation_energy.csv")
    args.output.mkdir(parents=True, exist_ok=True)
    for cohort in sorted({row["reference_id"] for row in errors}):
        plot_group(
            cohort, [row for row in errors if row["reference_id"] == cohort],
            [row for row in reference if row["reference"] == cohort and row["reference_grade"] in {"A", "B"}],
            [row for row in activation if row["reference_id"] == cohort], args.output / f"{cohort}_transport_benchmark.svg",
        )


if __name__ == "__main__":
    main()
