"""Rebuild matched CPU and separately measured GPU scheduling timings."""
import argparse
import json
import math
from pathlib import Path

from ase.io import read

from .run_pilot import sha256
from .summarize_diffusion import write_csv
from .summarize_runtime import matched_records, observation


def gpu_record(root, model, temperature):
    run = root / "gpu_timing" / f"{model}_{temperature}"
    meta = json.loads((run / "run.json").read_text())
    structure = Path("data/qi_zig2_relaxed.cif" if temperature == 700
                     else "data/beta_li3ps4_cells/beta_li3ps4_648K.extxyz")
    expected = dict(model=model, temperature_K=temperature, seed=9182, device="cuda", step_fs=1,
                    stride=10, chunk=50, structure=str(structure), structure_sha256=sha256(structure),
                    gpu="NVIDIA GeForce RTX 4090")
    if any(meta.get(k) != v for k, v in expected.items()):
        raise ValueError(run)
    samples = []
    for edge in range(50, 201, 50):
        chunk = json.loads((run / f"chunk-{edge:09d}" / "chunk.json").read_text())
        duration = chunk["elapsed_seconds_with_sampling"]
        if (chunk["start_step"], chunk["end_step"]) != (edge - 50, edge) or not 0 < duration < math.inf:
            raise ValueError((run, edge))
        if edge > 50:
            samples.append(duration / 50)
    record = observation(run.name, run, len(read(structure)), "", 1, 50, samples, 50,
                         "ASE_NVT_wall_with_sampling_GPU_scheduling_only")
    return dict(record, hardware=meta["gpu"], temperature_K=temperature, model=model,
                package_version=meta["package_version"], processes=1, scope="GPU_scheduling")


def records(root):
    matched = list(matched_records(root))
    if len(matched) != 4:
        raise ValueError("Incomplete CPU match")
    for record in matched:
        model = record["id"].split("_")[-1]
        version = "6.5.1"
        if model != "vasp":
            versions = {json.loads((Path(record["source"]) / f"{model}_rep{i}/run.json").read_text())
                        ["package_version"] for i in (1, 2, 3)}
            version, = versions
        yield dict(record, hardware="Intel Xeon Gold 6430", temperature_K=700, model=model,
                   package_version=version, processes=1 if model == "vasp" else 3, scope="matched_CPU")
    for t in (700, 648):
        for model in ("mace", "chgnet", "m3gnet"):
            yield gpu_record(root, model, t)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = list(records(Path("results")))
    write_csv(args.output, list(rows[0]), rows)
