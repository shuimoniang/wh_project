"""Disjoint 10 ps structural diagnostics on each available production prefix."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from .analyze_transport import read_positions, transport_curves
from .experiment_inventory import completed_steps
from .qualify_production import temperatures, structure_diagnostics


def windows(path, temperature=900, target=110000):
    meta = json.loads((path/"run.json").read_text())
    if (meta["step_fs"], meta["stride"], meta["temperature_K"]) != (1, 10, temperature):
        raise ValueError(path)
    end = min(target, completed_steps(path)) // 10000 * 10000
    if end < 20000:
        return
    frame, pos = read_positions(path, meta["coordinate_mode"], end//10+1)
    for start in range(10000,end,10000):
        segment = pos[start//10:start//10+1001]
        diag = structure_diagnostics(frame, np.concatenate(([frame.positions],segment)), 1, 10)
        curves = transport_curves(segment,frame.numbers==3,frame.get_masses(),frame.cell.array)
        t = temperatures(path,10,start,start+10000)
        yield [path.name, start/1000, start/1000+10, t.mean(),diag["median_framework_coherent_ratio"],
               diag["max_persistent_shell_change_ps"],diag["structural_risk_flag"],
               curves["framework_msd_A2"][200],curves["li_msd_A2"][200]]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("id start_ps end_ps mean_K order exchange_ps risk framework_2ps_A2 li_2ps_A2".split())
    for root in ("production","gpu_runs"):
        for path in sorted((Path("results")/root).glob("qi_zig2_900K_*/run.json")):
            writer.writerows(windows(path.parent))
