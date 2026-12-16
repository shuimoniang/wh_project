"""Reconstruct initialization independently of checkpoint labels for each production run."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase.io import read
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary


def check(path):
    meta = json.loads(path.read_text())
    initial = read(path.parent / "chunk-000000500/trajectory.traj", index=0)
    reference = read(meta["structure"])
    MaxwellBoltzmannDistribution(reference, temperature_K=meta["temperature_K"],
                                 rng=np.random.default_rng(meta["seed"]))
    Stationary(reference)
    for attribute in ("numbers", "pbc", "cell", "positions"):
        np.testing.assert_allclose(getattr(initial, attribute), getattr(reference, attribute),
                                   atol=1e-9, rtol=0, err_msg=str(path))
    if not initial.has("momenta"):
        raise ValueError(path)
    diff = np.max(np.abs(initial.get_momenta() - reference.get_momenta()))
    if not np.isfinite(diff) or diff > 1e-9:
        raise ValueError((path, diff))
    return [meta.get("device", "cpu"), meta["seed"], initial.get_temperature(), diff]


if __name__ == "__main__":
    output = csv.writer(sys.stdout)
    output.writerow(["run_id", "device", "seed", "initial_temperature_K", "max_momentum_error_ase"])
    with open(sys.argv[1]) as source:
        for entry in csv.DictReader(source):
            if entry["stage"] == "production_candidate" and int(entry["checkpoint_steps"]) >= 500:
                output.writerow([entry["run_id"], *check(Path(entry["run_manifest"]))])
