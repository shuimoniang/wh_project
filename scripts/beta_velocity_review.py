"""Finite-window consistency check only. No phase or D release decisions."""
import csv
import json
from pathlib import Path
import numpy as np
from ase.io import ulm
from ase.data import atomic_masses
from ase import units
from scipy.integrate import cumulative_trapezoid
from .analyze_green_kubo import tracer_vacf

def analyze(path,out):
    q=json.loads(path.read_text())
    run=Path(q['run'])
    meta=json.loads((run/'run.json').read_text())
    if (meta['step_fs'],meta['stride'],meta['chunk'],q['total_steps'],q['equilibration_steps'])!=(1,10,500,110000,10000):
        raise ValueError(path)
    momentum=[]
    for step in range(10000,110001,500):
        with ulm.open(run/f'chunk-{step:09d}'/'trajectory.traj') as frames:
            if not momentum:
                numbers=frames[0].numbers
                masses=frames[0].get('masses',atomic_masses[numbers])
            if len(frames)!=50 or not np.array_equal(numbers,frames[0].numbers):
                raise ValueError(step)
            momentum.extend(frames[j].momenta for j in range(49 if step==10000 else 0,50))
    v=np.asarray(momentum)*units.fs*1000/masses[:,None]
    if not np.isfinite(v).all() or len(v)!=10001:
        raise ValueError(path)
    curve=np.genfromtxt(path.with_name('msd.csv'),delimiter=',',names=True)
    short=(curve['li_msd_A2'][300]-curve['li_msd_A2'][100])/2*1e-4/6
    for i,segment in enumerate([v,*np.array_split(v,3)]):
        for k in ([1,2,3] if not i else [1]):
            vac=tracer_vacf(segment[::k],numbers==3,masses)
            dt=.01*k
            n=round(3/dt)+1
            t=np.arange(n)*dt
            curves=[cumulative_trapezoid(a[:n],t,initial=0)*1e-4/3 for a in vac]
            np.savetxt(out/f'{run.name}_block{i}_{10*k}fs.csv',np.column_stack([t,*curves]),delimiter=',',header='lag_ps,framework_cm2_s,lab_cm2_s',comments='')
            means=[np.mean(a[t>=1]) for a in curves]
            msd=q['candidate_D_cm2_s'] if not i else q['blocks'][i-1]['D_candidate_cm2_s']
            yield [run.name,i,10*k,msd,short if not i else None,*means,*[curves[0][round(x/dt)] for x in (1,2,3)],q['structure_diagnostic']['structural_risk_flag']]

if __name__=='__main__':
    out=Path('results/beta_velocity')
    out.mkdir(exist_ok=True)
    with (out/'summary.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow('run block cadence_fs msd_candidate_cm2_s msd_secant_1_3_cm2_s gk_mean_1_3_cm2_s lab_mean_1_3_cm2_s nearest1ps nearest2ps nearest3ps risk'.split())
        for path in sorted(Path('results/production_qc').glob('beta*/production_qc.json')):
            w.writerows(analyze(path,out))
            f.flush()
