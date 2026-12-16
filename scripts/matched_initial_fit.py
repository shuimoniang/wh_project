"""Audit matched initial momenta and fit complete seed panels only."""
import argparse
from pathlib import Path
from statistics import geometric_mean

import numpy as np
from ase.io import read

from .advance_batch import index
from .analyze_transport import arrhenius
from .audit_initial_states import check
from .summarize_diffusion import read_csv, write_csv


def panel(values, temperatures):
    complete = sorted(set.intersection(*(set(values[t]) for t in temperatures)))
    if len(temperatures) < 3 or len(complete) < 2:
        raise ValueError("Need three temperatures and two complete seed series")
    for seeds in [[s] for s in complete] + [complete]:
        d = [geometric_mean(values[t][s] for s in seeds) for t in temperatures]
        fit = arrhenius(temperatures, d)
        yield dict(seeds="/".join(seeds), temperatures="/".join(map(str, temperatures)),
                   Ea_eV=fit["Ea_eV"], slope_SE_eV=fit["slope_standard_error_eV"])


def audit(root):
    temperatures = [500, 600, 700, 800, 900]
    inventory = index(r for r in read_csv(root/"inventory.csv") if r["stage"] == "production_candidate")
    results = index(read_csv(root/"tables/diffusion_results.csv"))
    values = {t: {} for t in temperatures}
    vectors = {}
    diagnostics = []
    for temp in temperatures:
        for seed in ("1729", "2718", "3141"):
            key = f"qi_zig2_{temp}K_chgnet_{seed}"
            entry = inventory[key]
            path = Path(entry["run_manifest"])
            _, actual, _, error = check(path)
            if (str(actual), entry["temperature_K"], path.parent.name) != (seed, str(temp), key):
                raise ValueError(key)
            frame = read(path.parent/"chunk-000000500/trajectory.traj", index=0)
            vector = frame.get_momenta().ravel()/np.sqrt(temp)
            first = vectors.setdefault(seed, vector)
            np.testing.assert_allclose(vector, first, atol=1e-10, rtol=0)
            record = results[key]
            if record["status"] == "released_per_seed":
                values[temp][seed] = float(record["D_cm2_s"])
            diagnostics.append(dict(run_id=key, status=record["status"], reconstruction_error=error,
                                    scaled_difference=np.max(np.abs(vector-first))))
    if np.linalg.matrix_rank(list(vectors.values())) != len(vectors):
        raise ValueError("Degenerate initial momentum set")
    return diagnostics, list(panel(values, temperatures))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    diagnostics, fits = audit(args.root)
    for file, records in (("initial.csv", diagnostics), ("matched.csv", fits)):
        write_csv(args.out/file, list(records[0]), records)
