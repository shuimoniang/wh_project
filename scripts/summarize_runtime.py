import argparse
import csv
import json
import re
from pathlib import Path

import numpy as np
from ase.io import read

from .run_pilot import sha256


def observation(name, source, atoms, cpu_count, step_fs, warmup_steps, values, width, evidence):
    step_time = float(np.median(values))
    low, high = np.quantile(values, [0.25, 0.75])
    seconds_per_ps = step_time * 1000 / step_fs
    return {
        "id": name,
        "source": str(source),
        "atoms": atoms,
        "cpu_count": cpu_count,
        "step_fs": step_fs,
        "excluded_warmup_steps": warmup_steps,
        "timed_steps": len(values) * width,
        "timing_observations": len(values),
        "steps_per_observation": width,
        "median_s_per_step": step_time,
        "q25_s_per_step": float(low),
        "q75_s_per_step": float(high),
        "seconds_per_ps": seconds_per_ps,
        "ps_per_hour": 3600 / seconds_per_ps,
        "BO_AIMD_speed_ratio_per_step": "",
        "BO_AIMD_speed_ratio_per_ps": "",
        "evidence": evidence,
    }


def vasp_ionic_times(folder):
    durations = [
        float(value)
        for value in re.findall(r"LOOP\+:.*?real time\s+([0-9.]+)", (folder / "ionic_timing.log").read_text())
    ]
    convergence = (folder / "electronic_convergence.log").read_text().count("aborting loop because EDIFF is reached")
    if convergence != len(durations) or not durations:
        raise ValueError(f"Inconsistent AIMD timing or convergence for {folder}")
    return durations


def read_vasp(folder, name, cpus, warmup):
    durations = vasp_ionic_times(folder)
    if len(durations) <= warmup:
        raise ValueError(f"No AIMD timings after warmup for {folder}")
    return observation(name, folder, 50, cpus, 2, warmup, durations[warmup:], 1, "BO_NVT_VASP_LOOP_plus")


def matched_records(results):
    folder = results / "performance" / "matched_700K"
    if not folder.is_dir():
        return
    vasp = results / "smoke" / "vasp_onecore"
    structure = vasp / "POSCAR"
    structure_hash = sha256(structure)
    atoms = len(read(structure))
    warmup, total, width = 10, 30, 5
    durations = vasp_ionic_times(vasp)
    if len(durations) != total:
        raise ValueError(f"Expected {total} converged VASP steps")
    reference = observation(
        "zig2_700K_matched_vasp", vasp, atoms, 1, 2, warmup,
        np.mean(np.reshape(durations[warmup:], (-1, width)), axis=1), width,
        "VASP_NVT_ionic_loop_plus_10fs_coordinate_output",
    )
    yield reference
    for model in ("mace", "chgnet", "m3gnet"):
        samples = []
        for replica in (1, 2, 3):
            run = folder / f"{model}_rep{replica}"
            if not (run / f"chunk-{total:09d}" / "chunk.json").is_file():
                break
            metadata = json.loads((run / "run.json").read_text())
            if (
                metadata["model"] != model or metadata["structure_sha256"] != structure_hash
                or metadata["temperature_K"] != 700 or metadata["seed"] != 1729
                or metadata["step_fs"] != 2 or metadata["stride"] != width
                or metadata["chunk"] != width or metadata["cpu_ids"] != [5]
                or metadata.get("device", "cpu") != "cpu"
                or (model == "mace" and metadata.get("backend") != "fastatomstruct")
            ):
                raise ValueError(f"Inconsistent matched timing setup: {run}")
            for start in range(warmup, total, width):
                path = run / f"chunk-{start + width:09d}" / "chunk.json"
                chunk = json.loads(path.read_text())
                duration = chunk["elapsed_seconds_with_sampling"]
                if chunk["start_step"] != start or chunk["end_step"] != start + width or not 0 < duration < np.inf:
                    raise ValueError(f"Unexpected timing block in {path}")
                samples.append(duration / width)
        else:
            record = observation(
                f"zig2_700K_matched_{model}", folder, atoms, 1, 2, warmup, samples, width,
                "ASE_NVT_ionic_loop_with_10fs_coordinate_output_3_processes",
            )
            record["BO_AIMD_speed_ratio_per_step"] = reference["median_s_per_step"] / record["median_s_per_step"]
            record["BO_AIMD_speed_ratio_per_ps"] = reference["seconds_per_ps"] / record["seconds_per_ps"]
            yield record


def main():
    parser = argparse.ArgumentParser(description="Summarize measured steady-block timing with explicit task boundaries")
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    baseline = read_vasp(args.results / "smoke" / "vasp_onecore", "zig2_BO_NVT_1cpu", 1, 10)
    records = [baseline, read_vasp(args.results / "smoke" / "vasp", "zig2_BO_NVT_4cpu", 4, 4)]
    for run in sorted((args.results / "pilot").glob("*")):
        if not (run / "run.json").is_file():
            continue
        metadata = json.loads((run / "run.json").read_text())
        if metadata.get("device", "cpu") != "cpu":
            continue
        chunks = [json.loads(path.read_text()) for path in sorted(run.glob("chunk-*/chunk.json"))]
        if run.name in {"qi_zig2_700K_mace_1729_rust", "qi_zig2_700K_chgnet_1729", "qi_zig2_700K_m3gnet_1729"}:
            chunks = [row for row in chunks if row["end_step"] <= 30000]
        width = metadata["chunk"]
        warmup = max(width, round(2000 / metadata["step_fs"]))
        retained = [
            row["elapsed_seconds_with_sampling"] / width
            for row in chunks if row["start_step"] >= warmup and row["end_step"] - row["start_step"] == width
        ]
        if not retained:
            continue
        atoms = len(read(metadata["structure"]))
        cpu_count = len(metadata["cpu_ids"])
        record = observation(
            run.name, run, atoms, cpu_count, metadata["step_fs"], warmup, retained, width,
            "ASE_NVT_wall_with_sampling" if len(retained) >= 3 else "ASE_NVT_preliminary_fewer_than_three_blocks",
        )
        if run.name.startswith("qi_zig2_700K_") and cpu_count == 1 and len(retained) >= 3:
            record["BO_AIMD_speed_ratio_per_step"] = baseline["median_s_per_step"] / record["median_s_per_step"]
            record["BO_AIMD_speed_ratio_per_ps"] = baseline["seconds_per_ps"] / record["seconds_per_ps"]
            record["evidence"] += "_conditional_different_IO_boundaries"
        records.append(record)
    records.extend(matched_records(args.results))
    with args.output.open("x") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(baseline))
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    main()
