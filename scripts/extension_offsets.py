"""Compare the registered 10 ps grid with translations in each half and full run."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions
from .displacement_offsets import counts


def review(qc):
    data = json.loads(qc.read_text())
    run = Path(data["run"])
    meta = json.loads((run/"run.json").read_text())
    if (run.name, data["total_steps"], data["equilibration_steps"], meta["coordinate_mode"],
            meta["step_fs"], meta["stride"]) != (qc.parent.name, 210000, 10000, "continuous", 1, 10):
        raise ValueError(run)
    frame, pos = read_positions(run, "continuous", 21001)
    expected = data["long_range_fraction_per_10ps"]
    for label, start, stop in (("first", 0, 10), ("second", 10, 20), ("full", 0, 20)):
        positions = pos[(start+1)*1000:(stop+1)*1000+1]
        original, hits = counts(frame, positions, windows=stop-start)
        np.testing.assert_allclose(original, expected[start:stop])
        yield [run.name, label, len(original), sum(original >= .25), len(original)-1,
               sum(hits >= 2), min(hits), np.median(hits), max(hits)]


def main(paths):
    writer = csv.writer(sys.stdout)
    writer.writerow("id segment windows registered_hits shifted_windows offsets_ge2_of_1000 min median max".split())
    seen = set()
    for path in paths:
        if path.parent.name in seen:
            raise ValueError("Duplicate extension")
        seen.add(path.parent.name)
        writer.writerows(review(path))


if __name__ == "__main__":
    main(map(Path, sys.argv[1:]))
