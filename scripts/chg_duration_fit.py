"""Fit equal-duration LGPS prefixes with membership frozen to the released CHGNet groups."""
import argparse
import csv
import json
from math import isclose, log
from pathlib import Path
from statistics import geometric_mean, linear_regression

from .advance_batch import ROOT, read_csv
from .seed_sensitivity import estimate


def fit(groups):
    if sorted(groups) != [500, 600, 700, 800, 900] or min(map(len, groups.values())) < 2:
        raise ValueError("Five complete groups required")
    means = [geometric_mean(groups[t]) for t in sorted(groups)]
    slope = linear_regression([1/t for t in sorted(groups)], [log(d) for d in means]).slope
    return [-8.617333262e-5*slope, *means]


def compute(number, cache=None, output_dir=None):
    root = ROOT/f"combined{number}"
    tables = root/"current/tables"
    errors = [r for r in read_csv(tables/"benchmark_errors.csv")
              if r["reference_id"] == "qi_zig2" and r["model"] == "chgnet"]
    expected = {(int(r["temperature_K"]), seed) for r in errors for seed in r["seeds"].split("/")}
    groups = {name: {} for name in ("protocol", "first100", "first90")}
    rows = []
    for row in read_csv(tables/"diffusion_results.csv"):
        if (row["reference_id"] != "qi_zig2" or row["model"] != "chgnet"
                or row["status"] != "released_per_seed"):
            continue
        t, name = int(row["temperature_K"]), row["run_id"]
        expected.remove((t, row["seed"]))
        qc = ROOT/f"batch{number}"/"qc"/name/"production_qc.json"
        entry = json.loads(qc.read_text())
        path = cache/(name+".json") if cache else None
        obs = json.loads(path.read_text()) if path and path.is_file() else estimate(qc)
        if obs["id"] != name or not isclose(obs["candidate_100_cm2_s"], entry["candidate_D_cm2_s"], rel_tol=1e-8):
            raise ValueError(name)
        values = [float(row["D_cm2_s"]), obs["candidate_100_cm2_s"], obs["candidate_90_cm2_s"]]
        for group, d in zip(groups.values(), values):
            group.setdefault(t, []).append(d)
        rows.append([name, *values, obs["log_slope_100"], obs["log_slope_90"]])
    if expected:
        raise ValueError(expected)
    output = []
    for label, group in groups.items():
        result = fit(group)
        output.append([label, *result, *(max(group[t])/min(group[t]) for t in sorted(group))])
    reference = read_csv(root/"chg_temperature.csv")[0]
    if not isclose(float(reference["Ea_eV"]), output[0][1], abs_tol=1e-12):
        raise ValueError("Independent slope disagrees")
    for filename, header, data in [
        ("chg_prefixes.csv", "run protocol_D prefix100_D prefix90_D alpha100 alpha90", rows),
        ("chg_duration.csv", "duration Ea_eV D500 D600 D700 D800 D900 ratio500 ratio600 ratio700 ratio800 ratio900", output),
    ]:
        with ((output_dir or root)/filename).open("x", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header.split())
            writer.writerows(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("number", type=int)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    compute(args.number, args.cache, args.output)
