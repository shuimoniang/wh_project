"""Compare reviewed Qi Zig_2 groups with and without the nine supplementary runs."""
import argparse
from itertools import product
from math import isclose
from pathlib import Path

from .advance_batch import index, REFERENCE
from .summarize_diffusion import group_records, paired_arrhenius, read_csv, write_csv


def checked(rows, temperatures):
    rows = [r for r in rows if r["reference_id"] == "qi_zig2"]
    expected = {f"qi_zig2_{t}K_{m}_{s}" for t, m, s in product(
        temperatures, ("mace", "chgnet", "m3gnet"), (1729, 2718, 3141))}
    if set(index(rows)) != expected:
        raise ValueError("Incomplete or overlapping Qi Zig_2 cohort")
    for row in rows:
        t, m, s = row["temperature_K"], row["model"], row["seed"]
        if (row["run_id"] != f"qi_zig2_{t}K_{m}_{s}" or not row["qc"]
                or not row["structure_review"] or not row["transport_review"]
                or not Path(row["review_evidence"]).is_file() or not Path(row["qc"]).is_file()):
            raise ValueError(row["run_id"])
        yield dict(row, temperature_K=int(t), D_cm2_s=float(row["D_cm2_s"]) if row["D_cm2_s"] else None)


def compare(rows, reference, scenario):
    groups = group_records(rows)
    fits = list(paired_arrhenius(groups, reference))
    for left, right in (("chgnet", "mace"), ("chgnet", "m3gnet"), ("m3gnet", "mace")):
        pair = left + "/" + right
        common = sorted(t for ref, model, t in groups if model == left and
                        (ref, right, t) in groups and (ref, t) in reference)
        if len(common) < 3:
            yield dict(scenario=scenario, comparison_pair=pair, temperature_K="/".join(map(str, common)),
                       status="insufficient_common_temperatures")
        else:
            for fit in fits:
                if fit["comparison_pair"] == pair:
                    yield dict(fit, scenario=scenario, status="candidate_requires_phase_and_mechanism_review")


def add_reference_bounds(output, matched):
    for row in output:
        if "Ea_eV" not in row:
            continue
        ref, = [r for r in matched if r["reference"] == "qi_zig2"
                and r["temps_K"] == row["temperature_K"]]
        low = float(ref["envelope_min_eV"])
        high = float(ref["envelope_max_eV"])
        if (not isclose(float(ref["Ea_eV"]), row["reference_Ea_eV"], rel_tol=1e-10)
                or not low <= row["reference_Ea_eV"] <= high):
            raise ValueError("Mismatched matched-temperature reference")
        row.update(reference_display_low_eV=low, reference_display_high_eV=high,
                   reference_interval=ref["envelope_type"],
                   signed_error_envelope_min_eV=row["seed_combination_Ea_min_eV"] - high,
                   signed_error_envelope_max_eV=row["seed_combination_Ea_max_eV"] - low,
                   residual_dof=len(row["temperature_K"].split("/")) - 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--supplement", type=Path)
    args = parser.parse_args()
    reference = {(r["reference"], int(float(r["temperature_K"]))): float(r["D_cm2_s"])
                 for r in read_csv(REFERENCE) if r["reference"] == "qi_zig2" and r["reference_grade"] == "B"}
    rows = list(checked(read_csv(args.base/"diffusion_results.csv"), [500, 600, 700, 800, 900]))
    output = list(compare(rows, reference, "without_650"))
    if args.supplement:
        rows.extend(checked(read_csv(args.supplement/"diffusion_results.csv"), [650]))
        output.extend(compare(rows, reference, "with_650"))
    add_reference_bounds(output, read_csv(Path("results/recheck/zig650/matched.csv")))
    if args.out.exists():
        raise FileExistsError(args.out)
    write_csv(args.out, list(dict.fromkeys(k for row in output for k in row)), output)


if __name__ == "__main__":
    main()
