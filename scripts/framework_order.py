import argparse
import json
from itertools import islice, product
from pathlib import Path

import numpy as np
from ase.data import atomic_numbers

from .analyze_transport import trajectory_frames


def intensity(fractional, miller):
    amplitude = np.exp(2j * np.pi * (fractional @ miller.T)).mean(axis=0)
    return abs(amplitude)**2


def strong_vectors(fractional):
    miller = np.array([
        index for index in product(range(-4, 5), repeat=3)
        if next((entry for entry in index if entry != 0), 0) > 0
    ])
    starting = intensity(fractional, miller)
    peaks = np.argsort(starting)[-8:][::-1]
    return miller[peaks], starting[peaks]


def main():
    parser = argparse.ArgumentParser(description="Track coherent framework ordering at the initial strong reciprocal vectors")
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--stop-frame", type=int, required=True)
    parser.add_argument("--stride", type=int, default=10)
    parser.add_argument("--element", choices=sorted(atomic_numbers), help="Analyze one framework sublattice")
    args = parser.parse_args()
    if min(args.stride, args.stop_frame) <= 0:
        parser.error("Frame stop and stride must be positive")
    frames = iter(islice(trajectory_frames(args.trajectory), 0, args.stop_frame, args.stride))
    first = next(frames, None)
    if first is None or not first.pbc.all():
        raise ValueError("Expected a periodic trajectory")
    mask = first.numbers != 3
    if args.element:
        mask &= first.numbers == atomic_numbers[args.element]
    if not mask.any():
        raise ValueError("The selected framework sublattice has no atoms")
    miller, starting = strong_vectors(first.get_scaled_positions(wrap=True)[mask])
    rows = [np.r_[0., 1., np.ones(len(miller))]]
    for index, frame in enumerate(frames, 1):
        if not (
            np.array_equal(first.numbers, frame.numbers)
            and np.array_equal(first.pbc, frame.pbc)
            and np.allclose(first.cell, frame.cell, rtol=0, atol=1e-7)
        ):
            raise ValueError("Atomic ordering, PBC and cell must remain fixed")
        coherent = intensity(frame.get_scaled_positions(wrap=True)[mask], miller)
        rows.append(np.r_[index * args.stride, coherent.sum() / starting.sum(), coherent / starting])
    if len(rows) != len(range(0, args.stop_frame, args.stride)):
        raise ValueError("Requested frames unavailable")
    args.output.mkdir(parents=True, exist_ok=False)
    np.savetxt(
        args.output / "framework_order.csv", rows, delimiter=",", comments="",
        header="frame,coherent_ratio," + ",".join(
            f"hkl_{hh}_{kk}_{ll}" for hh, kk, ll in miller
        ),
    )
    (args.output / "framework_order.json").write_text(json.dumps({
        "input": str(args.trajectory),
        "stop_frame_exclusive": args.stop_frame,
        "sample_stride_frames": args.stride,
        "framework_atom_count": int(mask.sum()),
        "element": args.element,
        "first_frame_miller_indices": miller.tolist(),
        "first_frame_unweighted_motif_intensities": starting.tolist(),
        "measure": "sum of eight initial framework intensities relative to frame zero",
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
