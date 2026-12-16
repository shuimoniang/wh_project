"""Compare fixed Homma-site coverage with nonoverlapping periodic sphere volumes."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase.io import read
from scipy.spatial import cKDTree


def summarize(path):
    data = json.loads(path.read_text())
    cell = read(data["map_structure"])
    lengths = cell.cell.lengths()
    mapping = Path(data["sites"])
    centers = np.loadtxt(mapping)[:, 1:] % lengths
    nearest = cKDTree(centers, boxsize=lengths).query(centers, k=2)[0][:, 1].min()
    with mapping.with_name("site_types.csv").open() as stream:
        sites = {row["site"]: row["wyckoff"] for row in csv.DictReader(stream)}
    nli = int(sum(cell.numbers == 3))
    if (len(sites), nli, data["duration_fs"], data["skip_fs"], data["sample_fs"]) != (64,48,100000,10000,10):
        raise ValueError(path)
    for item in data["checks"]:
        radius = item["capture_radius_A"]
        if 2 * radius >= min(nearest, lengths.min()):
            raise ValueError("Reference spheres overlap")
        volume_fraction = len(sites) * 4 * np.pi * radius**3 / (3 * cell.get_volume())
        coverage = item["assignment_coverage"]
        counts = item["mean_ions_per_site"]
        np.testing.assert_allclose(sum(counts.values()), nli * coverage)
        means = [np.mean([counts[k] for k, label in sites.items() if label == site])
                 for site in ("8d", "4b", "4c")]
        yield [path.parent.name, radius, item["minimum_residence_fs"], coverage,
               volume_fraction, coverage/volume_fraction, *means, item["events"],
               item["lithium_ions_with_events"], item["events_per_li_ps"]]


if __name__ == "__main__":
    root = Path(sys.argv[1])
    files = sorted(root.glob("*/site_hops.json"))
    if len(files) != 6:
        raise ValueError("Six seed runs required")
    with (root/"summary.csv").open("x") as stream:
        writer = csv.writer(stream)
        writer.writerow("run radius_A dwell_fs coverage sphere_volume_fraction enrichment ions_per_8d ions_per_4b ions_per_4c transitions ions_with_events events_per_li_ps".split())
        for path in files:
            writer.writerows(summarize(path))
