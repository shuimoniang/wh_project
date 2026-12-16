"""Compare directional diagnostics on equal 100 ps trajectories, including failed rows."""
import argparse
import csv
import json
from pathlib import Path

from .production_channels import analyze
from .run_pilot import sha256


def channels(base, model, seed):
    structure = sha256(Path("data/qi_zig2_relaxed.cif"))
    for temp in (500, 600, 650, 700, 800, 900):
        key = f"qi_zig2_{temp}K_{model}_{seed}"
        root = Path("results/zig650_qc") if temp == 650 else base / "qc"
        qc = root / key / "production_qc.json"
        record = json.loads(qc.read_text())
        run = Path(record["run"])
        meta = json.loads((run / "run.json").read_text())
        if (run.name, meta["structure_sha256"], meta["model"], meta["temperature_K"],
                meta["seed"], record["total_steps"], record["equilibration_steps"]) != (
                key, structure, model, temp, seed, 110000, 10000):
            raise ValueError(key)
        yield [temp, *analyze(qc)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("model", choices=["mace", "chgnet", "m3gnet"])
    parser.add_argument("seed", type=int, choices=[1729, 2718, 3141])
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    rows = list(channels(args.base, args.model, args.seed))
    with args.out.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("temperature_K run nLi span_a span_b span_c span_any span_two_any "
                         "mean_fraction_5A_10ps candidate_Dc_cm2_s candidate_Dperp_cm2_s "
                         "ratio numeric structural_risk").split())
        writer.writerows(rows)
