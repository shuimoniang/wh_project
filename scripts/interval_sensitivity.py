"""Exclude displacement pairs touching flagged intervals, without stitching trajectories."""
import csv
import sys
from pathlib import Path

import numpy as np

from .analyze_transport import framework_center_displacement, mean_msd, read_positions


def retained_msd(xyz, valid, max_lag):
    if len(valid) != len(xyz) or not 0 < max_lag < len(xyz):
        raise ValueError("Invalid interval length")
    edges = np.diff(np.r_[0, np.asarray(valid, dtype=int), 0])
    total = np.zeros(max_lag+1)
    count = np.zeros_like(total)
    for i, j in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
        length = min(j-i, max_lag+1)
        weights = j-i-np.arange(length)
        total[:length] += mean_msd(xyz[i:j])[:length] * weights
        count[:length] += weights
    if not count[-1]:
        raise ValueError("No contiguous segment covers maximum lag")
    return total/count, count


def main(seed, out):
    name = f"qi_zig2_800K_chgnet_{seed}"
    with (out/f"windows{seed}.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    time = np.arange(20001)/100+10
    valid = np.ones(len(time), dtype=bool)
    if len(rows) != 20:
        raise ValueError("Incomplete windows")
    for i, row in enumerate(rows):
        start, end = float(row["start_ps"]), float(row["end_ps"])
        if (row["id"], start, end) != (name, 10+10*i, 20+10*i) or row["risk"] not in ("True", "False"):
            raise ValueError(row)
        if row["risk"] == "True":
            valid[(time >= start) & (time <= end)] = False
    frame, pos = read_positions(Path("results/extensions")/name, "continuous", 21001)
    li = frame.numbers == 3
    pos = pos[1000:]
    xyz = pos[:, li] - framework_center_displacement(pos, li, frame.get_masses())[:, None]
    full = mean_msd(xyz)
    msd = np.loadtxt(Path("results/chg800_extension_qc")/name/"msd.csv", delimiter=",", skiprows=1)
    np.testing.assert_allclose(full[:5001], msd[:5001, 2], atol=1e-8)
    reduced, count = retained_msd(xyz, valid, 5000)
    with (out/f"interval{seed}.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("seed low_ps high_ps all_D retained_D change_pct n_low n_high".split())
        for a, b in [(10,25), (20,50)]:
            idx = np.arange(a*100,b*100+1)
            d, r = np.polyfit(idx/100, np.column_stack((full[idx], reduced[idx])), 1)[0]*1e-4/6
            writer.writerow([seed, a, b, d, r, (r/d-1)*100, count[idx[0]], count[idx[-1]]])


if __name__ == "__main__":
    main(int(sys.argv[1]), Path(sys.argv[2]))
