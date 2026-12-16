"""Precompute matched-temperature AIMD references and separate method sensitivity."""
import csv
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

from .analyze_transport import BOLTZMANN_EV_PER_K as KB, arrhenius


def bounds(temperatures, low, high):
    """Exact extrema of the unweighted log-linear slope over the display box."""
    x = 1.0 / np.asarray(temperatures, float)
    dx = x - x.mean()
    if len(np.unique(x)) < 3 or np.any(np.asarray(low) <= 0) or np.any(np.asarray(high) < low):
        raise ValueError("Invalid temperature set or diffusion bounds")
    c = -KB * dx / (dx @ dx)
    a, b = c * np.log(low), c * np.log(high)
    return np.minimum(a, b).sum(), np.maximum(a, b).sum()


def reference_sets(campaign, reference):
    for cohort in campaign["production_cohorts"].values():
        name = cohort["reference"]
        rows = [r for r in reference if r["reference"] == name and r["reference_grade"] in ("A", "B")]
        by_temp = {float(r["temperature_K"]): r for r in rows}
        planned = sorted(cohort["temperature_K"])
        if len(by_temp) != len(rows) or not set(planned) <= by_temp.keys():
            raise ValueError(name)
        for n in range(3, len(planned) + 1):
            for temps in combinations(planned, n):
                def column(field):
                    return np.array([float(by_temp[t][field]) for t in temps])
                d = column("D_cm2_s")
                fit = arrhenius(temps, d)
                lo, hi = bounds(temps, column("display_low"), column("display_high"))
                if not lo <= fit["Ea_eV"] <= hi:
                    raise ValueError("Central fit outside envelope")
                yield [name, "/".join(map(str, temps)), n, fit["Ea_eV"],
                       fit["slope_standard_error_eV"], lo, hi, by_temp[temps[0]]["display_interval"]]


def beta_methods(table):
    for limit in (648, 598):
        t, _, _, _, _, d, err = table[table[:, 0] <= limit].T
        for mode in ("temperature_mean", "individual", "relative_error_weighted"):
            x = np.unique(t) if mode == "temperature_mean" else t
            y = np.array([d[t == temp].mean() for temp in x]) if mode == "temperature_mean" else d
            weight = 1 / err if mode == "relative_error_weighted" else None
            coeff, cov = np.polyfit(1 / x, np.log(y * 1e-8), 1, w=weight, cov=True)
            yield [limit, mode, len(x), -KB * coeff[0], KB * np.sqrt(cov[0, 0]), coeff[1] / np.log(10)]


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir()
    campaign = json.loads(Path("configs/campaign_gpu.json").read_text())
    with open("results/reference/arrhenius/published_diffusion.csv") as source:
        rows = list(reference_sets(campaign, list(csv.DictReader(source))))
    with (out/"matched.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow("reference temps_K n Ea_eV slope_SE_eV envelope_min_eV envelope_max_eV envelope_type".split())
        writer.writerows(rows)
    table = np.loadtxt("data/zguns_beta_li3ps4_unstrained.csv", delimiter=",", skiprows=1)
    with (out/"beta_methods.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow("upper_K mode n Ea_eV slope_SE_eV log10_prefactor_m2_s".split())
        writer.writerows(beta_methods(table))
