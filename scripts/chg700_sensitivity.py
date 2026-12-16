"""Recompute the paired 600–800 K slope under three 700 K lag conventions."""
import csv
from itertools import product
from math import isclose
from pathlib import Path
from statistics import geometric_mean

from .analyze_transport import arrhenius


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    root = Path("results/recheck/chg700-long")
    tables = root / "snapshot/tables"
    segments = [r for r in read(root / "segments.csv") if r["segment"] == "combined"]
    assert sorted(r["seed"] for r in segments) == ["1729", "2718", "3141"]
    rows = [r for r in read(tables / "diffusion_results.csv")
            if r["model"] == "chgnet" and r["reference_id"] == "qi_zig2"
            and r["status"] == "released_per_seed"]
    temps = (600, 700, 800)
    samples = {t: [float(r["D_cm2_s"]) for r in rows if int(r["temperature_K"]) == t]
               for t in temps}
    assert [len(samples[t]) for t in temps] == [3, 3, 2]
    original, = [r for r in read(tables / "activation_energy.csv") if r["model"] == "chgnet"]
    output = []
    for key in ("scaled_D_cm2_s", "fixed_D_cm2_s", "no_crossing_fixed_D_cm2_s"):
        values = [float(r[key]) for r in segments]
        ratio = max(values) / min(values)
        assert ratio <= 1.5
        groups = samples[600], values, samples[800]
        center = arrhenius(temps, list(map(geometric_mean, groups)))["Ea_eV"]
        slopes = [arrhenius(temps, d)["Ea_eV"] for d in product(*groups)]
        if key == "scaled_D_cm2_s":
            assert isclose(center, float(original["Ea_eV"]), rel_tol=1e-10)
        output.append([key, geometric_mean(values), ratio, center, min(slopes), max(slopes)])
    with (root / "window_sensitivity.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("window D700_cm2_s seed_ratio Ea_eV min_Ea_eV max_Ea_eV".split())
        writer.writerows(output)


if __name__ == "__main__":
    main()
