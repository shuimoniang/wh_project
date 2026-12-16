"""Geometric controls for S ordering in intact PS4 groups. No dynamics inferred."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.transform import Rotation

from .check_framework import sulfur_shells
from .framework_order import intensity, strong_vectors
from .production_local import sample
from .tetrahedral_motion import bond_vectors


def rigid_vectors(initial, current):
    return np.stack([Rotation.align_vectors(b, a)[0].apply(a) for a, b in zip(initial, current)])


def analyze(run):
    first = sample(run, 0)
    p = np.flatnonzero(first.numbers == 15)
    sulfur = np.flatnonzero(first.numbers == 16)
    shells = np.sort(sulfur_shells(first)[0])
    ligands = sulfur[shells]
    np.testing.assert_array_equal(np.sort(ligands.ravel()), sulfur)
    v0, _ = bond_vectors(first, p, ligands)
    center0 = first.positions[p, None]
    inv = np.linalg.inv(first.cell.array)
    peaks, baseline = strong_vectors(first.get_scaled_positions()[sulfur])

    def order(x):
        return intensity(x.reshape(-1, 3) @ inv, peaks).sum() / baseline.sum()

    np.testing.assert_allclose(order(center0 + v0), 1, atol=1e-10)
    for ps in range(1, 101):
        frame = sample(run, (10+ps)*1000)
        np.testing.assert_allclose(frame.cell.array, first.cell.array)
        if not np.array_equal(np.sort(sulfur_shells(frame)[0]), shells):
            raise ValueError(f"Changed neighbors in {run} at {ps} ps")
        v, _ = bond_vectors(frame, p, ligands)
        center = frame.positions[p, None]
        rigid = rigid_vectors(v0, v)
        actual = order(frame.positions[sulfur])
        np.testing.assert_allclose(actual, order(center + v), atol=1e-10)
        residual = np.sqrt(np.mean(np.sum((v-rigid)**2, axis=-1)))
        yield [ps, actual, order(center + v0), order(center0 + v), order(center + rigid), residual]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("seeds", nargs="+", type=int)
    parser.add_argument("--temperature", type=int, choices=(498, 548, 573, 598, 648), default=648)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if len(set(args.seeds)) != len(args.seeds):
        parser.error("Repeated seed")
    root = args.out or Path(f"results/recheck/beta{args.temperature}")
    root.mkdir(parents=True, exist_ok=True)
    tag = "registry_" + "_".join(map(str, args.seeds))
    fig, axes = plt.subplots(len(args.seeds), 1, figsize=(9, 3*len(args.seeds)),
                             layout="constrained", squeeze=False, sharex=True)
    with (root / (tag + ".csv")).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("seed production_ps observed centers_only internal_only centers_rigid residual_A".split())
        for seed, ax in zip(args.seeds, axes[:, 0]):
            data = np.array(list(analyze(Path(f"results/gpu_runs/beta_li3ps4_{args.temperature}K_mace_{seed}"))))
            writer.writerows([seed, *row] for row in data)
            for i, label in enumerate(["Observed", "P motion only", "Internal motion only",
                                       "P motion + rigid rotation"], 1):
                ax.plot(np.arange(5, 100, 10), np.median(data[:, i].reshape(10, 10), axis=1),
                        marker="o", label=label)
            ax.set(ylabel="S coherence", title=f"{args.temperature} K   MACE   seed {seed}", ylim=(0, 1.1))
            print(seed, np.median(data[:40, 1:], axis=0), np.median(data[40:, 1:], axis=0))
    axes[0, 0].legend(ncol=2, fontsize=8)
    axes[-1, 0].set_xlabel("Production time (ps), 10 ps medians")
    fig.savefig(root / (tag + ".svg"))


if __name__ == "__main__":
    main()
