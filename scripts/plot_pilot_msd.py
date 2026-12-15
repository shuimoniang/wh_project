import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot_panel(axis, path, title):
    data = np.genfromtxt(path, delimiter=",", names=True)
    lag = data["lag_ps"]
    axis.plot(lag, data["li_msd_A2"], label="Li total")
    axis.plot(lag, data["li_parallel_c_msd_A2"], label="Li along c")
    axis.plot(lag, data["li_perpendicular_c_msd_A2"], label="Li perpendicular to c")
    axis.plot(lag, data["framework_msd_A2"], label="Framework")
    axis.set(title=title, xlabel="Lag (ps)", ylabel=r"MSD ($\mathrm{\AA}^2$)")
    axis.grid(alpha=0.23)


def main():
    parser = argparse.ArgumentParser(description="Plot the two M3GNet pilot MSD snapshots")
    parser.add_argument("zig2_msd", type=Path)
    parser.add_argument("beta_msd", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    figure, axes = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
    plot_panel(axes[0], args.zig2_msd, "LGPS Zig_2 · 700 K")
    plot_panel(axes[1], args.beta_msd, "β-Li₃PS₄ · 648 K")
    axes[0].legend(frameon=False)
    figure.suptitle("M3GNet pilots · displacement relative to framework")
    figure.savefig(args.output, bbox_inches="tight")


if __name__ == "__main__":
    main()
