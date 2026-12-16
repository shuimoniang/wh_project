"""Within-window spatial association of PS4 reorientation and Li motion."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation
from scipy.stats import spearmanr

from .check_framework import sulfur_shells
from .production_local import sample
from .tetrahedral_motion import bond_vectors


def local_pairs(closest, d2, retained, angles):
    counts = np.bincount(closest, minlength=len(angles))
    sums = np.bincount(closest, weights=d2, minlength=len(angles))
    valid = retained & (counts > 0)
    return angles[valid], sums[valid] / counts[valid]


def windows(qc):
    record = json.loads(qc.read_text())
    path = Path(record["run"])
    meta = json.loads((path/"run.json").read_text())
    if (not path.name.startswith("beta_li3ps4_") or path.name != qc.parent.name
            or (meta["coordinate_mode"], meta["step_fs"], meta["stride"],
                record["total_steps"], record["equilibration_steps"]) != ("continuous", 1, 10, 110000, 10000)):
        raise ValueError(path)
    frames = [sample(path, step) for step in range(10000, 110001, 1000)]
    first = frames[0]
    li, p, s = (np.flatnonzero(first.numbers == z) for z in (3, 15, 16))
    if tuple(map(len, (li, p, s))) != (48, 16, 64):
        raise ValueError(path)
    for f in frames:
        if not (np.array_equal(first.numbers, f.numbers) and f.pbc.all() and np.allclose(first.cell, f.cell)):
            raise ValueError(path)
    shells = np.stack([np.sort(s[sulfur_shells(f)[0]], axis=1) for f in frames])
    framework = first.numbers != 3
    for start in range(0, 100, 10):
        a, b = frames[start], frames[start+10]
        keep = (shells[start:start+11] == shells[start]).all(axis=(0, 2))
        closest = a.get_all_distances(mic=True)[np.ix_(li, p)].argmin(axis=1)
        delta = b.positions - a.positions
        drift = np.average(delta[framework], axis=0, weights=a.get_masses()[framework])
        d2 = ((delta[li] - drift)**2).sum(axis=1)
        units = []
        for frame in (a, b):
            v, r = bond_vectors(frame, p, shells[start])
            units.append(v/r[..., None])
        angles = np.full(len(p), np.nan)
        for i in np.flatnonzero(keep):
            angles[i] = np.degrees(Rotation.align_vectors(units[1][i], units[0][i])[0].magnitude())
        x, y = local_pairs(closest, d2, keep, angles)
        rho = spearmanr(x, y)[0] if len(x) >= 5 and np.ptp(x) and np.ptp(y) else None
        yield [path.name, record["structure_diagnostic"]["structural_risk_flag"], start,
               keep.sum(), len(x), np.median(x) if len(x) else None, d2.mean(), rho]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("run risk production_start_ps retained occupied median_angle_deg Li_MSD_A2 rho".split())
    seen = set()
    for path in map(Path, sys.argv[1:]):
        if path.parent.name in seen:
            raise ValueError(path)
        seen.add(path.parent.name)
        writer.writerows(windows(path))
        sys.stdout.flush()
