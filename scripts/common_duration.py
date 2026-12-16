"""Conditional sensitivity for released LGPS seeds, never used for release."""
import csv
import json
from itertools import product
from pathlib import Path
import sys

import numpy as np

from .advance_batch import read_csv
from .analyze_transport import framework_center_displacement, mean_msd, read_positions, window_fit


def common_fit(path):
    qc = json.loads(path.read_text())
    run = Path(qc["run"])
    meta = json.loads((run/"run.json").read_text())
    if (meta["stride"], meta["step_fs"], qc["equilibration_steps"]) != (10, 1, 10000):
        raise ValueError(run)
    atoms, pos = read_positions(run, meta["coordinate_mode"], qc["total_steps"]//10 + 1)
    pos = pos[1000:11001]
    if len(pos) != 10001:
        raise ValueError(run)
    li = atoms.numbers == 3
    drift = framework_center_displacement(pos, li, atoms.get_masses())
    msd = mean_msd(pos[:, li] - drift[:, None])
    fit = window_fit(np.arange(len(msd))/100, msd, 10, 25, 3)
    return fit["candidate_D_cm2_per_s"], fit["log_slope"]


def main(root):
    writer = csv.writer(sys.stdout)
    writer.writerow(["T_K", "chg_seed", "mace_seed", "released_ratio", "prefix_ratio",
                     "chg_prefix_D", "mace_prefix_D", "chg_alpha", "mace_alpha"])
    rows = read_csv(root/"tables/diffusion_results.csv")
    for temp in ("700", "800"):
        groups = {"chgnet": [], "mace": []}
        for row in rows:
            if (row["reference_id"] == "qi_zig2" and row["temperature_K"] == temp
                    and row["status"] == "released_per_seed" and row["model"] in groups):
                d, alpha = common_fit(Path(row["qc"]))
                groups[row["model"]].append((row["seed"], float(row["D_cm2_s"]), d, alpha))
        if min(map(len, groups.values())) < 2:
            raise ValueError(temp)
        for a, b in product(groups["chgnet"], groups["mace"]):
            writer.writerow([temp, a[0], b[0], a[1]/b[1], a[2]/b[2], a[2], b[2], a[3], b[3]])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
