"""Preserve the archived 30 ps M3GNet pilot and resume a verified copy."""
import argparse
import csv
import fcntl
from pathlib import Path

from .check_device_replay import replay
from .experiment_inventory import completed_steps
from .extend_chgnet import copy_branch, lookup
from .run_pilot import run, sha256
from .smoke_models import calculator, device_info
from .validate_campaign import validate

KEY = "qi_zig2_900K_m3gnet_1729"
SOURCE = Path("results/pilot") / KEY
TARGET = Path("results/gpu_runs") / KEY
STRUCTURE = Path("data/qi_zig2_relaxed.cif")
CHECK = Path("results/recheck/replay-m3gnet900.csv")
ARCHIVE = Path("results/trajectory_archive.sha256")


def parent():
    expected = dict(model="m3gnet", temperature_K=900, seed=1729, step_fs=1, stride=10,
                    chunk=500, tdamp_fs=100, coordinate_mode="continuous",
                    structure=str(STRUCTURE), structure_sha256=sha256(STRUCTURE),
                    ase_version="3.26.0", package_version="0.2.4")
    _, backend, digest = validate(SOURCE, expected, False)
    if backend != "default" or completed_steps(SOURCE) != 30000:
        raise ValueError(SOURCE)
    archive = {p: h for h, p in (s.split("  ", 1) for s in ARCHIVE.read_text().splitlines())}
    for file in [SOURCE / "run.json", *SOURCE.glob("chunk-*/*")]:
        if sha256(file) != archive[str(file)]:
            raise ValueError(file)
    return digest, archive


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay-only", action="store_true")
    args = parser.parse_args()
    digest, archive = parent()
    if args.replay_only:
        print(device_info("m3gnet", "cuda"))
        row = dict(run_manifest=str(SOURCE / "run.json"), checkpoint_steps=30000,
                   temperature_K=900, run_id=KEY)
        result = replay(row, calculator("m3gnet", None, device="cuda"))
        with CHECK.open("x", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(Path("results/recheck/replay.csv").read_text().splitlines()[0].split(","))
            writer.writerow(result)
        return
    check = lookup(CHECK, "id", KEY)
    if check["pass"] != "True" or int(check["end"]) != 30000:
        raise ValueError("Checkpoint replay failed")
    lineage = dict(cpu_directory=str(SOURCE), cpu_manifest_sha256=digest, cpu_backend="default",
                   cpu_end_step=30000, cuda_first_step=30001, target_step=110000,
                   replay_sha256=sha256(CHECK), archive_sha256=sha256(ARCHIVE))
    copy_branch(SOURCE, TARGET, lineage, archive)
    job = argparse.Namespace(model="m3gnet", structure=STRUCTURE, output=TARGET, checkpoint=None,
                             steps=110000, temperature=900, seed=1729, step_fs=1., stride=10,
                             chunk=500, backend="default", device="cuda", lineage=lineage)
    with (TARGET / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(job)


if __name__ == "__main__":
    main()
