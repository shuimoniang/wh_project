import argparse
import csv
import json
import math
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

import numpy as np

from .analyze_transport import arrhenius


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, columns, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def qualified_value(qc, adjudication):
    if not qc:
        return None, "analysis_pending"
    phase = adjudication.get("structure_review", "")
    support = adjudication.get("evidence", "")
    hops = adjudication.get("transport_review", "")
    if phase == "confirmed_physical_failure" and support:
        return None, phase
    if qc["status"] != "numeric_checks_pass":
        return None, qc["status"]
    if phase == "structure_risk" or (qc.get("structure_diagnostic", {}).get("structural_risk_flag") and phase != "pass"):
        return None, "structural_review_required"
    if phase != "pass" or hops != "pass" or not support:
        return None, "scientific_review_pending"
    value = qc["candidate_D_cm2_s"]
    if not math.isfinite(value) or value <= 0:
        raise ValueError("A released diffusion coefficient must be finite and positive")
    return value, "released_per_seed"


def apply_seed_gate(rows, candidates):
    """Use all completed positive estimates, including runs failing block checks."""
    grouped = defaultdict(list)
    for row in rows:
        value = candidates.get(row["run_id"])
        if value and math.isfinite(value) and value > 0:
            grouped[row["reference_id"], row["model"], row["temperature_K"]].append(value)
    for row in rows:
        values = grouped[row["reference_id"], row["model"], row["temperature_K"]]
        if values and max(values) / min(values) > 1.5 and row["D_cm2_s"] is not None:
            row.update(D_cm2_s=None, status="seed_spread_requires_extension")


def group_records(rows):
    grouped = defaultdict(list)
    for row in rows:
        if row["D_cm2_s"] is not None:
            key = row["reference_id"], row["model"], row["temperature_K"]
            grouped[key].append((row["seed"], row["D_cm2_s"]))
    return {
        key: values for key, values in grouped.items()
        if len({seed for seed, _ in values}) == len(values) >= 2
        and max(value for _, value in values) / min(value for _, value in values) <= 1.5
    }


def paired_arrhenius(groups, reference):
    pairs = set()
    for ref, model, _ in groups:
        models = sorted({member for cohort, member, _ in groups if cohort == ref})
        pairs.update((ref, first, second) for first, second in combinations(models, 2))
    for ref, first, second in sorted(pairs):
        temperatures = sorted({
            temperature for cohort, model, temperature in groups
            if (cohort, model) == (ref, first) and (ref, second, temperature) in groups
            and (ref, temperature) in reference
        })
        if len(temperatures) < 3:
            continue
        reference_fit = arrhenius(temperatures, [reference[ref, temp] for temp in temperatures])
        for model in (first, second):
            seed_values = [[value for _, value in groups[ref, model, temp]] for temp in temperatures]
            means = [float(np.exp(np.mean(np.log(values)))) for values in seed_values]
            fit = arrhenius(temperatures, means)
            seed_fits = [arrhenius(temperatures, combination)["Ea_eV"] for combination in product(*seed_values)]
            offset = fit["Ea_eV"] - reference_fit["Ea_eV"]
            yield {
                "reference_id": ref, "model": model,
                "comparison_pair": f"{first}/{second}",
                "temperature_K": "/".join(str(temp) for temp in temperatures),
                "Ea_eV": fit["Ea_eV"], "slope_standard_error_eV": fit["slope_standard_error_eV"],
                "seed_combination_Ea_min_eV": min(seed_fits), "seed_combination_Ea_max_eV": max(seed_fits),
                "reference_Ea_eV": reference_fit["Ea_eV"],
                "reference_slope_standard_error_eV": reference_fit["slope_standard_error_eV"],
                "Ea_error_eV": abs(offset), "signed_Ea_error_eV": offset,
            }


def main():
    parser = argparse.ArgumentParser(description="Build traceable released and pending transport tables")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("qc_directory", type=Path)
    parser.add_argument("adjudications", type=Path)
    parser.add_argument("published_reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    reviews = {}
    for row in read_csv(args.adjudications):
        if row["run_id"] in reviews:
            raise ValueError(f"Duplicate review for {row['run_id']}")
        if row["evidence"] and not Path(row["evidence"]).is_file():
            raise ValueError(f"Review evidence missing: {row['evidence']}")
        reviews[row["run_id"]] = row
    candidates = {}
    data = []
    for row in read_csv(args.inventory):
        if row["stage"] != "production_candidate":
            continue
        run_id = row["run_id"]
        qc_path = args.qc_directory / run_id / "production_qc.json"
        qc = json.loads(qc_path.read_text()) if qc_path.is_file() else None
        if qc and (
            qc["temperature_K"] != int(row["temperature_K"])
            or qc["equilibration_steps"] != int(row["equilibration_steps"])
            or qc["total_steps"] != int(row["target_total_steps"])
            or Path(qc["run"]) != Path(row["run_manifest"]).parent
            or row["state"] != "target_reached_pending_qc"
        ):
            raise ValueError(f"QC summary does not describe the completed planned run {run_id}")
        if qc:
            candidates[run_id] = qc.get("candidate_D_cm2_s")
        review = reviews.get(run_id, {})
        value, status = qualified_value(qc, review)
        data.append({
            "run_id": run_id,
            "reference_id": row["reference_id"],
            "model": row["model"], "temperature_K": int(row["temperature_K"]), "seed": int(row["seed"]),
            "D_cm2_s": value, "status": status if qc or review else row["state"],
            "numerical_status": qc["status"] if qc else "",
            "structural_risk": qc["structure_diagnostic"]["structural_risk_flag"] if qc else "",
            "structure_review": review.get("structure_review", ""),
            "transport_review": review.get("transport_review", ""),
            "qc": str(qc_path) if qc else "", "review_evidence": review.get("evidence", ""),
        })
    reference_rows = {
        (row["reference"], int(float(row["temperature_K"]))): row
        for row in read_csv(args.published_reference)
        if row["reference_grade"] in {"A", "B"}
    }
    reference = {key: float(row["D_cm2_s"]) for key, row in reference_rows.items()}
    apply_seed_gate(data, candidates)
    groups = group_records(data)
    errors = []
    for (cohort, model, temp), values in sorted(groups.items()):
        if (cohort, temp) not in reference:
            continue
        observed = [value for _, value in values]
        center = float(np.exp(np.mean(np.log(observed))))
        expected = reference[cohort, temp]
        aimd = reference_rows[cohort, temp]
        offset = center - expected
        errors.append({
            "reference_id": cohort, "model": model, "temperature_K": temp,
            "reference_grade": aimd["reference_grade"],
            "seeds": "/".join(str(seed) for seed, _ in values),
            "D_geomean_cm2_s": center, "D_min_cm2_s": min(observed), "D_max_cm2_s": max(observed),
            "reference_D_cm2_s": expected, "reference_display_low_cm2_s": aimd["display_low"],
            "reference_display_high_cm2_s": aimd["display_high"], "reference_display_interval": aimd["display_interval"],
            "reference_trajectory_min_ps": aimd.get("trajectory_min_ps", ""),
            "reference_trajectory_max_ps": aimd.get("trajectory_max_ps", ""),
            "absolute_error_cm2_s": abs(offset), "relative_error": offset / expected,
            "log10_error": abs(math.log10(center / expected)),
        })
    args.output.mkdir(parents=True, exist_ok=False)
    write_csv(args.output / "diffusion_results.csv", list(data[0]), data)
    write_csv(args.output / "benchmark_errors.csv", [
        "reference_id", "reference_grade", "model", "temperature_K", "seeds", "D_geomean_cm2_s", "D_min_cm2_s",
        "D_max_cm2_s", "reference_D_cm2_s", "reference_display_low_cm2_s", "reference_display_high_cm2_s",
        "reference_display_interval", "reference_trajectory_min_ps", "reference_trajectory_max_ps",
        "absolute_error_cm2_s", "relative_error", "log10_error",
    ], errors)
    activation = list(paired_arrhenius(groups, reference))
    for fit in activation:
        grades = {
            reference_rows[fit["reference_id"], int(temp)]["reference_grade"]
            for temp in fit["temperature_K"].split("/")
        }
        fit["reference_grade"] = "/".join(sorted(grades))
    write_csv(args.output / "activation_energy.csv", [
        "reference_id", "reference_grade", "model", "comparison_pair", "temperature_K", "Ea_eV",
        "slope_standard_error_eV", "seed_combination_Ea_min_eV", "seed_combination_Ea_max_eV", "reference_Ea_eV",
        "reference_slope_standard_error_eV", "Ea_error_eV", "signed_Ea_error_eV",
    ], activation)


if __name__ == "__main__":
    main()
