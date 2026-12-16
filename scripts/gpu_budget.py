"""Estimate remaining GPU time from three steady 50-step ASE NVT blocks."""
import csv
import json
from pathlib import Path
from statistics import median

root = Path("results/recheck")
with (root / "gpu_inventory.csv").open() as f:
    runs = [r for r in csv.DictReader(f) if r["stage"] == "production_candidate"]
assert len(runs) == len({r["run_id"] for r in runs}) == 90
total = 0
with (root / "budget.csv").open("w") as output:
    writer = csv.writer(output)
    writer.writerow("model cohort warmup_s ms_step_min ms_step_median ms_step_max ps_h peak_sampled_MiB remaining_steps remaining_gpu_h".split())
    for path in sorted(Path("results/gpu_timing").iterdir()):
        model, temp = path.name.split("_")
        cohort = "qi_zig2" if temp == "700" else "beta_li3ps4"
        blocks = [json.loads(p.read_text()) for p in sorted(path.glob("chunk-*/chunk.json"))]
        assert [b["end_step"] for b in blocks] == [50,100,150,200]
        times = [b["elapsed_seconds_with_sampling"] * 20 for b in blocks[1:]]
        memory = max(int(line.split(",")[2].split()[0]) for log in root.glob(model+"-timing-*.gpu")
                     for line in log.read_text().splitlines()[1:])
        steps = sum(int(r["target_total_steps"])-int(r["checkpoint_steps"]) for r in runs
                    if r["model"] == model and r["run_id"].startswith(cohort))
        hours = steps * median(times) / 3600000
        total += hours
        writer.writerow([model,cohort,blocks[0]["elapsed_seconds_with_sampling"],min(times),
                         median(times),max(times),3600/median(times),memory,steps,hours])
print("Remaining GPU-hours assuming compatible continuation",total)
