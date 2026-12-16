"""Collect LGPS diagnostics for one completed 100 ps run without releasing D."""
import argparse
import csv
import json
from pathlib import Path

from .audit_initial_states import check
from .direct_msd_check import verify
from .production_channels import analyze
from .production_local import review
from .seed_sensitivity import estimate


def collect(qc, out):
    record = json.loads(qc.read_text())
    run = Path(record["run"])
    if run.name != qc.parent.name or not run.name.startswith("qi_zig2_"):
        raise ValueError(run)
    initial = check(run / "run.json")
    direct = verify(qc)
    channel = analyze(qc)
    sensitivity = estimate(qc)
    out.mkdir(parents=True, exist_ok=False)
    local = list(review(qc, out))
    with (out / "local.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("id center retained rotation_deg peak_A peak_g".split())
        writer.writerows(local)
    summary = dict(sensitivity, **record["structure_diagnostic"],
                   initial_momentum_error=float(initial[-1]),
                   direct_msd_error_A2=float(max(r[-2] for r in direct)),
                   mean_K=record["temperature_mean_K"], flags=record["numeric_flags"],
                   block_alpha=[b["log_slope"] for b in record["blocks"]],
                   block_D=[b["D_candidate_cm2_s"] for b in record["blocks"]],
                   ions_crossing_cell=int(channel[5]), mean_5A_fraction=float(channel[7]),
                   intervals_5A=sum(x >= .25 for x in record["long_range_fraction_per_10ps"]))
    text = json.dumps(summary, indent=2, allow_nan=False)
    (out / "diagnostics.json").write_text(text + "\n")
    print(text, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("qc", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    collect(args.qc, args.out)
