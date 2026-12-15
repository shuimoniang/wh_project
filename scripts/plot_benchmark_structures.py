import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from ase.data import atomic_numbers
from ase.data.colors import jmol_colors
from ase.io import read
from ase.visualize.plot import plot_atoms
from matplotlib.lines import Line2D


def main():
    parser = argparse.ArgumentParser(description="Project the three benchmark input cells from ASE-readable structures")
    parser.add_argument("crysf", type=Path)
    parser.add_argument("zig2", type=Path)
    parser.add_argument("beta", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    structures = (
        (args.crysf, "LGPS · CrySF 650 K"),
        (args.zig2, "LGPS · Qi Zig_2"),
        (args.beta, "β-Li₃PS₄ · 648 K"),
    )
    figure, axes = plt.subplots(1, len(structures), figsize=(9.5, 3.8))
    for (source, label), axis in zip(structures, axes):
        atoms = read(source)
        plot_atoms(atoms, ax=axis, radii=0.36, rotation="-14x,20y,8z", show_unit_cell=2)
        axis.set_title(f"{label}\n{len(atoms)} atoms", fontsize=11)
        axis.set_axis_off()
    handles = [
        Line2D([], [], marker="o", linestyle="none", color=jmol_colors[atomic_numbers[element]], label=element)
        for element in ("Li", "Ge", "P", "S")
    ]
    figure.legend(handles=handles, loc="lower center", ncol=len(handles), frameon=False)
    figure.tight_layout(rect=(0, 0.08, 1, 1))
    figure.savefig(args.output, bbox_inches="tight")


if __name__ == "__main__":
    main()
