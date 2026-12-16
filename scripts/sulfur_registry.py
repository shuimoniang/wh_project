"""Distance to nearest initial sulfur site, independent of sulfur labels."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from ase.geometry import find_mic

from .production_local import sample


def distances(frame, ref):
    np.testing.assert_array_equal(frame.numbers, ref.numbers)
    np.testing.assert_allclose(frame.cell.array, ref.cell.array)
    framework = ref.numbers != 3
    sulfur = ref.numbers == 16
    drift = np.average((frame.positions - ref.positions)[framework], axis=0,
                       weights=ref.get_masses()[framework])
    delta = frame.positions[sulfur, None] - drift - ref.positions[sulfur]
    _, lengths = find_mic(delta.reshape(-1, 3), ref.cell, pbc=True)
    return lengths.reshape(delta.shape[:2]).min(axis=1)


def sulfur_pairs(frame):
    sites = frame[frame.numbers == 16]
    pairs = sites.get_all_distances(mic=True)
    return np.sort(pairs[np.triu_indices(len(sites), 1)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    out = parser.parse_args().out
    root = Path("results/recheck/batch34")
    with (root / "tables/diffusion_results.csv").open() as f:
        rows = list(csv.DictReader(f))
    output = []
    for row in rows:
        if (not row["qc"] or row["reference_id"] != "qi_zig2"
                or int(row["temperature_K"]) not in (600, 700, 800)):
            continue
        qc = json.loads(Path(row["qc"]).read_text())
        run = Path(qc["run"])
        assert qc["total_steps"] == 110000
        ref = sample(run, 0)
        np.testing.assert_allclose(distances(ref, ref), 0, atol=1e-9)
        frames = [sample(run, step) for step in range(11000, 110001, 1000)]
        values = np.array([distances(frame, ref) for frame in frames])
        pairs = sulfur_pairs(ref)
        changes = [np.mean(np.abs(sulfur_pairs(frame) - pairs)) for frame in frames]
        diag = qc["structure_diagnostic"]
        output.append([row["model"], row["temperature_K"], row["seed"],
                       diag["median_framework_coherent_ratio"],
                       diag["max_persistent_shell_change_ps"],
                       np.median(values), np.median(values[:50]), np.median(values[50:]),
                       np.quantile(values, .9), np.median(changes)])
    with ((out or root.parent) / "sulfur_registry34.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("model T_K seed order shell_ps median_A early_A late_A p90_A pair_W1_A".split())
        writer.writerows(output)


if __name__ == "__main__":
    main()
