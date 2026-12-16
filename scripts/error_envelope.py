"""Compare eligible seeds to the reported reference endpoints, without fitting."""
import csv
import math
import sys
from itertools import combinations
from pathlib import Path
from statistics import geometric_mean


def bounds(group, rows):
    values = {}
    for row in rows:
        if row["status"] != "released_per_seed":
            continue
        seed = row["seed"]
        d = float(row["D_cm2_s"])
        if seed in values or not (math.isfinite(d) and d > 0):
            raise ValueError(seed)
        values[seed] = d
    if len(values) < 2 or sorted(values) != sorted(group["seeds"].split("/")):
        raise ValueError("Eligible seed mismatch")
    low, center, high = (float(group[k]) for k in
                         ("reference_display_low_cm2_s", "reference_D_cm2_s",
                          "reference_display_high_cm2_s"))
    if not 0 < low <= center <= high < math.inf:
        raise ValueError("Reference endpoints")
    mean = geometric_mean(values.values())
    for field, check in [("D_geomean_cm2_s", mean), ("D_min_cm2_s", min(values.values())),
                         ("D_max_cm2_s", max(values.values())), ("relative_error", mean/center-1)]:
        if not math.isclose(float(group[field]), check, rel_tol=1e-10, abs_tol=1e-15):
            raise ValueError(field)
    pairs = [geometric_mean(pair) for pair in combinations(values.values(), 2)]
    return dict(seeds=group["seeds"], pair_count=len(pairs), central=mean/center,
                pair_low=min(pairs)/high, pair_high=max(pairs)/low,
                single_low=min(values.values())/high, single_high=max(values.values())/low,
                reference_range=group["reference_display_interval"])


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def main(root, out):
    keys = ("reference_id", "model", "temperature_K")
    rows = read(root/"diffusion_results.csv")
    results = []
    seen = set()
    for group in read(root/"benchmark_errors.csv"):
        key = tuple(group[k] for k in keys)
        if key in seen:
            raise ValueError(key)
        seen.add(key)
        selected = [r for r in rows if tuple(r[k] for k in keys) == key]
        results.append({**dict(zip(keys, key)), **bounds(group, selected)})
    if not results:
        raise ValueError("Empty benchmark")
    with out.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
