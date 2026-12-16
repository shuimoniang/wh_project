"""Re-evaluate E/F for unlabelled initial frames, never overwrite trajectories."""
import sys
from pathlib import Path

import numpy as np
from ase.io import read

from .smoke_models import calculator, device_info

device = sys.argv[1]
print(device_info("m3gnet", device))
calc = calculator("m3gnet", None, device=device)
for temp in (list(map(int, sys.argv[2:])) or (900, 800, 648, 700)):
    stage = "pilot" if temp == 900 else "production"
    stem = "beta_li3ps4" if temp == 648 else "qi_zig2"
    path = Path(f"results/{stage}/{stem}_{temp}K_m3gnet_1729/chunk-000000500/trajectory.traj")
    a = read(path,index=0)
    a.calc = calc
    with open(f"results/recheck/initial-{temp}-{device}.npz", "xb") as f:
        np.savez(f, positions=a.positions, cell=a.cell.array, numbers=a.numbers,
                 energy=a.get_potential_energy(), forces=a.get_forces())
