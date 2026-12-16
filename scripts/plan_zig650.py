"""Keep the Qi Zig_2 supplement disjoint from both CrySF and the 90-run matrix."""
import csv
import json
from pathlib import Path

from .experiment_inventory import production_runs
from .reference_windows import reference_sets
from .run_pilot import sha256


def supplement(campaign):
    original = campaign["production_cohorts"]["qi_zig2"]
    structure = Path(original["structure"])
    if (original["temperature_K"] != [500, 600, 700, 800, 900]
            or original["reference"] != "qi_zig2"
            or sha256(structure) != "aa7b960106601812e5f66f0098905c71af66e89d656797c1bad48048a4d9f195"):
        raise ValueError("Unexpected parent cohort")
    config = {key: campaign[key] for key in ["models", "seeds", "start_step_fs", "equilibration_steps", "production_steps"]}
    config.update(production_cohorts={"qi_zig2": dict(original, temperature_K=[650])},
                  pilot_target_steps={}, production_continuations={})
    root = Path("results")
    main = list(production_runs(campaign, root))
    added = list(production_runs(config, root))
    for field in (0, -1):
        if len({r[field] for r in main + added}) != 99 or len(added) != 9:
            raise ValueError("Overlapping campaign")
    for key, *rest in added:
        if any((root/folder/key).exists() for folder in ("pilot", "gpu_runs", "production", "extensions")):
            raise FileExistsError(key)
        config["production_continuations"][key] = f"gpu_runs/{key}"
    return config


def main():
    campaign = json.loads(Path("configs/campaign_all90.json").read_text())
    config = supplement(campaign)
    campaign["production_cohorts"]["qi_zig2"]["temperature_K"].insert(2, 650)
    with Path("results/reference/arrhenius/published_diffusion.csv").open() as f:
        rows = list(reference_sets(campaign, list(csv.DictReader(f))))
    if sum(r[0] == "qi_zig2" and "650" in r[1].split("/") for r in rows) != 26:
        raise ValueError("Incomplete reference set")
    root = Path("results/recheck/zig650")
    with (root/"matched.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow("reference temps_K n Ea_eV slope_SE_eV envelope_min_eV envelope_max_eV envelope_type".split())
        writer.writerows(rows)
    with Path("configs/zig650.json").open("x") as f:
        json.dump(config, f, indent=2)


if __name__ == "__main__":
    main()
