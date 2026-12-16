"""Equal-seed PS4 center and orientation controls for beta-Li3PS4 at 598 K."""
import csv
from pathlib import Path
import sys

import numpy as np

from .beta_registry import analyze


def compare(out):
    with (out/"geometry598.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow("model production_ps observed centers_only internal_only centers_rigid residual_A".split())
        for model in ("mace", "chgnet", "m3gnet"):
            run = Path("results/gpu_runs")/f"beta_li3ps4_598K_{model}_1729"
            data = list(analyze(run))
            writer.writerows([model, *row] for row in data)
            print(model, np.median(data, axis=0))


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
