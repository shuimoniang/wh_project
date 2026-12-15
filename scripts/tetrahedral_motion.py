import argparse
import csv
from itertools import islice
from pathlib import Path

import numpy as np
from ase.geometry import find_mic
from scipy.spatial.transform import Rotation

from .analyze_transport import trajectory_frames
from .check_framework import sulfur_shells


def bond_vectors(frame, centers, ligands):
    relative = frame.positions[ligands] - frame.positions[centers, None, :]
    vectors, distances = find_mic(relative.reshape(-1, 3), frame.cell, frame.pbc)
    return vectors.reshape(relative.shape), distances.reshape(ligands.shape)


def main():
    parser = argparse.ArgumentParser(description="Track rotations and angular distortion of initial P/Ge–S tetrahedra")
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--stride", type=int, default=1)
    args = parser.parse_args()
    if args.frames < 2 or not 0 < args.stride < args.frames:
        parser.error("At least two trajectory frames are required")

    frames = list(islice(trajectory_frames(args.trajectory), 0, args.frames, args.stride))
    indices = range(0, args.frames, args.stride)
    if len(frames) != len(indices):
        parser.error("The trajectory is shorter than requested")
    first = frames[0]
    centers = np.flatnonzero(np.isin(first.numbers, [15, 32]))
    sulfur = np.flatnonzero(first.numbers == 16)
    neighbors, _ = sulfur_shells(first)
    ligands = sulfur[neighbors]
    initial, lengths = bond_vectors(first, centers, ligands)
    unit_initial = initial / lengths[..., None]
    first_vertex, second_vertex = np.triu_indices(4, 1)

    def angles(unit):
        dot = np.sum(unit[:, first_vertex] * unit[:, second_vertex], axis=-1)
        return np.degrees(np.arccos(np.clip(dot, -1, 1)))

    initial_angles = angles(unit_initial)
    with args.output.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["frame", "center_index", "element", "rotation_deg", "angular_rmsd_deg", "bond_length_rmsd_A",
                         "initial_shell_retained"])
        for index, frame in zip(indices, frames):
            if not np.array_equal(frame.numbers, first.numbers):
                raise ValueError("Atomic index order changed")
            current, _ = sulfur_shells(frame)
            retained = np.all(np.sort(current, axis=1) == np.sort(neighbors, axis=1), axis=1)
            vectors, sizes = bond_vectors(frame, centers, ligands)
            unit = vectors / sizes[..., None]
            rms_angle = np.sqrt(np.mean((angles(unit) - initial_angles) ** 2, axis=1))
            rms_length = np.sqrt(np.mean((sizes - lengths) ** 2, axis=1))
            for position, center in enumerate(centers):
                if not retained[position]:
                    writer.writerow([index, center, frame[center].symbol, "", "", "", False])
                    continue
                rotation, _ = Rotation.align_vectors(unit[position], unit_initial[position])
                writer.writerow([index, center, frame[center].symbol, np.degrees(rotation.magnitude()),
                                 rms_angle[position], rms_length[position], True])


if __name__ == "__main__":
    main()
