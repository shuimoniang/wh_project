"""Duration diagnostics only. No approval of transport values or extra replicates."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from .analyze_transport import framework_center_displacement, mean_msd, read_positions, window_fit


def estimate(path):
    qc = json.loads(path.read_text())
    run = Path(qc["run"])
    manifest = json.loads((run / "run.json").read_text())
    if (manifest["stride"], manifest["step_fs"], qc["equilibration_steps"], qc["total_steps"]) != (10, 1, 10000, 110000):
        raise ValueError(path)
    atoms, positions = read_positions(run, manifest["coordinate_mode"], 11001)
    positions = positions[1000:]
    li = atoms.numbers == 3
    drift = framework_center_displacement(positions, li, atoms.get_masses())
    corrected = positions[:, li] - drift[:, None]
    result = {"id": path.parent.name, "risk": qc["structure_diagnostic"]["structural_risk_flag"],
              "numeric": qc["status"]}
    for duration in (90, 100):
        msd = mean_msd(corrected[:duration * 100 + 1])
        lag = np.arange(len(msd)) / 100
        fit = window_fit(lag, msd, 10, 25, 3)
        result[f"candidate_{duration}_cm2_s"] = fit["candidate_D_cm2_per_s"] if fit else None
        result[f"log_slope_{duration}"] = fit["log_slope"] if fit else None
    expected = qc["candidate_D_cm2_s"]
    if expected is not None:
        np.testing.assert_allclose(result["candidate_100_cm2_s"], expected, rtol=1e-8, atol=0)
    elif result["candidate_100_cm2_s"] is not None:
        raise ValueError(path)
    return result


def ratios(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["id"].rsplit("_", 1)[0]].append(row)
    for key, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        values = []
        for duration in (90, 100):
            d = [row[f"candidate_{duration}_cm2_s"] for row in members]
            values.append(max(d)/min(d) if all(x and x > 0 for x in d) else None)
        yield [key, len(members), any(row["risk"] for row in members), *values,
               (values[0] > 1.5) != (values[1] > 1.5) if all(values) else None]


if __name__ == "__main__":
    output = Path(sys.argv[2])
    output.mkdir()
    rows = []
    with (output/"individual.csv").open("x") as f:
        for path in sorted(Path(sys.argv[1]).glob("*/production_qc.json")):
            row = estimate(path)
            if not rows:
                writer = csv.DictWriter(f, fieldnames=list(row))
                writer.writeheader()
            rows.append(row)
            writer.writerow(row)
            f.flush()
    with (output/"groups.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow(["condition", "n", "risk", "ratio_90", "ratio_100", "crosses_1.5"])
        writer.writerows(ratios(rows))
