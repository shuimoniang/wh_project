"""Compare strict cross-boundary exclusions at actual and control cuts of MACE 700 K."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from .analyze_transport import framework_center_displacement, mean_msd, read_positions
from .extension_review import validate_parent
from .validate_campaign import verified_prefix


def within_segments(xyz, cuts, max_lag):
    if not cuts or list(cuts) != sorted(set(cuts)) or cuts[0] <= 0 or cuts[-1] >= len(xyz)-1:
        raise ValueError("Cuts must be distinct ordered interior frames")
    lag = np.arange(max_lag+1)
    numerator = np.zeros_like(lag, dtype=float)
    counts = np.zeros_like(lag)
    for left, right in zip([0, *cuts], [*cuts, len(xyz)-1]):
        part = xyz[left:right+1]
        n = min(len(part), len(lag))
        weights = len(part)-lag[:n]
        numerator[:n] += mean_msd(part)[:n]*weights
        counts[:n] += weights
    counts[0] = len(xyz)
    if not counts.all():
        raise ValueError("Insufficient time origins")
    return numerator/counts, counts


def analyze():
    name = "qi_zig2_700K_mace_1729"
    run = Path("results/extensions")/name
    meta = json.loads((run/"run.json").read_text())
    parent, _ = validate_parent(run, meta, "mace", 700, 1729)
    lineage = json.loads((parent/"run.json").read_text())["lineage"]
    boundary = lineage["cpu_end_step"]
    verified_prefix(parent, Path(lineage["cpu_directory"]), boundary)
    qc = Path("results/mace700_extension_qc")/name
    record = json.loads((qc/"production_qc.json").read_text())
    if (Path(record["run"]) != run or record["total_steps"] != 210000
            or record["equilibration_steps"] != 10000 or boundary != 105500):
        raise ValueError(name)
    migration = (boundary-10000)//10
    restart = (meta["lineage"]["parent_end_step"]-10000)//10
    frame, pos = read_positions(run, "continuous", 21001)
    pos = pos[1000:]
    li = frame.numbers == 3
    xyz = pos[:, li] - framework_center_displacement(pos, li, frame.get_masses())[:, None]
    full = np.loadtxt(qc/"msd.csv", delimiter=",", skiprows=1)[:, 2]
    cuts = [("migration", [migration]), ("extension", [restart]), ("both", [migration, restart])]
    cuts.extend(("control", [i*100]) for i in range(60, 141, 5) if i != 100)
    for label, edges in cuts:
        within, counts = within_segments(xyz, edges, 5000)
        for lag in (1000, 2000, 2500, 5000):
            i = np.arange(len(xyz)-lag)
            keep = np.ones(len(i), dtype=bool)
            for edge in edges:
                keep &= ~((i < edge) & (i+lag > edge))
            d2 = ((xyz[lag:] - xyz[:-lag])**2).sum(axis=-1)
            if keep.sum() != counts[lag]:
                raise ValueError("Mismatch in time origins")
            np.testing.assert_allclose([d2.mean(), d2[keep].mean()], [full[lag], within[lag]], rtol=1e-9)
        for low, high in [(10, 25), (20, 50)]:
            idx = np.arange(low*100, high*100+1)
            d, reduced = np.polyfit(idx/100, np.column_stack([full[idx], within[idx]]), 1)[0]*1e-4/6
            yield [label, "/".join(str(c/100) for c in edges), low, high, d, reduced,
                   100*(reduced/d-1), counts[idx[0]], counts[idx[-1]]]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("cut production_ps low_ps high_ps D_all D_retained change_pct origins_low origins_high".split())
    writer.writerows(analyze())
