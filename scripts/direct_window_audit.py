"""Independent all-origin, all-lag direct sums for each released production fit."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import geometric_mean

import numpy as np
from ase.data import atomic_masses
from ase.io import ulm


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def reconstruct(root, end):
    meta = json.loads((root / "run.json").read_text())
    if (meta["coordinate_mode"], meta["step_fs"], meta["stride"], meta["chunk"]) != ("continuous", 1, 10, 500):
        raise ValueError(root)
    chunks = []
    for step in range(10000, end + 1, 500):
        with ulm.open(root / f"chunk-{step:09d}/trajectory.traj") as traj:
            if step == 10000:
                numbers = traj[0].numbers
                cell = np.array(traj[0].cell)
            if len(traj) != 50 or not np.array_equal(numbers, traj[0].numbers):
                raise ValueError((root, step))
            chunks.extend(traj[i].positions for i in range(49 if step == 10000 else 0, 50))
    xyz = np.array(chunks)
    if len(xyz) != (end - 10000) // 10 + 1 or np.max(np.abs(np.diff(xyz, axis=0) @ np.linalg.inv(cell))) >= .5:
        raise ValueError(root)
    li = numbers == 3
    center = np.average(xyz[:, ~li], axis=1, weights=atomic_masses[numbers[~li]])
    return np.ascontiguousarray(xyz[:, li] - center[:, None, :])


def direct(x, shifts):
    work = np.empty_like(x)
    for lag in shifts:
        delta = work[lag:]
        np.subtract(x[lag:], x[:-lag], out=delta)
        yield np.vdot(delta, delta) / (len(delta) * x.shape[1])


def audit(row):
    path = Path(row["qc"])
    qc = json.loads(path.read_text())
    end = qc["total_steps"]
    root = Path(qc["run"])
    if root.name != row["run_id"] or end not in (110000, 210000) or qc["equilibration_steps"] != 10000:
        raise ValueError(root)
    x = reconstruct(root, end)
    n = len(x) - 1
    shifts = np.arange(n // 10, n // 4 + 1)
    times = shifts / 100
    values = np.fromiter(direct(x, shifts), dtype=float)
    table = np.loadtxt(path.with_name("msd.csv"), delimiter=",", skiprows=1, usecols=(0, 1, 2))
    np.testing.assert_allclose(table[shifts, 0], times, rtol=0, atol=1e-12)
    np.testing.assert_array_equal(table[shifts, 1], len(x) - shifts)
    diff = np.max(np.abs(table[shifts, 2] - values))
    np.testing.assert_allclose(table[shifts, 2], values, rtol=1e-10, atol=1e-10)
    centered = times - times.mean()
    d = centered @ (values - values.mean()) / (centered @ centered) / 6 * 1e-4
    np.testing.assert_allclose(d, float(row["D_cm2_s"]), rtol=1e-10, atol=0)
    return [row["run_id"], len(shifts), diff, d, abs(d - float(row["D_cm2_s"]))]


def main(base, out):
    rows = read(base / "tables/diffusion_results.csv")
    if len({r["run_id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate run")
    groups = defaultdict(dict)
    out.mkdir(exist_ok=False)
    with (out / "seeds.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow("id lag_count max_msd_error_A2 direct_D_cm2_s abs_D_diff_cm2_s".split())
        for row in rows:
            if row["status"] != "released_per_seed":
                continue
            result = audit(row)
            key = row["reference_id"], row["model"], row["temperature_K"]
            if row["seed"] in groups[key]:
                raise ValueError(key)
            groups[key][row["seed"]] = result[3]
            writer.writerow(result)
            f.flush()
            print(result[0], flush=True)
    refs = read(Path("results/reference/arrhenius/published_diffusion.csv"))
    errors = read(base / "tables/benchmark_errors.csv")
    checked = []
    for key, seeds in groups.items():
        if len(seeds) < 2:
            continue
        record, = [r for r in errors if (r["reference_id"], r["model"], r["temperature_K"]) == key]
        ref, = [r for r in refs if r["reference"] == key[0] and float(r["temperature_K"]) == float(key[2])]
        if sorted(seeds) != sorted(record["seeds"].split("/")) or ref["reference_grade"] != record["reference_grade"]:
            raise ValueError(key)
        d = geometric_mean(seeds.values())
        target = float(ref["D_cm2_s"])
        actual = [d, target, abs(d-target), d/target-1, abs(math.log10(d/target))]
        fields = "D_geomean_cm2_s reference_D_cm2_s absolute_error_cm2_s relative_error log10_error".split()
        np.testing.assert_allclose(actual, [float(record[k]) for k in fields], rtol=1e-10, atol=1e-15)
        checked.append([*key, *actual])
    if len(checked) != len(errors) or not checked:
        raise ValueError("Incomplete group comparison")
    with (out / "groups.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow(["reference_id", "model", "temperature_K", *fields])
        writer.writerows(checked)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    main(args.base, args.out)
