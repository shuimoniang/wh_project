"""Diagnostic only: shift the 10 ps grid while keeping nine complete windows."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions


def counts(frame, pos, windows=10):
    if windows not in (10, 20) or len(pos) != windows*1000+1:
        raise ValueError("Expected specified production length at 10 fs cadence")
    li = frame.numbers == 3
    raw = pos[1000:] - pos[:-1000]
    drift = np.average(raw[:, ~li], axis=1, weights=frame.get_masses()[~li])
    frac = (np.linalg.norm(raw[:, li] - drift[:, None], axis=-1) >= 5).mean(axis=1)
    return frac[::1000], (frac[:-1].reshape(windows-1, 1000) >= .25).sum(axis=0)


def main():
    writer = csv.writer(sys.stdout)
    writer.writerow(["id", "original_of_10", "zero_of_9", "offsets_ge2_of_1000", "min", "median", "max"])
    for path in map(Path, sys.argv[1:]):
        qc = json.loads(path.read_text())
        frame, pos = read_positions(Path(qc["run"]), "continuous", 11001)
        original, hits = counts(frame, pos[1000:])
        np.testing.assert_allclose(original, qc["long_range_fraction_per_10ps"])
        writer.writerow([path.parent.name, sum(original >= .25), hits[0], sum(hits >= 2),
                         min(hits), np.median(hits), max(hits)])


if __name__ == "__main__":
    main()
