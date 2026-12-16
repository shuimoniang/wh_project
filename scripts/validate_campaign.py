"""Check CPU/GPU provenance before collecting or publishing any production results."""
import csv
import json
import sys
from pathlib import Path

from .experiment_inventory import completed_steps, production_runs
from .run_pilot import sha256


def unique(rows):
    ids, physical, directories = set(), set(), set()
    for identifier, setup, temp, model, seed, run in rows:
        key = (setup["reference"], model, temp, seed)
        if identifier in ids or key in physical or run.resolve() in directories:
            raise ValueError(f"Duplicate identifier, physical seed or directory: {identifier}")
        ids.add(identifier)
        physical.add(key)
        directories.add(run.resolve())


def validate(run, expected, gpu):
    path = run / "run.json"
    meta = json.loads(path.read_text())
    device = meta.get("device", "cpu")
    backend = meta.get("backend", "default")
    if device != ("cuda" if gpu else "cpu") or (gpu and backend != "default"):
        raise ValueError(f"Unexpected device/backend: {path}")
    for name, value in expected.items():
        if meta.get(name) != value:
            raise ValueError(f"Mismatch in {name}: {path}")
    return device, backend, sha256(path)


def verified_prefix(run, parent, boundary):
    meta = json.loads((run/"run.json").read_text())
    lineage = meta.get("lineage", {})
    if (lineage.get("cpu_directory") != str(parent)
            or lineage.get("cpu_manifest_sha256") != sha256(parent/"run.json")
            or lineage.get("cpu_end_step") != boundary
            or lineage.get("cuda_first_step") != boundary + 1
            or lineage.get("target_step") != 110000
            or completed_steps(parent) != boundary
            or completed_steps(run) < boundary):
        raise ValueError(f"Invalid device transition: {run}")
    for path in parent.glob("chunk-*/*"):
        if sha256(path) != sha256(run/path.relative_to(parent)):
            raise ValueError(f"Forked prefix: {path}")


def audit(config, root, qc):
    campaign = json.loads(config.read_text())
    runs = list(production_runs(campaign, root))
    unique(runs)
    if len(runs) != 90:
        raise ValueError("Expected the locked 90-condition matrix")
    registered = {row[0] for row in runs}
    if set(campaign["production_continuations"]) - registered:
        raise ValueError("Unrecognized continuation")
    for identifier, setup, temp, model, seed, run in runs:
        prefix = campaign.get("migrated_prefixes", {}).get(identifier)
        if prefix and Path(prefix["parent"]).parts[0] == "pilot":
            parent = root / prefix["parent"]
            if run != parent:
                verified_prefix(run, parent, prefix["steps"])
        for directory in ("gpu_runs", "production"):
            other = root / directory / identifier
            if other != run and (other / "run.json").exists():
                prefix = campaign.get("migrated_prefixes", {}).get(identifier)
                if not prefix or other != root / prefix["parent"] or directory != "production":
                    raise ValueError(f"Unreviewed parallel trajectory: {other}")
                verified_prefix(run, other, prefix["steps"])
        summary = qc / identifier / "production_qc.json"
        if summary.exists() and (Path(json.loads(summary.read_text())["run"]) != run
                                 or not (run / "chunk-000110000/chunk.json").exists()):
            raise ValueError(f"Stale QC: {identifier}")
        if not (run / "run.json").exists():
            continue
        structure = setup["structure"].format(temperature=temp)
        expected = dict(model=model, temperature_K=temp, seed=seed, structure=structure,
                        structure_sha256=sha256(Path(structure)), stride=10, chunk=500,
                        step_fs=1, tdamp_fs=100, coordinate_mode="continuous")
        if model == "mace":
            expected["checkpoint_sha256"] = sha256(Path("migration/weights/2023-12-03-mace-128-L1_epoch-199.model"))
        yield (identifier, run, *validate(run, expected, run.parent == root / "gpu_runs"))


if __name__ == "__main__":
    rows = list(audit(Path(sys.argv[1]), Path("results"), Path(sys.argv[2])))
    writer = csv.writer(sys.stdout)
    writer.writerow(["run_id", "directory", "device", "backend", "manifest_sha256"])
    writer.writerows(rows)
