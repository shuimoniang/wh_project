"""Report differences; this is not an automatic scientific acceptance gate."""
import sys,json
from pathlib import Path
import numpy as np
from ase.io import read
run=Path(sys.argv[1])
meta=json.loads((run/'smoke.json').read_text())
ref=Path('results/smoke')/meta['model']
original,current=[read(p/'smoke.traj',index=0) for p in (ref,run)]
np.testing.assert_array_equal(original.numbers,current.numbers)
np.testing.assert_allclose(original.positions,current.positions,atol=1e-7,rtol=0)
np.testing.assert_allclose(original.cell.array,current.cell.array,atol=1e-7,rtol=0)
np.testing.assert_array_equal(original.pbc,current.pbc)
diff=current.get_forces()-original.get_forces()
print(json.dumps(dict(model=meta['model'],device=meta.get('device','cpu'),
    energy_difference_eV_atom=(current.get_potential_energy()-original.get_potential_energy())/len(current),
    force_component_RMSE_eV_A=float(np.sqrt(np.mean(diff**2))),force_max_abs_eV_A=float(abs(diff).max()),
    seconds_per_step=meta['elapsed_seconds_including_trajectory_writes']/meta['timed_steps']),allow_nan=False))
