"""Single-model matched temperature sensitivity, separate from paired release."""
import argparse
import csv
from itertools import product
from pathlib import Path

from .analyze_transport import arrhenius
from .summarize_diffusion import read_csv


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="?", default=Path("results/recheck/combined42"))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    root = args.root
    out = args.out or root
    tables = root / "current/tables"
    rows = [r for r in read_csv(tables / "benchmark_errors.csv")
            if r["model"] == "chgnet" and r["reference_id"] == "qi_zig2"]
    rows.sort(key=lambda r: int(r["temperature_K"]))
    assert [int(r["temperature_K"]) for r in rows] == [500, 600, 700, 800, 900]
    seeds = read_csv(tables / "diffusion_results.csv")
    output = []
    for omit in [None, *rows]:
        group = [r for r in rows if r != omit]
        temps = [int(r["temperature_K"]) for r in group]
        values = [[float(r["D_cm2_s"]) for r in seeds if r["model"] == "chgnet"
                   and r["reference_id"] == "qi_zig2" and int(r["temperature_K"]) == t
                   and r["status"] == "released_per_seed"] for t in temps]
        assert min(map(len, values)) >= 2
        ea = arrhenius(temps, [float(r["D_geomean_cm2_s"]) for r in group])
        ref = arrhenius(temps, [float(r["reference_D_cm2_s"]) for r in group])
        candidates = [arrhenius(temps, ds)["Ea_eV"] for ds in product(*values)]
        output.append(["/".join(map(str, temps)), ea["Ea_eV"], ea["slope_standard_error_eV"],
                       ref["Ea_eV"], ref["slope_standard_error_eV"], min(candidates), max(candidates)])
    with (out / "chg_temperature.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("T_K Ea_eV SE_eV reference_eV reference_SE_eV seed_min_eV seed_max_eV".split())
        writer.writerows(output)


if __name__ == "__main__":
    main()
