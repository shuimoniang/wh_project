"""Compare structural order and tracer motion in disjoint beta-Li3PS4 intervals."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .review_hot_windows import windows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("seeds", type=int, nargs="+")
    parser.add_argument("--temperature", type=int, choices=(498, 548, 573, 598, 648), default=648)
    parser.add_argument("--model", choices=("mace", "chgnet", "m3gnet"), default="mace")
    args = parser.parse_args()
    if len(set(args.seeds)) != len(args.seeds):
        parser.error("Repeated seed")
    root = Path(f"results/recheck/beta{args.temperature}")
    root.mkdir(parents=True, exist_ok=True)
    tag = "windows_" + "_".join(map(str, args.seeds))
    if args.model != "mace":
        tag = args.model + "_" + tag
    fig, axes = plt.subplots(3, 1, figsize=(7, 6), sharex=True, layout="constrained")
    with (root / (tag + ".csv")).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("id start_ps end_ps mean_K order exchange_ps risk framework_2ps_A2 li_2ps_A2".split())
        for seed in args.seeds:
            key = f"beta_li3ps4_{args.temperature}K_{args.model}_{seed}"
            run = Path("results/gpu_runs")/key
            if not (run/"run.json").is_file():
                run = Path("results/production")/key
            rows = list(windows(run, args.temperature))
            assert len(rows) == 10
            writer.writerows(rows)
            print(seed, np.round([r[4] for r in rows], 3), sum(r[6] for r in rows))
            for ax, idx in zip(axes, (4, 7, 8)):
                ax.plot([r[1]-5 for r in rows], [r[idx] for r in rows], "o-", label=str(seed))
    axes[0].axhline(.35, ls="--", color="gray")
    axes[0].legend(frameon=False, ncol=len(args.seeds))
    for ax, label in zip(axes, ("Framework order", "Framework MSD (Å²)", "Li MSD (Å²)")):
        ax.set_ylabel(label)
        ax.set_ylim(bottom=0)
    axes[-1].set_xlabel("Production time (ps), 10 ps bins, MSD at 2 ps lag")
    fig.savefig(root / (tag + ".svg"))


if __name__ == "__main__":
    main()
