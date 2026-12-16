"""Reconstruct beta reference values from the zero-strain table and check matched cells."""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np
from ase.io import read

from .run_pilot import sha256
from .summarize_diffusion import read_csv


def reference(rows):
    values = [float(r["D_tr_A2_per_ps"])*1e-4 for r in rows]
    err = [float(r["D_tr_relative_error"]) for r in rows]
    durations = [int(r["trajectory_ps"]) for r in rows]
    if not all(0 <= e < 1 for e in err) or min(values) <= 0:
        raise ValueError("Invalid tracer data")
    return [statistics.mean(values), min(d*(1-e) for d,e in zip(values,err)),
            max(d*(1+e) for d,e in zip(values,err)), min(durations), max(durations)]


def audit(root):
    raw = read_csv(Path("data/zguns_beta_li3ps4_unstrained.csv"))
    published = read_csv(Path("results/reference/arrhenius/published_diffusion.csv"))
    rows = read_csv(root/"tables/diffusion_results.csv")
    errors = read_csv(root/"tables/benchmark_errors.csv")
    for t in (498, 548, 573, 598, 648):
        group = [r for r in raw if int(r["temperature_K"]) == t]
        ref, = [r for r in published if r["reference"] == "prx_li3ps4" and float(r["temperature_K"]) == t]
        stats = reference(group)
        keys = ["D_cm2_s", "display_low", "display_high", "trajectory_min_ps", "trajectory_max_ps"]
        np.testing.assert_allclose(stats, [float(ref[k]) for k in keys], rtol=1e-12, atol=0)
        path = Path(f"data/beta_li3ps4_cells/beta_li3ps4_{t}K.extxyz")
        atoms = read(path)
        if len(atoms) != 128 or not atoms.pbc.all() or atoms.get_chemical_formula() != "Li48P16S64":
            raise ValueError(path)
        for r in group:
            np.testing.assert_allclose(atoms.cell.array, np.diag([float(r[k]) for k in ("a_A","b_A","c_A")]),
                                       atol=1e-9, rtol=0)
        for model in ("mace", "chgnet", "m3gnet"):
            key = ("prx_li3ps4", model, str(t))
            def selected(row):
                return (row["reference_id"], row["model"], row["temperature_K"]) == key
            subset = [r for r in rows if selected(r) and r["qc"]]
            for row in subset:
                qc = json.loads(Path(row["qc"]).read_text())
                meta = json.loads((Path(qc["run"])/"run.json").read_text())
                if (meta["structure_sha256"], meta["temperature_K"], meta["model"], str(meta["seed"])) != (
                        sha256(path), t, model, row["seed"]):
                    raise ValueError(row["run_id"])
            valid = [r for r in subset if r["status"] == "released_per_seed"]
            comparison = [r for r in errors if selected(r)]
            result = [None]*4
            if len(valid) >= 2:
                item, = comparison
                if sorted(item["seeds"].split("/")) != sorted(r["seed"] for r in valid):
                    raise ValueError(key)
                center = statistics.geometric_mean(float(r["D_cm2_s"]) for r in valid)
                ratio = center/stats[0]
                result = [center, abs(center-stats[0]), ratio-1, abs(math.log10(ratio))]
                fields = ["D_geomean_cm2_s","absolute_error_cm2_s","relative_error","log10_error"]
                np.testing.assert_allclose(result, [float(item[k]) for k in fields], rtol=1e-10, atol=0)
            elif comparison:
                raise ValueError(key)
            yield [t, model, len(group), *stats, len(subset), len(valid), *result]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("T_K model n_ref D_ref low high min_ps max_ps n_full n_released D_model abs_error rel_error log_error".split())
    writer.writerows(audit(Path(sys.argv[1])))
