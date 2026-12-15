import argparse
import csv
from pathlib import Path

import numpy as np
from ase.io import read, write


def main():
    parser = argparse.ArgumentParser(description="Build the ordered beta-Li3PS4 reference cells")
    parser.add_argument("ordered_cif", type=Path)
    parser.add_argument("unstrained_table", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prototype = read(args.ordered_cif).repeat((1, 2, 2))
    if prototype.get_chemical_formula() != "Li48P16S64" or not prototype.pbc.all():
        raise ValueError("Expected the stoichiometric 128-atom Pnma supercell")
    cells = {}
    with args.unstrained_table.open() as stream:
        for row in csv.DictReader(stream):
            temperature = int(row["temperature_K"])
            lengths = tuple(float(row[field]) for field in ("a_A", "b_A", "c_A"))
            if cells.setdefault(temperature, lengths) != lengths:
                raise ValueError(f"Inconsistent zero-strain cell at {temperature} K")
    args.output.mkdir(parents=True, exist_ok=False)
    for temperature, lengths in sorted(cells.items()):
        structure = prototype.copy()
        structure.set_cell(np.diag(lengths), scale_atoms=True)
        structure.info["target_temperature_K"] = temperature
        distances = structure.get_all_distances(mic=True)
        nearest = distances[np.triu_indices(len(structure), 1)].min()
        write(args.output / f"beta_li3ps4_{temperature}K.extxyz", structure)
        print(temperature, structure.get_chemical_formula(), lengths, f"nearest={nearest:.4f} A")


if __name__ == "__main__":
    main()
