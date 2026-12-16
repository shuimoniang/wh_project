"""Independent arithmetic check using the standard library and per-seed D."""
import csv
import math
from pathlib import Path
from statistics import geometric_mean, linear_regression

ROOT = Path("results/recheck/chg700-long")
TABLES = ROOT / "snapshot/tables"
TEMPS = (600, 700, 800)


def read(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f))


def barrier(values):
    slope = linear_regression([1/t for t in TEMPS], list(map(math.log, values))).slope
    return -8.617333262145e-5 * slope


def main():
    ref = {int(float(r["temperature_K"])): float(r["D_cm2_s"]) for r in
           read("results/reference/arrhenius/published_diffusion.csv")
           if r["reference"] == "qi_zig2" and r["reference_grade"] == "B"}
    target = barrier([ref[t] for t in TEMPS])
    raw = read(ROOT / "direction.csv")
    errors = read(TABLES / "benchmark_errors.csv")
    output = []
    for model in ("mace", "chgnet"):
        ds = []
        for t in TEMPS:
            group = [r for r in raw if r["model"] == model and int(r["T_K"]) == t]
            assert len({r["seed"] for r in group}) == len(group) >= 2
            d = geometric_mean([(float(r["Dc_cm2_s"]) + 2*float(r["Dperp_cm2_s"]))/3 for r in group])
            ds.append(d)
            row, = [r for r in errors if r["model"] == model and int(r["temperature_K"]) == t]
            assert row["reference_id"] == "qi_zig2" and row["reference_grade"] == "B"
            assert math.isclose(d/ref[t]-1, float(row["relative_error"]), rel_tol=1e-9)
        fit, = [r for r in read(TABLES / "activation_energy.csv") if r["model"] == model]
        assert fit["temperature_K"] == "600/700/800"
        ea = barrier(ds)
        for key, value in (("Ea_eV", ea), ("reference_Ea_eV", target), ("signed_Ea_error_eV", ea-target)):
            assert math.isclose(value, float(fit[key]), abs_tol=1e-8)
        output.append([model, *ds, ea, target, ea-target])
    with (ROOT / "error_check.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("model D600 D700 D800 Ea_eV reference_eV signed_error_eV".split())
        writer.writerows(output)


if __name__ == "__main__":
    main()
