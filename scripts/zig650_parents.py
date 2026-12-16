"""Check reviewed CHGNet parents before a single isolated 650 K extension."""
import argparse
import json
from pathlib import Path

from .advance_batch import index, read_csv, write_csv
from .experiment_inventory import completed_steps
from .validate_campaign import validate

ROOT = Path("results/recheck/chg650-long")
IDS = {f"qi_zig2_650K_chgnet_{s}" for s in (1729, 2718, 3141)}


def inspect_parent(key, decision):
    if key not in IDS or key != decision["run_id"]:
        raise ValueError(key)
    parent = Path("results/gpu_runs") / key
    seed = int(key.rsplit("_", 1)[1])
    expected = dict(model="chgnet", seed=seed, temperature_K=650, step_fs=1, stride=10, chunk=500,
                    tdamp_fs=100, coordinate_mode="continuous", ase_version="3.26.0",
                    structure="data/qi_zig2_relaxed.cif", package_version="0.3.8", checkpoint_sha256=None,
                    structure_sha256="aa7b960106601812e5f66f0098905c71af66e89d656797c1bad48048a4d9f195")
    device, backend, digest = validate(parent, expected, True)
    qc = json.loads((Path("results/zig650_qc") / key / "production_qc.json").read_text())
    if (completed_steps(parent) != 110000 or Path(qc["run"]) != parent
            or qc["total_steps"] != 110000 or qc["equilibration_steps"] != 10000
            or qc["temperature_K"] != 650 or qc["structure_diagnostic"]["structural_risk_flag"]
            or decision["structure_review"] != "pass" or not Path(decision["evidence"]).is_file()
            or not decision["transport_review"]
            or (decision["transport_review"] == "pass" and qc["status"] != "numeric_checks_pass")):
        raise ValueError(key)
    return dict(run_id=key, directory=str(parent), device=device, backend=backend, manifest_sha256=digest)


def freeze(parents, reviews):
    if set(index(parents)) != IDS or set(index(reviews)) != IDS:
        raise ValueError("Require three reviewed independent CHGNet parents")
    paths = [ROOT / "provenance.csv", ROOT / "parent_reviews.csv"]
    if any(p.exists() for p in paths):
        raise FileExistsError("Existing parent evidence")
    for path, rows in zip(paths, (parents, reviews)):
        write_csv(path, list(rows[0]), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    decisions = index(read_csv(Path("results/recheck/zig650/decisions.csv")))
    reviews = [decisions[k] for k in sorted(IDS & decisions.keys())]
    parents = [inspect_parent(r["run_id"], r) for r in reviews]
    print(len(parents), "reviewed parents verified, missing:", sorted(IDS - decisions.keys()))
    if args.freeze:
        freeze(parents, reviews)
