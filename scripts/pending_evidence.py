"""Collect post-QC evidence only for unfinished main jobs in a fixed budget snapshot."""
import argparse
import csv
import fcntl
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .experiment_inventory import production_runs

SOURCES = {
    "lgps_chg": "recheck/qc", "beta_lower": "beta_lower_qc",
    "beta_follow_0": "beta_follow_qc", "beta_follow_1": "beta_follow_qc",
    "remaining_chgnet": "remaining_qc", "remaining_mace": "remaining_qc",
    "m3_pending": "m3_pending_qc",
}


def pending(rows, supplemental=False):
    jobs = {}
    for row in rows:
        if row["target"] == "210000":
            continue
        key = row["id"]
        if row["queue"] == "zig650":
            if not key.startswith("qi_zig2_650K_"):
                raise ValueError(key)
            if not supplemental:
                continue
        elif supplemental:
            continue
        if key in jobs or row["target"] != "110000":
            raise ValueError(key)
        source = "zig650_qc" if supplemental else SOURCES[row["queue"]]
        jobs[key] = Path("results")/source/key/"production_qc.json"
    return jobs


def collect(key, qc, target, deadline):
    config = "zig650" if key.startswith("qi_zig2_650K_") else "campaign_all90"
    campaign = json.loads(Path(f"configs/{config}.json").read_text())
    run, = [r[-1] for r in production_runs(campaign, Path("results")) if r[0] == key]
    record = json.loads(qc.read_text())
    if (record["total_steps"] != 110000 or record["equilibration_steps"] != 10000
            or Path(record["run"]) != run or not (run/"chunk-000110000/chunk.json").is_file()):
        raise ValueError(key)
    beta = key.startswith("beta_li3ps4_")
    module = "beta_seed_evidence" if beta else "lgps_seed_evidence"
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp)/"data"
        for script, args, filename in [
            (module, [qc, stage], "summary.log"),
            ("displacement_offsets", [qc], "offsets.csv"),
            ("beta_local_motion" if beta else "shell_events", [qc if beta else run],
             "local_motion.csv" if beta else "shell.csv"),
        ]:
            with (Path(temp)/filename).open("x") as stream:
                subprocess.run([sys.executable, "-m", "scripts."+script, *args], check=True,
                               stdout=stream, timeout=max(0, deadline-time.time()))
            (Path(temp)/filename).rename(stage/filename)
        stage.rename(target)


def main(folder, deadline, supplemental=False):
    with (folder/"budget.csv").open() as stream:
        jobs = pending(csv.DictReader(stream), supplemental)
    if supplemental:
        folder = folder/"zig650"
        folder.mkdir(exist_ok=True)
    out = folder/"evidence"
    out.mkdir(exist_ok=True)
    with (folder/"evidence.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(len(jobs), "supplemental jobs monitored until" if supplemental else "main jobs monitored until", deadline, flush=True)
        while jobs and time.time() < deadline:
            for key, qc in list(jobs.items()):
                target = out/key
                if (target/"diagnostics.json").is_file():
                    del jobs[key]
                elif qc.is_file() and time.time() < deadline:
                    try:
                        collect(key, qc, target, deadline)
                        print("Collected", key, flush=True)
                    except (ValueError, OSError, subprocess.SubprocessError) as error:
                        print("Manual review required", key, error, flush=True)
                    del jobs[key]
            if jobs:
                time.sleep(min(60, max(0, deadline-time.time())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("deadline", type=int)
    parser.add_argument("--supplemental", action="store_true")
    args = parser.parse_args()
    main(args.folder, args.deadline, args.supplemental)
