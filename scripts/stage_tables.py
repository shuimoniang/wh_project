"""Export an immutable, self-indexed set of stage tables without replacing migration evidence."""
import argparse
import hashlib
import json
import math
import shutil
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from .advance_batch import index, read_csv, write_csv
from .analyze_transport import arrhenius
from .hardware_runtime import records
from .seed_coverage import coverage, MATERIALS, MODELS


def enrich(row, run):
    keys = ("reference_id", "temperature_K", "model", "seed")
    if any(row[k] != run[k] for k in keys):
        raise ValueError(row["run_id"])
    if not row["qc"]:
        if run["state"] != row["status"]:
            raise ValueError(run["run_id"])
        return row
    path = Path(row["qc"])
    qc = json.loads(path.read_text())
    msd = path.with_name("msd.csv")
    fit = json.loads(path.with_name("transport.json").read_text())
    if (Path(qc["run"]) != Path(run["run_manifest"]).parent or fit["input"] != qc["run"]
            or qc["total_steps"] != int(run["checkpoint_steps"]) or not msd.is_file()):
        raise ValueError(path)
    duration = (fit["frames"] - 1) * fit["frame_dt_fs"] / 1000
    window = fit["windows"]["li_msd_A2"][1]
    if window["lag_ps"] != [duration / 10, duration / 4]:
        raise ValueError(path)
    candidate = qc["candidate_D_cm2_s"]
    if (candidate != window["candidate_D_cm2_per_s"] or
            (row["D_cm2_s"] and float(row["D_cm2_s"]) != candidate)):
        raise ValueError(path)
    blocks = [b["D_candidate_cm2_s"] for b in qc["blocks"] if b["D_candidate_cm2_s"] is not None]
    return dict(row, msd_csv=str(msd), production_ps=duration, fit_start_ps=window["lag_ps"][0],
                fit_end_ps=window["lag_ps"][1], log_slope=window["log_slope"],
                block_min_cm2_s=min(blocks, default=None), block_max_cm2_s=max(blocks, default=None),
                numeric_flags="/".join(qc["numeric_flags"]), transport_json=str(path.with_name("transport.json")))


def activation(errors):
    by_group = {(r["reference_id"], r["model"], int(r["temperature_K"])): r for r in errors}
    for ref, (_, temps) in MATERIALS.items():
        for members in [(m,) for m in MODELS] + list(combinations(MODELS, 2)):
            common = [t for t in temps if all((ref, m, t) in by_group for m in members)]
            for model in members:
                row = dict(reference_id=ref, model=model, scope="single_model" if len(members)==1 else "paired",
                           comparison="/".join(members), temperature_K="/".join(map(str, common)),
                           n_temperatures=len(common), status="insufficient_common_temperatures")
                if len(common) >= 3:
                    data = [by_group[ref, model, t] for t in common]
                    def fit(field):
                        return arrhenius(common, [float(d[field]) for d in data])
                    observed = fit("D_geomean_cm2_s")
                    reference = fit("reference_D_cm2_s")
                    delta = observed["Ea_eV"] - reference["Ea_eV"]
                    if not math.isfinite(delta):
                        raise ValueError(row)
                    row.update(status="descriptive_only" if len(members)==1 else "requires_mechanism_review",
                               Ea_eV=observed["Ea_eV"], slope_SE_eV=observed["slope_standard_error_eV"],
                               reference_Ea_eV=reference["Ea_eV"], reference_SE_eV=reference["slope_standard_error_eV"],
                               signed_error_eV=delta, absolute_error_eV=abs(delta),
                               reference_grade="/".join(sorted({d["reference_grade"] for d in data})))
                yield row


def save(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    write_csv(path, fields, rows)


def export(root, out):
    if out.exists():
        raise FileExistsError(out)
    tables = root / "tables"
    rows = read_csv(tables / "diffusion_results.csv")
    errors = read_csv(tables / "benchmark_errors.csv")
    coverage(rows, errors)
    inventory = index(r for r in read_csv(root / "inventory.csv") if r["stage"] == "production_candidate")
    if set(inventory) != set(index(rows)):
        raise ValueError("Inventory and seed tables differ")
    detailed = [enrich(r, inventory[r["run_id"]]) for r in rows]
    manifest = [dict(inventory[r["run_id"]], analysis_status=r["status"], qc=r["qc"],
                     review_evidence=r["review_evidence"]) for r in rows]
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "tables"
        stage.mkdir()
        save(stage / "experiment_manifest.csv", manifest)
        save(stage / "diffusion_results.csv", detailed)
        save(stage / "activation_energy.csv", list(activation(errors)))
        save(stage / "runtime.csv", list(records(Path("results"))))
        for path in (tables / "benchmark_errors.csv", Path("data/reference_manifest.csv"),
                     Path("results/reference/arrhenius/published_diffusion.csv")):
            shutil.copyfile(path, stage / path.name)
        with (stage / "SHA256SUMS").open("x") as stream:
            for path in sorted(stage.glob("*.csv")):
                print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name, sep="  ", file=stream)
        stage.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    export(args.snapshot, args.out)
