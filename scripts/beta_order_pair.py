"""Show disjoint 10 ps framework order for two complete beta cohorts."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .beta_chgnet_order import collect
from .summarize_diffusion import read_csv


def matrix(base, model):
    rows = list(collect(base, model))
    expected = [(t, str(seed)) for t in (498, 548, 573, 598, 648) for seed in (1729, 2718, 3141)]
    if [(r[0], r[1]) for r in rows] != expected:
        raise ValueError("Require all fifteen unique conditions in temperature and seed order")
    values = []
    for t, seed, *_, path in rows:
        key = f"beta_li3ps4_{t}K_{model}_{seed}"
        values.append([float(w["order"]) for w in read_csv(path) if w["id"] == key])
    data = np.asarray(values)
    if data.shape != (15, 10) or not np.isfinite(data).all():
        raise ValueError(model)
    return data, [f"{t} K   {s}" for t, s in expected]


def draw(base, out):
    if out.exists():
        raise FileExistsError(out)
    fig, axes = plt.subplots(1, 2, figsize=(10, 6), sharey=True, layout="constrained")
    for ax, model, title in zip(axes, ("chgnet", "m3gnet"), ("CHGNet", "M3GNet")):
        data, labels = matrix(base, model)
        below = (data < .35).sum()
        print(model, below, data.min(), data.max())
        im = ax.imshow(data, vmin=0, vmax=max(.35, data.max()), cmap="viridis", aspect="auto")
        ax.set_yticks(range(15), labels)
        ax.set_xticks(range(10), range(5, 100, 10))
        ax.set_xlabel("Production time (ps), 10 ps bin centers")
        ax.set_title(f"{title}    {below}/150 below 0.35")
        for y in (2.5, 5.5, 8.5, 11.5):
            ax.axhline(y, color="white", lw=1.5)
    maximum = max(ax.images[0].get_clim()[1] for ax in axes)
    for ax in axes:
        ax.images[0].set_clim(0, maximum)
    fig.colorbar(im, ax=axes, label="Framework coherence ratio")
    fig.suptitle("β-Li₃PS₄   |   100 ps per seed", fontsize=15)
    fig.savefig(out)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    draw(args.base, args.out)
