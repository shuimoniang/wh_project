"""Validate 10 ps equilibration before continuing to production."""
import sys,json
from pathlib import Path
import numpy as np
from ase.io import read
sys.path[:0]=['../github-latest','../round2']
from scripts.qualify_production import read_positions,structure_diagnostics
def check(folder):
    temps=[]
    for end in range(500,10001,500):
        chunk=folder/f'chunk-{end:09d}'
        meta=json.loads((chunk/'chunk.json').read_text())
        assert meta['start_step']==end-500 and meta['end_step']==end and len(meta['temperature_K'])==50
        temps.extend(meta['temperature_K'])
        with np.load(chunk/'thermostat.npz') as state:
            for field in ['eta','p_eta']:
                assert state[field].shape==(3,) and np.isfinite(state[field]).all()
        last=read(chunk/'trajectory.traj')
        assert last.has('momenta') and np.isclose(last.get_temperature(),temps[-1])
    frame,x=read_positions(folder,'continuous',1001)
    if json.loads((folder/'run.json').read_text())['seed']!=1729:
        from ase.md.velocitydistribution import MaxwellBoltzmannDistribution,Stationary
        ref=read('../github-latest/data/qi_zig2_relaxed.cif')
        MaxwellBoltzmannDistribution(ref,temperature_K=900,rng=np.random.default_rng(json.loads((folder/'run.json').read_text())['seed']))
        Stationary(ref)
    else: ref=read('../round2/runs/qi_zig2_900K_dp_1729/chunk-000000500/trajectory.traj',0)
    assert np.array_equal(frame.numbers,ref.numbers) and np.allclose(frame.cell,ref.cell)
    assert np.allclose(frame.positions,ref.positions) and np.allclose(frame.get_momenta(),ref.get_momenta())
    max_step=np.linalg.norm(np.diff(x,axis=0),axis=2).max()
    structure=structure_diagnostics(frame,x,0,10)
    result=dict(folder=str(folder),mean_K=np.mean(temps),second_half_K=np.mean(temps[500:]),max_10fs_A=max_step,**structure)
    print(json.dumps(result,indent=2))
    assert max_step<1.5 and np.isfinite(temps).all() and abs(result['second_half_K']/900-1)<.05
    assert not structure['structural_risk_flag']
if __name__=='__main__': check(Path(sys.argv[1]))
