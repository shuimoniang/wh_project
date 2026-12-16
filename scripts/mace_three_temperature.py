"""Single-model descriptive fit of the frozen two-seed snapshot, never a paired release."""
import csv
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .analyze_transport import arrhenius, BOLTZMANN_EV_PER_K

base = Path("results/recheck/mace700")
with (base/"tables/benchmark_errors.csv").open() as stream:
    rows = [r for r in csv.DictReader(stream) if r["model"] == "mace" and r["reference_id"] == "qi_zig2"]
t = np.array([int(r["temperature_K"]) for r in rows])
np.testing.assert_array_equal(t, [600,700,800])
x = 1000/t
fig, ax = plt.subplots(figsize=(7.5,4.8), layout="constrained")
with (base/"descriptive_only.csv").open("w") as f:
    writer = csv.writer(f)
    writer.writerow("source T_K Ea_eV slope_SE_eV seed_min_eV seed_max_eV".split())
    for source, columns, color, label in [
        ("MACE", ["D_geomean_cm2_s","D_min_cm2_s","D_max_cm2_s"], "#096970","MACE · two-seed range"),
        ("Qi", ["reference_D_cm2_s","reference_display_low_cm2_s","reference_display_high_cm2_s"], "#b75321","Qi Fig. S3(c) · ±2 px")]:
        center,low,high = [np.array([float(r[c]) for r in rows]) for c in columns]
        fit = arrhenius(t,center)
        ea = fit["Ea_eV"]
        extrema = ["",""]
        if source == "MACE":
            combinations = [arrhenius(t, d)["Ea_eV"] for d in product(*zip(low, high))]
            extrema = [min(combinations), max(combinations)]
        writer.writerow([source,"600/700/800",ea,fit["slope_standard_error_eV"],*extrema])
        ax.errorbar(x,np.log(center),yerr=[np.log(center/low),np.log(high/center)],fmt="o",
                    capsize=5,color=color,label=f"{label}  ({ea:.3f} eV)")
        ax.plot(x, np.log(center).mean()-ea*(x-x.mean())/(1000*BOLTZMANN_EV_PER_K), color=color)
ax.set(xlabel="1000 / T (K⁻¹)", ylabel="ln[D / (cm² s⁻¹)]",xticks=x,
       xticklabels=[f"{v:.3f}\n{temp} K" for v,temp in zip(x,t)])
ax.set_title("LGPS Zig_2  ·  descriptive fit, 100 ps per seed",loc="left")
ax.grid(alpha=.18)
ax.legend(frameon=False)
fig.savefig(base/"descriptive_only.svg")
