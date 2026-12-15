import argparse
from itertools import islice
from pathlib import Path

import ase
import numpy as np
from ase.data import atomic_numbers
from ase.geometry.rdf import get_rdf

from .analyze_transport import trajectory_frames


def partial_rdf(frame, element, partner, rmax, bins, distances=None):
    if ase.__version__ != "3.26.0":
        raise ValueError("The partial RDF normalization was verified for ASE 3.26.0")
    if element == partner or not frame.pbc.all():
        raise ValueError("Expected distinct species in a fully periodic cell")
    counts = [np.count_nonzero(frame.numbers == number) for number in (element, partner)]
    if not all(counts):
        raise ValueError("Both RDF species must be present")
    rdf, radii = get_rdf(frame, rmax, bins, distance_matrix=distances, elements=(element, partner))
    return rdf * (len(frame) / counts[1]), radii


def main():
    parser = argparse.ArgumentParser(description="Calculate fixed-cell Li/Ge/P–S RDFs using ASE")
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--skip-frames", type=int, default=0)
    parser.add_argument("--stop-frame", type=int)
    parser.add_argument("--stride", type=int, default=1)
    parser.add_argument("--rmax", type=float, default=4.0)
    parser.add_argument("--bins", type=int, default=80)
    args = parser.parse_args()
    frames = islice(trajectory_frames(args.trajectory), args.skip_frames, args.stop_frame, args.stride)
    initial = None
    rdf_sum = None
    count = 0
    for frame in frames:
        if initial is None:
            initial = frame
            centers = [name for name in ("Li", "P", "Ge") if atomic_numbers[name] in frame.numbers]
            if not centers:
                raise ValueError("Trajectory has no supported cations")
            rdf_sum = np.zeros((len(centers), args.bins))
        if not (
            np.array_equal(frame.numbers, initial.numbers)
            and np.array_equal(frame.pbc, initial.pbc)
            and np.allclose(frame.cell, initial.cell, atol=1e-7, rtol=0)
        ):
            raise ValueError("RDF averaging requires a fixed composition, ordering, PBC and cell")
        distances = frame.get_all_distances(mic=True)
        for index, name in enumerate(centers):
            rdf, radii = partial_rdf(
                frame, atomic_numbers[name], atomic_numbers["S"], args.rmax, args.bins, distances
            )
            rdf_sum[index] += rdf
        count += 1
    if count == 0:
        raise ValueError("No selected trajectory frames")
    if args.stop_frame is not None and count != len(range(args.skip_frames, args.stop_frame, args.stride)):
        raise ValueError("Trajectory ended before all requested RDF samples were available")
    with args.output.open("x") as output:
        np.savetxt(
            output,
            np.column_stack([radii, np.full_like(radii, count), (rdf_sum / count).T]),
            delimiter=",",
            header=",".join(["r_A", "sampled_frames", *(f"g_{name}_S" for name in centers)]),
            comments="",
        )


if __name__ == "__main__":
    main()
