"""Freeze Qi Zig_2 supplement separately. No group tables before all nine reviews."""
import argparse
import json
import shutil
from pathlib import Path

from .advance_batch import execute, index, read_csv, summarize, validate_transition, write_csv
from .run_pilot import sha256
from .validate_campaign import validate

ROOT = Path("results/recheck/zig650")
QC = Path("results/zig650_qc")
STRUCTURE = "data/qi_zig2_relaxed.cif"
DIGEST = "aa7b960106601812e5f66f0098905c71af66e89d656797c1bad48048a4d9f195"


def validate_matrix(rows):
    expected = {f"qi_zig2_650K_{m}_{s}" for m in ("mace", "chgnet", "m3gnet")
                for s in (1729, 2718, 3141)}
    if set(index(rows)) != expected:
        raise ValueError("Expected nine independent supplemental runs")
    for r in rows:
        if (r["run_id"] != f"qi_zig2_650K_{r['model']}_{r['seed']}" or
                (r["stage"], r["reference_id"], r["temperature_K"], r["structure"],
                 r["step_fs"], r["equilibration_steps"], r["target_total_steps"]) !=
                ("production_candidate", "qi_zig2", "650", STRUCTURE, "1", "10000", "110000")):
            raise ValueError(r["run_id"])


def freeze(out):
    if sha256(Path(STRUCTURE)) != DIGEST:
        raise ValueError("Changed structure")
    out.mkdir(exist_ok=False)
    execute("experiment_inventory", "configs/zig650.json", "results", out/"inventory.csv")
    rows = read_csv(out/"inventory.csv")
    validate_matrix(rows)
    jobs = index(r for r in rows if r["state"] == "target_reached_pending_qc")
    reviews = index(read_csv(ROOT/"decisions.csv"))
    if not jobs or set(jobs) != set(reviews):
        raise ValueError("Each completed trajectory needs one review")
    validate_transition({}, jobs, {key: dict(d, qc_root=QC) for key, d in reviews.items()})
    verified = []
    for key, row in jobs.items():
        run = Path("results/gpu_runs") / key
        if (Path(row["run_manifest"]) != run/"run.json" or row["checkpoint_steps"] != "110000"
                or any((Path("results")/d/key/"run.json").exists() for d in ("pilot","production"))
                or not reviews[key]["structure_review"] or not reviews[key]["transport_review"]):
            raise ValueError(key)
        model = row["model"]
        weight = Path("migration/weights/2023-12-03-mace-128-L1_epoch-199.model")
        expected = dict(model=model, seed=int(row["seed"]), temperature_K=650, step_fs=1,
                        structure=STRUCTURE, structure_sha256=DIGEST, chunk=500, stride=10,
                        coordinate_mode="continuous", tdamp_fs=100,
                        package_version={"mace":"0.3.15","chgnet":"0.3.8","m3gnet":"0.2.4"}[model],
                        checkpoint_sha256=sha256(weight) if model == "mace" else None)
        device, backend, digest = validate(run, expected, True)
        qc = json.loads((QC/key/"production_qc.json").read_text())
        if (qc["temperature_K"], qc["equilibration_steps"]) != (650, 10000):
            raise ValueError(key)
        verified.append(dict(run_id=key, directory=str(run), device=device, backend=backend,
                             manifest_sha256=digest))
        shutil.copytree(QC/key, out/"qc"/key)
    write_csv(out/"reviews.csv", list(next(iter(reviews.values()))), list(reviews.values()))
    write_csv(out/"provenance.csv", list(verified[0]), verified)
    if len(jobs) == 9:
        summarize(out)
    print(len(jobs), "reviewed of 9")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    freeze(parser.parse_args().out)
