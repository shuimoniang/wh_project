"""Build evidence for one full beta-Li3PS4 trajectory without assigning a verdict."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions
from .audit_initial_states import check
from .beta_sublattice import analyze
from .direct_msd_check import verify
from .production_local import review


def ion_statistics(positions, numbers, masses, lag):
    framework = numbers != 3
    shift = positions[lag:] - positions[:-lag]
    center = np.average(shift[:, framework], axis=1, weights=masses[framework])
    delta = shift[:, ~framework] - center[:, None]
    d2 = np.sum(delta**2, axis=-1)
    return d2.mean(axis=0), (d2 >= 25).mean(axis=0)


def evidence(qc, out):
    record = json.loads(qc.read_text())
    run = Path(record["run"])
    manifest = run / "run.json"
    if not run.name.startswith("beta_li3ps4_") or run.name != qc.parent.name:
        raise ValueError(run)
    check(manifest)
    direct = verify(qc)
    frame, pos = read_positions(run, "continuous")
    if len(pos) != 11001 or (frame.numbers == 3).sum() != 48:
        raise ValueError(run)
    out.mkdir(parents=True, exist_ok=False)
    summary = {"run": run.name, "numeric": record["status"], **record["structure_diagnostic"]}
    sub = analyze(qc)
    summary.update(P_order=sub[2], S_order=sub[3], P_max_span_A=sub[5])
    local, = review(qc, out)
    summary.update(shell_retained=local[2], rotation_deg=local[3], peak_A=local[4])
    with (out / "ions.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["lag_ps", "atom_index", "mean_square_A2", "fraction_at_least_5A"])
        for lag in (10, 20, 25):
            means, long = ion_statistics(pos[1000:], frame.numbers, frame.get_masses(), lag*100)
            target, = [r[3] for r in direct if r[1] == lag]
            np.testing.assert_allclose(means.mean(), target, rtol=1e-10)
            writer.writerows((lag, *r) for r in zip(np.flatnonzero(frame.numbers == 3), means, long))
            summary[f"lag_{lag}ps"] = dict(msd_A2=means.mean(), median_A2=np.median(means),
                top_five_share=np.sort(means)[-5:].sum()/means.sum(), fraction_ge5A=long.mean())
    (out / "diagnostics.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("qc", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    evidence(args.qc, args.out)
