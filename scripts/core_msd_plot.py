"""Plot every released common-temperature curve and audit the fit windows."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    out = parser.parse_args().out
    root = Path("results/recheck/chg700-long")
    with (root / "snapshot/tables/diffusion_results.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    colors = {"1729": "#00687a", "2718": "#bf4f1a", "3141": "#7846a3"}
    fig, axes = plt.subplots(2, 3, figsize=(11, 6), layout="constrained")
    output = []
    for i, model in enumerate(["mace", "chgnet"]):
        for j, temp in enumerate(["600", "700", "800"]):
            ax = axes[i, j]
            group = [r for r in rows if r["reference_id"] == "qi_zig2" and r["model"] == model
                     and r["temperature_K"] == temp and r["status"] == "released_per_seed"]
            assert len({r["seed"] for r in group}) == len(group) >= 2
            low, high = (20, 50) if (model, temp) == ("chgnet", "700") else (10, 25)
            ax.axvspan(low, high, color="#dce8ed", label="Fit interval")
            for row in group:
                qc = Path(row["qc"])
                series = np.loadtxt(qc.with_name("msd.csv"), delimiter=",", skiprows=1)
                windows = json.loads(qc.with_name("transport.json").read_text())["windows"]["li_msd_A2"]
                assert windows[1]["lag_ps"] == [low, high]
                d = float(row["D_cm2_s"])
                alpha = windows[1]["log_slope"]
                diff = max(abs(w["candidate_D_cm2_per_s"]/d - 1) for w in windows)
                assert .8 <= alpha <= 1.2 and diff <= .3
                output.append([row["run_id"], low, high, d, alpha, diff])
                seed = row["seed"]
                ax.plot(series[:, 0], series[:, 2], lw=1.6, color=colors[seed], label=seed)
            ax.set_xlim(0, 1.2*high)
            ax.set_ylim(0, max(line.get_ydata()[:120*high+1].max() for line in ax.lines)*1.06)
            ax.set_title(f"{model.upper()}   {temp} K")
            if i == 1:
                ax.set_xlabel("Lag (ps)")
            if j == 0:
                ax.set_ylabel("Li MSD (Å²)")
            ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.savefig((out or root) / "core_msd.svg")
    with ((out or root) / "windows.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("id low_ps high_ps D_cm2_s alpha max_relative_window_shift".split())
        writer.writerows(output)
    print(len(output), min(r[-2] for r in output), max(r[-2] for r in output), max(r[-1] for r in output))


if __name__ == "__main__":
    main()
