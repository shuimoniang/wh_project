import argparse
import fcntl
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .experiment_inventory import production_runs


def main():
    parser = argparse.ArgumentParser(description="Analyze committed production trajectories without delaying simulations")
    parser.add_argument("campaign", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--deadline", type=int, help="Wait for new checkpoints until this Unix timestamp")
    args = parser.parse_args()
    campaign = json.loads(args.campaign.read_text())
    runs = list(production_runs(campaign, args.results))
    endpoint = campaign["equilibration_steps"] + campaign["production_steps"]
    terminal_file = f"chunk-{endpoint:09d}/chunk.json"
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / ".collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(args, runs, terminal_file)


def collect(args, runs, terminal_file):
    attempted = set()
    print(f"Checking {len(runs)} production conditions for {terminal_file}", flush=True)
    while True:
        pending = 0
        for identifier, _, _, _, _, run in runs:
            destination = args.output / identifier
            if identifier in attempted or (destination / "production_qc.json").is_file():
                continue
            if not (run / terminal_file).is_file():
                pending += 1
                continue
            remaining = args.deadline - time.time() if args.deadline else None
            if remaining is not None and remaining <= 0:
                return
            attempted.add(identifier)
            with tempfile.TemporaryDirectory(prefix=f".{identifier}-", dir=args.output) as staging:
                output = Path(staging) / "qc"
                command = [sys.executable, "-m", "scripts.qualify_production", str(run), str(args.campaign), str(output)]
                try:
                    subprocess.run(command, check=True, timeout=remaining)
                    output.rename(destination)
                except (subprocess.SubprocessError, OSError) as error:
                    print(f"QC failed for {identifier}: {error}", file=sys.stderr, flush=True)
                else:
                    print(f"QC committed for {identifier}", flush=True)
        if args.deadline is None or pending == 0:
            print(f"Campaign conditions awaiting checkpoints: {pending}", flush=True)
            return
        remaining = args.deadline - time.time()
        if remaining <= 0:
            return
        time.sleep(min(60, remaining))


if __name__ == "__main__":
    main()
