"""Compare common LGPS temperatures with frozen membership and equal-duration prefixes."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from .advance_batch import read_csv, ROOT
from .analyze_transport import window_fit
from .direct_msd_check import verify


def matched(rows, errors):
    groups = {}
    for r in errors:
        if r["reference_id"] == "qi_zig2" and r["model"] in ("mace", "chgnet"):
            key = (r["temperature_K"], r["model"])
            seeds = r["seeds"].split("/")
            if key in groups or len(set(seeds)) != len(seeds) or len(seeds) < 2:
                raise ValueError(key)
            groups[key] = set(seeds)
    temps = sorted({t for t, _ in groups if all((t, m) in groups for m in ("mace", "chgnet"))}, key=int)
    if not temps:
        raise ValueError("No shared temperature")
    for t in temps:
        for model in ("mace", "chgnet"):
            members = [r for r in rows if r["temperature_K"] == t and r["model"] == model
                       and r["reference_id"] == "qi_zig2" and r["status"] == "released_per_seed"]
            seeds = {r["seed"] for r in members}
            if len(members) != len(seeds) or seeds != groups[t, model]:
                raise ValueError((t, model))
            yield from members


def fit(qc, low, high):
    series = np.genfromtxt(qc.with_name("msd.csv"), delimiter=",", names=True)
    curves = [series[key] for key in ("li_msd_A2", "li_parallel_c_msd_A2", "li_perpendicular_c_msd_A2")]
    fits = [window_fit(series["lag_ps"], y, low, high, d) for y, d in zip(curves, [3, 1, 2])]
    total, dc, dp = [f["candidate_D_cm2_per_s"] for f in fits]
    np.testing.assert_allclose(total, (dc + 2*dp)/3, rtol=1e-9, atol=0)
    return [total, dc, dp, dc/dp, fits[1]["log_slope"], fits[2]["log_slope"]]


def analyze(number, out):
    current = ROOT/f"combined{number}"/"current/tables"
    baseline = ROOT/f"batch{number}"/"qc"
    rows = list(matched(read_csv(current/"diffusion_results.csv"), read_csv(current/"benchmark_errors.csv")))
    out.mkdir(parents=True, exist_ok=False)
    diagnostics, data = [], []
    for r in rows:
        name = r["run_id"]
        full = Path(r["qc"])
        prefix = baseline/name/"production_qc.json"
        record = json.loads(full.read_text())
        original = json.loads(prefix.read_text())
        if original["total_steps"] != 110000:
            raise ValueError(name)
        length = (record["total_steps"]-10000)//1000
        if length == 200:
            lineage = json.loads((Path(record["run"])/"run.json").read_text())["lineage"]
            if lineage.get("parent", lineage.get("cpu_directory")) != original["run"]:
                raise ValueError("Mismatched prefix")
        if length not in (100, 200) or full.parent.name != name:
            raise ValueError(name)
        diagnostics.extend([length, *point] for point in verify(full))
        modes = [("protocol", full, length, length/10, length/4), ("first100", prefix, 100, 10, 25)]
        if length == 200:
            diagnostics.extend([100, *point] for point in verify(prefix))
            modes.append(("fixed", full, 200, 10, 25))
        elif json.loads(prefix.read_text())["run"] != json.loads(full.read_text())["run"]:
            raise ValueError(name)
        for label, path, duration, low, high in modes:
            values = fit(path, low, high)
            if label == "protocol":
                np.testing.assert_allclose(values[0], float(r["D_cm2_s"]), rtol=1e-9, atol=0)
            data.append([name, r["temperature_K"], r["model"], r["seed"], label, duration, low, high, *values])
    for filename, header, records in [
        ("direct.csv", "production_ps run lag_ps origins total_A2 parallel_A2 perpendicular_A2 max_error_A2 max_frame_fraction", diagnostics),
        ("direction.csv", "run T_K model seed mode ps low high D Dc Dperp ratio alpha_c alpha_perp", data)]:
        with (out/filename).open("x", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header.split())
            writer.writerows(records)
    print(len(rows), len(diagnostics), max(r[-2] for r in diagnostics), max(r[-1] for r in diagnostics))
    fig, axes = plt.subplots(1, 2, sharex=True, sharey=True, figsize=(8, 4), layout="constrained")
    groups = list(dict.fromkeys((r[1], r[2]) for r in data))
    for ax, mode in zip(axes, ("first100", "protocol")):
        ax.axvline(1, color="gray", ls="--", zorder=0)
        for i, group in enumerate(groups):
            color = "#2469ac" if group[1] == "mace" else "#147d65"
            for r in data:
                if tuple(r[1:3]) == group and r[4] == mode:
                    valid = all(.8 <= alpha <= 1.2 for alpha in r[-2:])
                    ax.scatter(r[-3], i + {"1729": -.17, "2718": 0, "3141": .17}[r[3]],
                               color=color, marker="o" if valid else "x", s=40)
        ax.set_title("First 100 ps" if mode == "first100" else "Protocol duration")
        ax.set_xlabel("D along c / D perpendicular")
        ax.set_yticks(range(len(groups)), [f"{m.upper()}  {t} K" for t, m in groups])
    axes[0].invert_yaxis()
    fig.suptitle("LGPS    /    × directional exponent outside 0.8–1.2")
    fig.savefig(out/"direction.svg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("number", type=int)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    analyze(args.number, args.out)
