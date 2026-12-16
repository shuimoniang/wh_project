"""Isolated 200 ps sensitivity branches; keep 100 ps references unchanged."""
import argparse
import fcntl
import json
from pathlib import Path

from .experiment_inventory import completed_steps
from .extend_chgnet import copy_branch, lookup
from .run_pilot import run, sha256
from .validate_campaign import validate


def prepare(temp, seed, archive, model="mace"):
    if model not in ("mace", "chgnet") or (model == "chgnet" and temp not in (650, 800)):
        raise ValueError((model, temp))
    cohort = "beta_li3ps4" if temp in (498, 548, 573) else "qi_zig2"
    name = f"{cohort}_{temp}K_{model}_{seed}"
    evidence = Path("results/recheck/mace700-long" if temp == 700 else "results/recheck/batch32")
    if temp in (498, 548, 573):
        evidence = Path(f"results/recheck/beta{temp}-long")
    if temp == 500:
        evidence = Path("results/recheck/mace500-long")
    if model == "chgnet":
        evidence = Path(f"results/recheck/chg{temp}-long")
    record = lookup(evidence / "provenance.csv", "run_id", name)
    parent = Path(record["directory"])
    weight = Path("migration/weights/2023-12-03-mace-128-L1_epoch-199.model")
    if model == "chgnet":
        weight = None
    structure = Path("data/qi_zig2_relaxed.cif")
    if temp in (498, 548, 573):
        structure = Path(f"data/beta_li3ps4_cells/beta_li3ps4_{temp}K.extxyz")
        review = lookup(Path("results/recheck/batch58/reviews.csv") if temp == 548 else evidence/"parent_reviews.csv", "run_id", name)
        if review["structure_review"] != "pass" or parent.parent != Path("results/gpu_runs"):
            raise ValueError(name)
    if temp == 650:
        if model != "chgnet" or parent != Path("results/gpu_runs") / name:
            raise ValueError(name)
        decision = lookup(evidence / "parent_reviews.csv", "run_id", name)
        qc = json.loads((Path("results/zig650_qc") / name / "production_qc.json").read_text())
        if (decision["structure_review"] != "pass" or not Path(decision["evidence"]).is_file()
                or qc["structure_diagnostic"]["structural_risk_flag"]
                or Path(qc["run"]) != parent or qc["total_steps"] != 110000):
            raise ValueError(name)
    expected = dict(model=model, temperature_K=temp, seed=seed, step_fs=1, stride=10, chunk=500,
                    tdamp_fs=100, coordinate_mode="continuous", structure=str(structure),
                    structure_sha256=sha256(structure), ase_version="3.26.0", checkpoint_sha256=sha256(weight) if weight else None)
    if model == "chgnet":
        expected["package_version"] = "0.3.8"
    device, backend, digest = validate(parent, expected, parent.parent == Path("results/gpu_runs"))
    if digest != record["manifest_sha256"] or completed_steps(parent) != 110000:
        raise ValueError(parent)
    target = Path("results/extensions")/name
    lineage = dict(parent=str(parent), parent_device=device, parent_backend=backend,
                   parent_manifest_sha256=digest, parent_end_step=110000, target_step=210000)
    if device == "cpu":
        replay = Path("results/recheck/replay.csv")
        row = lookup(replay, "id", name)
        if row["pass"] != "True" or int(row["end"]) != 110000:
            raise ValueError("Missing cross-device replay")
        lineage.update(cpu_directory=str(parent), cpu_manifest_sha256=digest, cpu_end_step=110000,
                       cuda_first_step=110001, replay_sha256=sha256(replay))
    else:
        idx = evidence/(name+".sha256")
        if not idx.exists():
            with idx.open("x") as f:
                for p in sorted(parent.glob("chunk-*/*")):
                    print(sha256(p), p, sep="  ", file=f)
        for line in idx.read_text().splitlines():
            h,p = line.split("  ",1)
            archive[p] = h
        lineage.update(index_sha256=sha256(idx))
    for p in parent.glob("chunk-*/*"):
        if sha256(p) != archive[str(p)]:
            raise ValueError(p)
    copy_branch(parent,target,lineage,archive)
    return argparse.Namespace(model=model, structure=structure, output=target, checkpoint=weight,
                              steps=210000, temperature=temp, seed=seed, step_fs=1., stride=10,
                              chunk=500, backend="default", device="cuda", lineage=lineage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-only", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--beta498", action="store_true")
    group.add_argument("--beta573", action="store_true")
    group.add_argument("--beta548", action="store_true")
    group.add_argument("--group500", action="store_true")
    group.add_argument("--group700", action="store_true")
    group.add_argument("--chg650", action="store_true")
    group.add_argument("--chg800", action="store_true")
    args = parser.parse_args()
    with Path("results/trajectory_archive.sha256").open() as f:
        archive = {p.rstrip(): h for h,p in (line.split("  ",1) for line in f)}
    lock_path = Path("results/.mace700-extension.lock" if args.group700 else "results/.mace-extension.lock")
    if args.group500:
        lock_path = Path("results/.mace500-extension.lock")
    if args.chg650:
        lock_path = Path("results/.chg650-extension.lock")
    if args.chg800:
        lock_path = Path("results/.chg800-extension.lock")
    if args.beta498:
        lock_path = Path("results/.beta498-extension.lock")
    if args.beta548:
        lock_path = Path("results/.beta548-extension.lock")
    if args.beta573:
        lock_path = Path("results/.beta573-extension.lock")
    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        temperatures = (700,) if args.group700 else (600, 800)
        if args.group500:
            temperatures = (500,)
        if args.beta498:
            temperatures = (498,)
        if args.beta548:
            temperatures = (548,)
        if args.beta573:
            temperatures = (573,)
        if args.chg650:
            temperatures = (650,)
        for temp in ((800,) if args.chg800 else temperatures):
            jobs = [prepare(temp, s, archive, "chgnet" if args.chg800 or args.chg650 else "mace") for s in (1729,2718,3141)]
            for job in jobs:
                print(job.output, completed_steps(job.output), flush=True)
                if not args.prepare_only:
                    with (job.output/".lock").open("a") as branch:
                        fcntl.flock(branch, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        run(job)
