import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import linregress

from .analyze_transport import BOLTZMANN_EV_PER_K


def main():
    parser = argparse.ArgumentParser(description="Reproduce the two independent published-reference Arrhenius curves")
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    qi = np.genfromtxt(args.data / "qi_zig2_digitization.csv", delimiter=",", names=True)
    beta = np.genfromtxt(args.data / "zguns_beta_li3ps4_unstrained.csv", delimiter=",", names=True)
    qi_log10 = -4 - 2 * (qi["marker_y_px"] - 785) / (968 - 785)
    beta_temperatures = np.unique(beta["temperature_K"])
    beta_blocks = [beta[beta["temperature_K"] == temperature] for temperature in beta_temperatures]
    beta_samples = [block["D_tr_A2_per_ps"] * 1e-4 for block in beta_blocks]
    relative_errors = [block["D_tr_relative_error"] for block in beta_blocks]
    beta_means = np.array([np.mean(sample) for sample in beta_samples])
    qe = 4 / (968 - 785)
    cohorts = (
        ("qi_zig2", "LGPS Zig_2 · Qi et al.", qi["temperature_K"], 10**qi_log10,
         10**(qi_log10 - qe), 10**(qi_log10 + qe), np.full(len(qi), np.nan), "±2 px digitization"),
        ("prx_li3ps4", "β-Li₃PS₄ · Žguns and Yildiz", beta_temperatures, beta_means,
         np.array([min(sample * (1 - error)) for sample, error in zip(beta_samples, relative_errors)]),
         np.array([max(sample * (1 + error)) for sample, error in zip(beta_samples, relative_errors)]),
         [len(sample) for sample in beta_samples], "replicate block-error envelope"),
    )
    beta_details = {
        float(temperature): (float(min(sample)), float(max(sample)),
                             int(min(block["trajectory_ps"])), int(max(block["trajectory_ps"])))
        for temperature, sample, block in zip(beta_temperatures, beta_samples, beta_blocks)
    }
    args.output.mkdir(parents=True, exist_ok=False)
    figure, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    with (args.output / "activation_energy.csv").open("x") as energy_file, (
        args.output / "published_diffusion.csv"
    ).open("x") as diffusion_file:
        energies = csv.writer(energy_file)
        diffusion = csv.writer(diffusion_file)
        energies.writerow(["reference", "T_min_K", "T_max_K", "temperature_points", "Ea_eV", "slope_SE_eV"])
        diffusion.writerow(["reference", "temperature_K", "D_cm2_s", "display_low", "display_high", "replicates", "display_interval", "reference_grade",
                            "replicate_D_min_cm2_s", "replicate_D_max_cm2_s", "trajectory_min_ps", "trajectory_max_ps"])
        for axis, dataset in zip(axes, cohorts):
            identifier, title, temperature, values, low, high, replicates, interval = dataset
            inverse = 1000 / temperature
            fit = linregress(inverse, np.log(values))
            factor = 1000 * BOLTZMANN_EV_PER_K
            energies.writerow([identifier, min(temperature), max(temperature), len(temperature), -factor * fit.slope, factor * fit.stderr])
            for temp, value, lower, upper, count in zip(temperature, values, low, high, replicates):
                details = beta_details[float(temp)] if identifier == "prx_li3ps4" else ("", "", "", "")
                diffusion.writerow([identifier, temp, value, lower, upper, count if np.isfinite(count) else "", interval, "B", *details])
            axis.errorbar(inverse, values, yerr=[values - low, high - values], fmt="o", capsize=3, label=interval)
            axis.plot(inverse, np.exp(fit.intercept + fit.slope * inverse), label=f"$E_a$ = {-factor * fit.slope:.3f} eV")
            axis.set(title=title, xlabel=r"$1000/T$ (K$^{-1}$)", ylabel=r"$D_\mathrm{Li}$ (cm$^2$/s)", yscale="log")
            axis.legend(frameon=False, fontsize="small")
            axis.grid(alpha=0.2)
    figure.savefig(args.output / "published_arrhenius.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
