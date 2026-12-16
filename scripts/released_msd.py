"""Recheck every released seed from the archived positions of a selected snapshot."""
import argparse
import csv
import json
from pathlib import Path

from .direct_msd_check import verify
from .seed_coverage import coverage
from .summarize_diffusion import read_csv


def check(tables):
    rows = read_csv(tables / "diffusion_results.csv")
    coverage(rows, read_csv(tables / "benchmark_errors.csv"))
    paths = set()
    for row in rows:
        if not row["D_cm2_s"]:
            continue
        qc = Path(row["qc"])
        data = json.loads(qc.read_text())
        run = Path(data["run"])
        manifest = json.loads((run / "run.json").read_text())
        if (run.resolve() in paths or run.name != row["run_id"] or qc.parent.name != row["run_id"]
                or data["candidate_D_cm2_s"] != float(row["D_cm2_s"])
                or manifest["model"] != row["model"] or manifest["seed"] != int(row["seed"])
                or manifest["temperature_K"] != int(row["temperature_K"])):
            raise ValueError(row["run_id"])
        paths.add(run.resolve())
        for point in verify(qc):
            yield [*point, (data["total_steps"] - data["equilibration_steps"]) / 1000,
                   row["D_cm2_s"], str(run)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tables", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = list(check(args.tables))
    if not rows:
        raise ValueError("No released seeds")
    with args.output.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("run lag_ps origins total_A2 parallel_A2 perpendicular_A2 max_abs_error_A2 max_frame_fraction production_ps D_cm2_s source".split())
        writer.writerows(rows)
    print(len({r[0] for r in rows}), len(rows), max(r[6] for r in rows), max(r[7] for r in rows))


if __name__ == "__main__":
    main()
