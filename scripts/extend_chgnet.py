"""Continue all three LGPS 700 K seeds in isolated, explicitly mixed-device branches."""
import argparse
import csv
import fcntl
import json
import shutil
import tempfile
from pathlib import Path

from .experiment_inventory import completed_steps
from .run_pilot import run, sha256


def lookup(path, column, identifier):
    with path.open() as stream:
        row, = [r for r in csv.DictReader(stream) if r[column] == identifier]
    return row


def verify_parent(identifier, source, archive):
    replay = lookup(Path("results/recheck/replay.csv"), "id", identifier)
    if replay["pass"] != "True" or int(replay["end"]) != 110000:
        raise ValueError("No successful checkpoint replay")
    if completed_steps(source) != 110000:
        raise ValueError("Expected complete 100 ps parent")
    meta = json.loads((source/"run.json").read_text())
    expected = dict(model="chgnet", temperature_K=700, seed=int(identifier.split("_")[-1]),
                    step_fs=1, stride=10, chunk=500, tdamp_fs=100, coordinate_mode="continuous",
                    structure="data/qi_zig2_relaxed.cif", ase_version="3.26.0", package_version="0.3.8")
    if any(meta[k] != v for k, v in expected.items()) or sha256(Path(meta["structure"])) != meta["structure_sha256"]:
        raise ValueError("Incompatible parent protocol")
    for p in [source/"run.json", *source.glob("chunk-*/*")]:
        if sha256(p) != archive[str(p)]:
            raise ValueError(p)
    return dict(cpu_directory=str(source), cpu_manifest_sha256=sha256(source/"run.json"),
                cpu_end_step=110000, cuda_first_step=110001, target_step=210000,
                replay_sha256=sha256(Path("results/recheck/replay.csv")),
                archive_sha256=sha256(Path("results/trajectory_archive.sha256")))


def prepare(seed, archive):
    identifier = f"qi_zig2_700K_chgnet_{seed}"
    record = lookup(Path("results/recheck/provenance.csv"), "run_id", identifier)
    source = Path(record["directory"])
    lineage = verify_parent(identifier, source, archive)
    folder = copy_branch(source, Path("results/extensions") / identifier, lineage, archive)
    return argparse.Namespace(model="chgnet", structure=Path("data/qi_zig2_relaxed.cif"),
                              output=folder, checkpoint=None, steps=210000, temperature=700,
                              seed=seed, step_fs=1.0, stride=10, chunk=500, backend="default",
                              device="cuda", lineage=lineage)


def copy_branch(source, folder, lineage, archive):
    folder.parent.mkdir(exist_ok=True)
    if not folder.exists():
        with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
            stage = Path(temp)/"branch"
            stage.mkdir()
            for chunk in sorted(source.glob("chunk-*")):
                shutil.copytree(chunk, stage/chunk.name)
            (stage/"lineage.json").write_text(json.dumps(lineage, indent=2))
            stage.rename(folder)
    if json.loads((folder/"lineage.json").read_text()) != lineage:
        raise ValueError("Unexpected source lineage")
    for p in source.glob("chunk-*/*"):
        if sha256(folder / p.relative_to(source)) != archive[str(p)]:
            raise ValueError("Prefix copy mismatch")
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-only", action="store_true")
    options = parser.parse_args()
    with Path("results/trajectory_archive.sha256").open() as f:
        archive = {p.rstrip(): h for h, p in (line.split("  ", 1) for line in f)}
    with Path("results/.extension.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        jobs = [prepare(seed, archive) for seed in (1729,2718,3141)]
        for job in jobs:
            print(job.output, completed_steps(job.output), flush=True)
            if not options.prepare_only:
                with (job.output/".lock").open("a") as branch:
                    fcntl.flock(branch, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    run(job)
