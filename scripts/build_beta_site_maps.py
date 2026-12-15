import argparse
import csv
from itertools import product
from pathlib import Path

import numpy as np
from ase.geometry import get_distances
from ase.io import read
from ase.spacegroup import Spacegroup


def main():
    parser = argparse.ArgumentParser(description="Expand Homma's beta-Li3PS4 lithium sites into each zero-strain supercell")
    parser.add_argument("prototype", type=Path)
    parser.add_argument("structures", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    tags = read(args.prototype, store_tags=True).info
    xyz = np.column_stack([tags[f"_atom_site_fract_{axis}"] for axis in "xyz"])
    group = Spacegroup(62)
    replication = np.array([1, 2, 2])
    origin_shift = np.array([0, 0, 0.5])
    sites, names = [], []
    for element, position, letter in zip(tags["_atom_site_type_symbol"], xyz, tags["_atom_site_wyckoff_label"]):
        if element != "Li":
            continue
        equivalent, _ = group.equivalent_sites([(position + origin_shift) % 1])
        name = f"{len(equivalent)}{'b' if letter == 'a' else letter}"
        for offset in product(*(range(axes) for axes in replication)):
            sites.extend((equivalent + offset) / replication)
            names.extend([name] * len(equivalent))
    names = np.asarray(names)
    if {name: int(sum(names == name)) for name in set(names)} != {"4b": 16, "4c": 16, "8d": 32}:
        raise ValueError("Expected 64 lithium sites across the three Wyckoff classes")
    identifiers = np.arange(1, len(sites) + 1)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "site_types.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["site", "wyckoff", "initial_occupancy"])
        writer.writerows(zip(identifiers, names, (names != "4c").astype(int)))

    for path in sorted(args.structures.glob("beta_li3ps4_*K.extxyz")):
        frame = read(path)
        centers = np.asarray(sites) @ frame.cell.array
        _, distances = get_distances(frame.positions[frame.numbers == 3], centers, frame.cell, frame.pbc)
        nearest = np.argmin(distances, axis=1)
        if set(nearest) != set(np.flatnonzero(names != "4c")) or np.max(np.min(distances, axis=1)) > 1e-6:
            raise ValueError(f"Li coordinates do not match the occupied sites in {path}")
        with (args.output / f"{path.stem}_sites.dat").open("x") as stream:
            np.savetxt(stream, np.column_stack([identifiers, centers]), fmt=["%d", "%.10f", "%.10f", "%.10f"],
                       header="site x_A y_A z_A")
        print(f"{path.stem}: 48 occupied Li sites aligned; 16 candidate 4c sites")


if __name__ == "__main__":
    main()
