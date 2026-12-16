"""Plot precomputed reference temperatures. The display ranges are not CIs."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(sys.argv[1])
with (root/"matched.csv").open() as source:
    rows = list(csv.DictReader(source))

fig, axes = plt.subplots(1, 2, figsize=(12, 7.3))
for ax, (key, title, source) in zip(axes, [
    ("qi_zig2", "LGPS · Zig_2", "Qi et al. · Fig. S3(c) · ±2 pixel bounds"),
    ("prx_li3ps4", "β-Li₃PS₄ · zero strain", "Žguns & Yildiz · Table S3 · block-error envelope"),
]):
    group = sorted([r for r in rows if r["reference"] == key], key=lambda r: -int(r["n"]))
    y = np.arange(len(group))
    def column(k):
        return np.array([float(r[k]) for r in group])
    center = column("Ea_eV")
    ax.axhspan(-0.5, 0.5, color="#e0f2ef")
    ax.axhline(5.5, color="#cbd5df", lw=1)
    ax.hlines(y + 0.18, column("envelope_min_eV"), column("envelope_max_eV"), color="#94a8ba", lw=2)
    ax.errorbar(center, y - 0.08, xerr=column("slope_SE_eV"), fmt="o", ms=4, color="#00635e", capsize=2)
    ax.set_yticks(y, [r["temps_K"].replace("/", " · ") for r in group], fontsize=9)
    ax.set_ylim(len(y)-0.45, -0.65)
    ax.set_xlabel("AIMD reference Eₐ (eV)")
    ax.set_title(title + "\n" + source, loc="left", fontsize=11, pad=14)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=0.18)
fig.subplots_adjust(left=.17, right=.98, bottom=.14, top=.82, wspace=.71)
fig.suptitle("Reference activation energy across candidate temperature sets (K)", fontsize=16, y=.97)
fig.text(.5,.035,"Teal: equal-temperature fit ± slope SE     |     Grey: independent endpoint extremes (not confidence limits)     |     Highlight: full campaign set",ha="center",fontsize=9)
fig.savefig(root/"reference_sets.svg")
fig.savefig(root/"reference_sets.png", dpi=150)
