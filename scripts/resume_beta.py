"""Finish verified beta 648 K or LGPS 700 K CPU prefixes in distinct GPU directories."""
import argparse
import fcntl
import json
from pathlib import Path

from .extend_chgnet import lookup, copy_branch
from .experiment_inventory import completed_steps
from .run_pilot import sha256, run
from .validate_campaign import validate


def prepare(model, archive, *, lgps700=False):
    identifier = f"beta_li3ps4_648K_{model}_1729"
    source = Path("results/production") / identifier
    target = Path("results/gpu_runs") / identifier
    boundary = {"mace": 26000, "chgnet": 47500}[model]
    temperature = 648
    structure = Path("data/beta_li3ps4_cells/beta_li3ps4_648K.extxyz")
    if lgps700:
        if model != "mace":
            raise ValueError("Only the archived MACE 700 K prefix is supported")
        identifier = "qi_zig2_700K_mace_1729"
        source = Path("results/pilot/qi_zig2_700K_mace_1729_rust")
        target = Path("results/gpu_runs") / identifier
        temperature = 700
        structure = Path("data/qi_zig2_relaxed.cif")
        boundary = 105500
    replay = Path("results/recheck/replay.csv")
    check = lookup(replay, "id", identifier)
    if check["pass"] != "True" or int(check["end"]) != boundary or completed_steps(source) != boundary:
        raise ValueError("Parent does not match the successful replay")
    weight = Path("migration/weights/2023-12-03-mace-128-L1_epoch-199.model") if model == "mace" else None
    expected = dict(model=model, temperature_K=temperature, seed=1729, step_fs=1, stride=10, chunk=500,
                    tdamp_fs=100, coordinate_mode="continuous", structure=str(structure),
                    structure_sha256=sha256(structure), ase_version="3.26.0",
                    checkpoint_sha256=sha256(weight) if weight else None)
    _, backend, digest = validate(source, expected, False)
    for path in [source/"run.json", *source.glob("chunk-*/*")]:
        if sha256(path) != archive[str(path)]:
            raise ValueError(path)
    lineage = dict(cpu_directory=str(source), cpu_manifest_sha256=digest, cpu_backend=backend,
                   cpu_end_step=boundary, cuda_first_step=boundary+1, target_step=110000,
                   replay_sha256=sha256(replay), archive_sha256=sha256(Path("results/trajectory_archive.sha256")))
    copy_branch(source, target, lineage, archive)
    return argparse.Namespace(model=model, structure=structure, output=target, checkpoint=weight,
                              steps=110000, temperature=temperature, seed=1729, step_fs=1., stride=10,
                              chunk=500, backend="default", device="cuda", lineage=lineage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--lgps700", action="store_true")
    opts = parser.parse_args()
    with Path("results/trajectory_archive.sha256").open() as f:
        archive = {p.rstrip(): h for h, p in (line.split("  ", 1) for line in f)}
    with Path("results/.beta-resume.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for name in (("mace",) if opts.lgps700 else ("mace", "chgnet")):
            job = prepare(name, archive, lgps700=opts.lgps700)
            print(job.output, completed_steps(job.output), flush=True)
            if not opts.prepare_only:
                with (job.output/".lock").open("a") as branch:
                    fcntl.flock(branch, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    run(job)
