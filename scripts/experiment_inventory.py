import argparse
import csv
import json
import re
from itertools import product
from pathlib import Path


def completed_steps(run):
    end = 0
    for chunk in sorted(run.glob("chunk-*")):
        record = json.loads((chunk / "chunk.json").read_text())
        if (
            record["start_step"] != end or record["end_step"] <= end
            or chunk.name != f"chunk-{record['end_step']:09d}"
        ):
            raise ValueError(f"Noncontiguous checkpoint sequence in {run}")
        if not (chunk / "trajectory.traj").is_file() or not (chunk / "thermostat.npz").is_file():
            raise ValueError(f"Incomplete committed checkpoint: {chunk}")
        end = record["end_step"]
    return end


def progress(run, target_steps):
    manifest = run / "run.json"
    if not manifest.is_file():
        return 0, "planned_unstarted", ""
    steps = completed_steps(run)
    return steps, "target_reached_pending_qc" if steps >= target_steps else "checkpointed_partial", str(manifest)


def production_runs(campaign, results):
    for cohort, setup in campaign["production_cohorts"].items():
        for temp, model, seed in product(setup["temperature_K"], campaign["models"], campaign["seeds"]):
            identifier = f"{cohort}_{temp}K_{model}_{seed}"
            original = campaign.get("production_continuations", {}).get(identifier)
            run = results / original if original else results / "production" / identifier
            prefix = campaign.get("migrated_prefixes", {}).get(identifier)
            if prefix and not (run / "run.json").exists():
                run = results / prefix["parent"]
            yield identifier, setup, temp, model, seed, run


def records(campaign, results):
    for pilot, target in campaign["pilot_target_steps"].items():
        run = results / "pilot" / pilot
        steps, status, manifest = progress(run, target)
        candidate = re.fullmatch(r"(.+?)_(\d+)K_(mace|chgnet|m3gnet)_(\d+)(?:_.+)?", pilot)
        if candidate is None:
            raise ValueError(f"Invalid pilot run ID: {pilot}")
        cohort, temp, model, seed = candidate.groups()
        if cohort == "crysf_lgps":
            reference = "crysf_lgps_650K"
            structure = "data/reference/crysf_lgps_650K/first_frame.extxyz"
        else:
            setup = campaign["production_cohorts"][cohort]
            reference = setup["reference"]
            structure = setup["structure"].format(temperature=temp)
        step_fs = 0.5 if pilot.endswith("_dt0p5") else campaign["start_step_fs"]
        if manifest:
            metadata = json.loads(Path(manifest).read_text())
            if (metadata["model"], metadata["seed"], metadata["temperature_K"], metadata["step_fs"]) != (
                model, int(seed), int(temp), step_fs
            ):
                raise ValueError(f"Stored parameters do not agree with the pilot ID: {pilot}")
            structure = metadata["structure"]
        yield [
            pilot, "pilot", reference, temp, model, seed, structure, step_fs, "", target,
            steps, status, manifest,
        ]
    equilibration = campaign["equilibration_steps"]
    target = equilibration + campaign["production_steps"]
    for identifier, setup, temp, model, seed, run in production_runs(campaign, results):
        steps, status, manifest = progress(run, target)
        structure = setup["structure"].format(temperature=temp)
        if manifest:
            metadata = json.loads(Path(manifest).read_text())
            if (metadata["model"], metadata["seed"], metadata["temperature_K"], metadata["step_fs"], metadata["structure"]) != (
                model, seed, temp, campaign["start_step_fs"], structure
            ):
                raise ValueError(f"Stored parameters do not agree with the campaign condition: {identifier}")
        yield [
            identifier, "production_candidate", setup["reference"], temp, model, seed,
            structure, campaign["start_step_fs"],
            equilibration, target, steps, status, manifest,
        ]


def main():
    parser = argparse.ArgumentParser(description="Rebuild campaign inventory from the planned matrix and committed chunks")
    parser.add_argument("campaign", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    campaign = json.loads(args.campaign.read_text())
    with args.output.open("x") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "run_id", "stage", "reference_id", "temperature_K", "model", "seed", "structure",
            "step_fs", "equilibration_steps", "target_total_steps", "checkpoint_steps",
            "state", "run_manifest",
        ])
        writer.writerows(records(campaign, args.results))


if __name__ == "__main__":
    main()
