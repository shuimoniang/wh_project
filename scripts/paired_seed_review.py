"""Check repeated initial states and distinguish matched seed from pooled fits."""
import csv
from pathlib import Path
from statistics import geometric_mean

import numpy as np
from ase.io import read

from .analyze_transport import arrhenius

ROOT = Path("results/recheck/chg700-long")
TEMPS = (600, 700, 800)


def load(path):
    with (ROOT / path).open() as stream:
        return list(csv.DictReader(stream))


def main():
    initial = {r["run_id"]: r for r in load("initial.csv")}
    manifest = {r["run_id"]: Path(r["run_manifest"]).parent for r in load("snapshot/inventory.csv")
                if r["stage"] == "production_candidate"}
    momenta = {}
    eligible = {}
    counts = {}
    for r in load("snapshot/tables/diffusion_results.csv"):
        t = int(r["temperature_K"])
        if r["reference_id"] != "qi_zig2" or t not in TEMPS or not r["qc"]:
            continue
        key, model, seed = r["run_id"], r["model"], int(r["seed"])
        assert int(initial[key]["seed"]) == seed and float(initial[key]["max_momentum_error_ase"]) <= 1e-9
        frame = read(manifest[key] / "chunk-000000500/trajectory.traj", index=0)
        vector = frame.get_momenta() / np.sqrt(t)
        np.testing.assert_allclose(momenta.setdefault(seed, vector), vector, atol=1e-10, rtol=0)
        group = counts.setdefault((model, t), set())
        assert seed not in group
        group.add(seed)
        if r["status"] == "released_per_seed":
            eligible.setdefault((model, t), {})[seed] = float(r["D_cm2_s"])
    assert len(counts) == 9 and min(map(len, counts.values())) >= 2
    assert len(momenta) == 3 and np.linalg.matrix_rank([m.flatten() for m in momenta.values()]) == 3
    output = []
    for model in ("mace", "chgnet"):
        groups = [eligible[model, t] for t in TEMPS]
        assert min(map(len, groups)) >= 2
        for seed in sorted(set.intersection(*(set(g) for g in groups))):
            ds = [g[seed] for g in groups]
            output.append([model, str(seed), *ds, arrhenius(TEMPS, ds)["Ea_eV"]])
    segments = load("segments.csv")
    for label in ("cpu", "cuda", "combined"):
        rows = [r for r in segments if r["segment"] == label]
        assert sorted(int(r["seed"]) for r in rows) == sorted(momenta)
        ds = [geometric_mean(eligible["chgnet", t].values()) for t in TEMPS]
        ds[1] = geometric_mean(float(r["scaled_D_cm2_s"]) for r in rows)
        output.append(["chgnet", label + "_diagnostic", *ds, arrhenius(TEMPS, ds)["Ea_eV"]])
    with (ROOT / "seed_duration.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "subset", "D600", "D700", "D800", "Ea_eV"])
        w.writerows(output)


if __name__ == "__main__":
    main()
