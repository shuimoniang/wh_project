"""Rebuild the descriptive fits for the frozen first report."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from scripts.analyze_transport import arrhenius


def main():
    root = Path("results/recheck/batch34")
    with (root / "tables/benchmark_errors.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True, layout="constrained")
    for ax, model in zip(axes, ["mace", "chgnet"]):
        group = sorted((r for r in rows if r["model"] == model), key=lambda r: int(r["temperature_K"]))

        def values(key):
            return np.array([float(r[key]) for r in group])

        t = values("temperature_K")
        assert len(set(t)) == len(t) == 3
        x = 1000 / t
        for key, label, color in [
            ("D_geomean_cm2_s", model.upper(), "#006c78"),
            ("reference_D_cm2_s", "Qi AIMD", "#bf501d"),
        ]:
            d = values(key)
            fit = arrhenius(t, d)
            print(label, t, fit)
            y = np.log(d)
            ax.scatter(x, y, color=color, label=f"{label}   {fit['Ea_eV']:.3f} eV")
            ax.plot(x, np.polyval(np.polyfit(x, y, 1), x), color=color, lw=1.3)
            if key.startswith("D_"):
                ax.vlines(x, np.log(values("D_min_cm2_s")), np.log(values("D_max_cm2_s")), color=color)
        ax.legend(frameon=False)
        ax.set_xlabel("1000 K / T")
        ax.set_title(" / ".join(map(str, t.astype(int))) + " K")
        ax.grid(alpha=0.18)
    axes[0].set_ylabel("ln[D / (cm² s⁻¹)]")
    fig.savefig(root / "descriptive.svg")


if __name__ == "__main__":
    main()
