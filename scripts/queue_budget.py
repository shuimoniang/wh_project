"""Check remaining campaign coverage and estimate serial GPU time from committed chunks."""
import csv
import json
import statistics
import time
from collections import defaultdict
from pathlib import Path

from .experiment_inventory import completed_steps, production_runs

RESULTS = Path("results")


def rate(path):
    samples = []
    for chunk in sorted(path.glob("chunk-*/chunk.json"))[-12:]:
        row = json.loads(chunk.read_text())
        if row["start_step"]:
            samples.append(row["elapsed_seconds_with_sampling"] / (row["end_step"] - row["start_step"]))
    if not samples:
        raise ValueError(path)
    return statistics.median(samples)


def register(mapping, key, queue):
    if key in mapping:
        raise ValueError(f"Duplicate queue assignment {key}")
    mapping[key] = queue


def assignments():
    mapping = {"qi_zig2_500K_chgnet_3141": "lgps_chg"}
    for key in json.loads(Path("configs/beta_lower.json").read_text())["production_continuations"]:
        register(mapping, key, "beta_lower")
    for name in ("beta_follow_0", "beta_follow_1", "remaining_mace", "remaining_chgnet", "m3_pending"):
        for line in Path(f"configs/{name}.txt").read_text().splitlines():
            a, temp, seed, b = line.split()
            key = a if name == "m3_pending" else b
            if name != "m3_pending" and key != f"beta_li3ps4_{temp}K_{a}_{seed}":
                raise ValueError(line)
            register(mapping, key, name)
    return mapping


def supplement(config, main_ids):
    rows = list(production_runs(config, RESULTS))
    expected = {f"qi_zig2_650K_{model}_{seed}" for model in ("mace", "chgnet", "m3gnet")
                for seed in (1729, 2718, 3141)}
    if len(rows) != 9 or {r[0] for r in rows} != expected or expected & main_ids:
        raise ValueError("Invalid supplemental matrix")
    return rows


def estimate(expanded=False):
    mapping = assignments()
    rates = {}
    for beta, tag in [(False, 700), (True, 648)]:
        for model in ("chgnet", "mace", "m3gnet"):
            rates[beta, model] = RESULTS / "gpu_timing" / f"{model}_{tag}"
    for beta, model, run in [
        (True, "mace", "gpu_runs/beta_li3ps4_598K_mace_2718"),
        (False, "mace", "extensions/qi_zig2_700K_mace_1729"),
        (True, "chgnet", "gpu_runs/beta_li3ps4_648K_chgnet_2718"),
        (False, "chgnet", "gpu_runs/qi_zig2_500K_chgnet_3141"),
    ]:
        rates[beta, model] = RESULTS / run
    if expanded:
        rates[True, "m3gnet"] = RESULTS/"gpu_runs/beta_li3ps4_598K_m3gnet_1729"
        rates[False, "m3gnet"] = RESULTS/"gpu_runs/qi_zig2_500K_m3gnet_2718"
    observed = {key: rate(path) for key, path in rates.items()}
    campaign = json.loads(Path("configs/campaign_all90.json").read_text())
    main = list(production_runs(campaign, RESULTS))
    ids = {row[0] for row in main}
    if len(ids) != 90 or len(main) != 90 or not set(mapping) <= ids:
        raise ValueError("Queue outside campaign or duplicate")
    extensions = {}
    labels = ["mace700", "chg800", "mace500"]
    if expanded:
        labels.append("beta548")
        extra = supplement(json.loads(Path("configs/zig650.json").read_text()), ids)
        for row in extra:
            register(mapping, row[0], "zig650")
        main.extend(extra)
    for label in labels:
        config = json.loads(Path(f"configs/extension_{label}.json").read_text())
        for key in config["production_continuations"]:
            register(extensions, key, label)
    if not set(extensions) <= ids:
        raise ValueError("Unregistered extension")
    for key, setup, temp, model, seed, run in main:
        end = completed_steps(run)
        if end > 110000:
            raise ValueError(run)
        index = (key.startswith("beta_"), model)
        target = 110000
        if end == target:
            if key not in extensions:
                continue
            run = RESULTS / "extensions" / key
            queue = extensions[key]
            end = completed_steps(run)
            target = 210000
            if not 110000 <= end <= target:
                raise ValueError(run)
            if end == target:
                continue
        else:
            queue = mapping[key]
        yield [queue, key, end, target, rates[index], observed[index], (target-end)*observed[index]/3600]


def main(folder, expanded=False):
    rows = list(estimate(expanded))
    hours = defaultdict(float)
    with (folder/"budget.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("queue id committed target rate_source seconds_per_step serial_gpu_h".split())
        writer.writerows(rows)
    for row in rows:
        hours[row[0]] += row[-1]
    print(int(time.time()), len(rows), round(sum(hours.values()), 2))
    for name, value in sorted(hours.items()):
        print(name, round(value, 2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--expanded", action="store_true", help="Include 650 K and beta 548 K extension")
    args = parser.parse_args()
    main(args.folder, args.expanded)
