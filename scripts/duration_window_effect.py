"""Separate duration and lag-window changes for all reviewed 100/200 ps branches."""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from .advance_batch import index, read_csv, write_csv
from .extension_review import validate_parent


def decompose(a, b, c, d):
    """Rows are durations and columns are windows. Average both paths in log D."""
    if not all(math.isfinite(x) and x > 0 for x in (a, b, c, d)):
        raise ValueError("Positive diffusion candidates required")
    duration = math.sqrt((c/a)*(d/b))
    window = math.sqrt((b/a)*(d/c))
    return duration, window, (d/c)/(b/a)


def fits(row, steps):
    path = Path(row["qc"])
    qc = json.loads(path.read_text())
    root = Path(qc["run"])
    if root.name != row["run_id"] or qc["total_steps"] != steps or qc["equilibration_steps"] != 10000:
        raise ValueError(path)
    time, origins, msd = np.loadtxt(path.with_name("msd.csv"), delimiter=",", skiprows=1,
                                    usecols=(0, 1, 2), unpack=True)
    count = (steps-10000)//10 + 1
    np.testing.assert_allclose(time, np.arange(count)/100, atol=1e-10, rtol=0)
    np.testing.assert_array_equal(origins, np.arange(count, 0, -1))
    estimates = []
    for lo, hi in ((10, 25), (20, 50)):
        use = (time >= lo) & (time <= hi)
        estimates.append(np.polyfit(time[use], msd[use], 1)[0]*1e-4/6)
    np.testing.assert_allclose(estimates[int(steps == 210000)], qc["candidate_D_cm2_s"], rtol=1e-9, atol=0)
    return root, estimates


def compare(base, current):
    initial = index(read_csv(base/"tables/diffusion_results.csv"))
    latest = index(read_csv(current/"tables/diffusion_results.csv"))
    inventory = index(r for r in read_csv(current/"inventory.csv") if r["stage"] == "production_candidate")
    if set(initial) != set(latest) or set(initial) != set(inventory):
        raise ValueError("Mismatched cohorts")
    for key, item in inventory.items():
        if item["target_total_steps"] != "210000":
            continue
        first, (a, b) = fits(initial[key], 110000)
        last, (c, d) = fits(latest[key], 210000)
        meta = json.loads((last/"run.json").read_text())
        parent, _ = validate_parent(last, meta, item["model"], int(item["temperature_K"]), int(item["seed"]))
        if parent != first:
            raise ValueError(key)
        duration, window, interaction = decompose(a, b, c, d)
        yield dict(run_id=key, baseline=initial[key]["status"], extended=latest[key]["status"],
                   D100_10_25=a, D100_20_50=b, D200_10_25=c, D200_20_50=d,
                   duration_factor=duration, window_factor=window, interaction_ratio=interaction,
                   protocol_ratio=d/a)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = list(compare(args.baseline, args.current))
    write_csv(args.output, list(rows[0]), rows)
