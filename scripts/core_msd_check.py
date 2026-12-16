"""Validate released common-temperature MSD and fit diagnostics directly from ULM."""
import argparse
import csv
import json
from pathlib import Path

from .direct_msd_check import verify


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    out = parser.parse_args().out
    root = Path("results/recheck/chg700-long")
    with (root / "snapshot/tables/diffusion_results.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    output = []
    for row in rows:
        if (row["reference_id"] != "qi_zig2" or row["status"] != "released_per_seed"
                or int(row["temperature_K"]) not in (600, 700, 800)):
            continue
        qc = Path(row["qc"])
        record = json.loads(qc.read_text())
        if record["candidate_D_cm2_s"] != float(row["D_cm2_s"]):
            raise ValueError(row["run_id"])
        output.extend(verify(qc))
    if len({r[0] for r in output}) != 14:
        raise ValueError("Expected 14 distinct accepted series")
    with ((out or root) / "direct_msd.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("run lag_ps origins total_A2 parallel_A2 perpendicular_A2 max_abs_error_A2 max_frame_fraction".split())
        writer.writerows(output)
    print(len(output), max(r[-2] for r in output), max(r[-1] for r in output))


if __name__ == "__main__":
    main()
