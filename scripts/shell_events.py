"""Trace sulfur-neighbor identity changes at the saved cadence and the QC cadence."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions
from .check_framework import sulfur_shells
from .experiment_inventory import completed_steps


def events(mask):
    jumps = np.diff(np.r_[0, mask.astype(int), 0])
    return zip(np.flatnonzero(jumps == 1), np.flatnonzero(jumps == -1))


def inspect(run, target=110000):
    if target not in (110000, 210000) or completed_steps(run) != target:
        raise ValueError(run)
    meta = json.loads((run/"run.json").read_text())
    if meta["step_fs"] * meta["stride"] != 10:
        raise ValueError("Expected 10 fs cadence")
    frame, positions = read_positions(run, meta["coordinate_mode"], target//10+1)
    s = np.flatnonzero(frame.numbers == 16)
    centers = np.flatnonzero(np.isin(frame.numbers, [15,32]))
    initial = np.sort(s[sulfur_shells(frame)[0]],axis=1)
    shells, gaps = [], []
    for pos in positions[1000:]:
        frame.set_positions(pos)
        ids, distances = sulfur_shells(frame)
        shells.append(np.sort(s[ids],axis=1))
        gaps.append(distances[:,4] - distances[:,3])
    shells = np.array(shells)
    gaps = np.array(gaps)
    for stride in (1,5):
        for i,atom in enumerate(centers):
            observed = shells[::stride,i]
            mask = np.any(observed != initial[i],axis=1)
            for a,b in events(mask):
                segment = observed[a:b]
                unique, counts = np.unique(segment, axis=0, return_counts=True)
                mode = unique[np.argmax(counts)]
                yield [run.name, stride*10, atom, frame[atom].symbol, 10+a*stride/100,
                       10+(b-1)*stride/100,(b-a-1)*stride/100,b<len(mask),len(unique),
                       "/".join(map(str,initial[i])),"/".join(map(str,mode)),counts.max()/(b-a),
                       np.median(gaps[::stride,i][a:b])]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("id cadence_fs atom_index species first_ps last_ps span_ps recovered n_sets initial_S mode_S mode_fraction median_r5_minus_r4_A".split())
    for path in sys.argv[1:]:
        writer.writerows(inspect(Path(path)))
