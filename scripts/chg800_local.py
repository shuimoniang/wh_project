"""Sample 200 ps CHGNet extensions at 1 ps cadence for local structure."""
import csv
import sys
from pathlib import Path

from .production_local import review


def main(out):
    out.mkdir()
    with (out/"local.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("run center retention median_rotation_deg peak_A peak_g".split())
        for seed in (1729, 2718, 3141):
            qc = Path("results/chg800_extension_qc")/f"qi_zig2_800K_chgnet_{seed}"/"production_qc.json"
            writer.writerows(review(qc, out, 210000))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
