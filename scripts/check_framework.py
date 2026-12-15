import argparse
from itertools import chain, islice
from pathlib import Path

import numpy as np
from ase.geometry import get_distances

from .analyze_transport import trajectory_frames


def sulfur_shells(frame):
    centers = np.isin(frame.numbers, [15, 32])
    sulfur = frame.numbers == 16
    if not centers.any() or sulfur.sum() < 5:
        raise ValueError("Expected P/Ge centers and at least five S atoms")
    _, distances = get_distances(
        frame.positions[centers], frame.positions[sulfur], frame.cell, frame.pbc
    )
    order = np.argsort(distances, axis=1)
    return order[:, :4], np.take_along_axis(distances, order[:, :5], axis=1)


def main():
    parser = argparse.ArgumentParser(description="Check P/Ge sulfur-shell identity and separation")
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frames", type=int)
    args = parser.parse_args()
    if args.frames is not None and args.frames < 1:
        parser.error("--frames must be positive")

    frames = iter(islice(trajectory_frames(args.trajectory), args.frames))
    initial = next(frames, None)
    if initial is None:
        raise ValueError("No committed trajectory frames")
    reference, _ = sulfur_shells(initial)
    species = initial.numbers[np.isin(initial.numbers, [15, 32])]
    steps = []
    for step, frame in enumerate(chain((initial,), frames)):
        if not np.array_equal(frame.numbers, initial.numbers):
            raise ValueError("Atomic index order changed")
        neighbors, distances = sulfur_shells(frame)
        matching = (neighbors[:, :, None] == reference[:, None, :]).any(axis=2)
        for atomic_number, label in ((15, "P"), (32, "Ge")):
            indices = species == atomic_number
            if indices.any():
                steps.append((
                    step, label, int(indices.sum()), np.mean(matching[indices]),
                    np.mean(distances[indices, :4]), np.max(distances[indices, 3]),
                    np.min(distances[indices, 4] - distances[indices, 3]),
                ))
    with args.output.open("x") as stream:
        stream.write("frame,center,centers,fraction_initial_neighbors,mean_first_four_A,max_fourth_A,min_fifth_minus_fourth_A\n")
        for row in steps:
            stream.write(",".join(str(value) for value in row) + "\n")


if __name__ == "__main__":
    main()
