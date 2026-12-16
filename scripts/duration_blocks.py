"""Nested-duration block sensitivity for completed extension runs only."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions
from .check_diffusion_blocks import block_diagnostics
from .extension_review import validate_parent


def metrics(blocks):
    values = [b["D_candidate_cm2_s"] for b in blocks]
    slopes = [b["log_slope"] for b in blocks]
    if None in values or None in slopes or min(values) <= 0:
        return None, None, None, "missing"
    spread = max(abs(np.asarray(values) / np.median(values) - 1))
    reasons = []
    if spread > .30:
        reasons.append("spread")
    if min(slopes) < .8 or max(slopes) > 1.2:
        reasons.append("alpha")
    return spread, min(slopes), max(slopes), "+".join(reasons) or "pass"


def series(path, baseline):
    qc = json.loads(path.read_text())
    run = Path(qc["run"])
    meta = json.loads((run/"run.json").read_text())
    parent, _ = validate_parent(run, meta, meta["model"], meta["temperature_K"], meta["seed"])
    original = json.loads((baseline/run.name/"production_qc.json").read_text())
    if (Path(original["run"]) != parent or qc["total_steps"] != 210000
            or original["total_steps"] != 110000 or path.parent.name != run.name):
        raise ValueError(path)
    atoms, positions = read_positions(run, "continuous", 21001)
    for duration in range(100, 201, 25):
        blocks, status = block_diagnostics(atoms, positions[:1001+duration*100], 1000, .01, 5, 10)
        stats = metrics(blocks)
        if (stats[-1] == "pass") != (status == "passes_within_trajectory_diagnostic"):
            raise ValueError(status)
        for endpoint, record in [(100, original), (200, qc)]:
            if duration == endpoint and status != record["block_status"]:
                raise ValueError((run, duration))
        yield [run.name, duration, *stats]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("run_id duration_ps max_relative_deviation alpha_min alpha_max result".split())
    seen = set()
    for path in map(Path, sys.argv[2:]):
        if path.parent.name in seen:
            raise ValueError(path)
        seen.add(path.parent.name)
        writer.writerows(series(path, Path(sys.argv[1])))
        sys.stdout.flush()
