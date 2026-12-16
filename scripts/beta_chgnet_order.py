"""Join the exact seed set from each temperature to disjoint structural windows."""
import csv
import json
import sys
from pathlib import Path

from .summarize_diffusion import read_csv


def collect(root, model="chgnet"):
    rows = read_csv(root/"tables/diffusion_results.csv")
    for temp in (498, 548, 573, 598, 648):
        group = [r for r in rows if r["reference_id"] == "prx_li3ps4" and r["model"] == model
                 and int(r["temperature_K"]) == temp and r["qc"]]
        seeds = sorted(r["seed"] for r in group)
        if not seeds or len(set(seeds)) != len(seeds):
            raise ValueError(temp)
        path = Path(f"results/recheck/beta{temp}")/(model + "_windows_" + "_".join(seeds) + ".csv")
        windows = read_csv(path)
        if len(windows) != len(group)*10:
            raise ValueError(path)
        for row in group:
            key = row["run_id"]
            qc = json.loads(Path(row["qc"]).read_text())
            subset = [w for w in windows if w["id"] == key]
            if (Path(qc["run"]).name != key or qc["total_steps"] != 110000 or
                    [(float(w["start_ps"]), float(w["end_ps"])) for w in subset]
                    != [(t, t+10) for t in range(10, 110, 10)]):
                raise ValueError(key)
            order = [float(w["order"]) for w in subset]
            diag = qc["structure_diagnostic"]
            yield [temp, row["seed"], qc["status"], diag["median_framework_coherent_ratio"],
                   min(order), max(order), sum(x < .35 for x in order),
                   diag["max_persistent_shell_change_ps"], path]


if __name__ == "__main__":
    records = list(collect(Path(sys.argv[1])))
    with Path(sys.argv[2]).open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("T_K seed numeric order min_order max_order below_of_10 exchange_ps windows".split())
        writer.writerows(records)
