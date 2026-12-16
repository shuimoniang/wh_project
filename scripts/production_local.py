"""Sample completed production trajectories at 1 ps for local structure review."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase.io.trajectory import Trajectory
from scipy.spatial.transform import Rotation
from .tetrahedral_motion import bond_vectors
from .check_framework import sulfur_shells
from .framework_rdf import partial_rdf

def sample(run,step):
    end=max(500,step)
    folder=run/f'chunk-{end:09d}'
    meta=json.loads((folder/'chunk.json').read_text())
    if (meta['start_step'],meta['end_step'])!=(end-500,end):
        raise ValueError(folder)
    with Trajectory(folder/'trajectory.traj') as traj:
        if len(traj)!=50+(end==500):
            raise ValueError(folder)
        return traj[-1 if step else 0]

def review(qc,out,total_steps=110000):
    data=json.loads(qc.read_text())
    run=Path(data['run'])
    meta=json.loads((run/'run.json').read_text())
    if (meta['step_fs'],meta['stride'],data['total_steps'],data['equilibration_steps'])!=(1,10,total_steps,10000):
        raise ValueError(run)
    first=sample(run,0)
    centers=np.flatnonzero(np.isin(first.numbers,[15,32]))
    shell,_=sulfur_shells(first)
    ligands=np.flatnonzero(first.numbers==16)[shell]
    def units(frame):
        v,d=bond_vectors(frame,centers,ligands)
        return v/d[...,None]
    initial=units(first)
    groups={first[i].symbol:first.numbers[centers]==first.numbers[i] for i in centers}
    angles={k:[] for k in groups}
    curves={k:[] for k in groups}
    for step in range(11000,total_steps+1,1000):
        frame=sample(run,step)
        if not (np.array_equal(first.numbers,frame.numbers) and np.allclose(first.cell,frame.cell) and frame.pbc.all()):
            raise ValueError(run)
        current,_=sulfur_shells(frame)
        keep=(np.sort(current)==np.sort(shell)).all(axis=1)
        vectors=units(frame)
        distances=frame.get_all_distances(mic=True)
        for key,mask in groups.items():
            z=int(first.numbers[centers[mask][0]])
            rdf,r=partial_rdf(frame,z,16,4,80,distances)
            curves[key].append(rdf)
            for i in np.flatnonzero(mask & keep):
                angles[key].append(np.degrees(Rotation.align_vectors(vectors[i],initial[i])[0].magnitude()))
    for key,mask in groups.items():
        mean=np.mean(curves[key],axis=0)
        np.savetxt(out/f'{qc.parent.name}_{key}.csv',np.column_stack([r,mean]),delimiter=',',header='r_A,g_center_S',comments='')
        yield [qc.parent.name,key,len(angles[key])/(len(curves[key])*mask.sum()),np.median(angles[key]) if angles[key] else '',r[mean.argmax()],mean.max()]

if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    for qc in sorted(Path('results/production_qc').glob('*/production_qc.json')):
        target=out/(qc.parent.name+'.summary.csv')
        if target.exists(): continue
        rows=list(review(qc,out))
        with target.open('x') as f:
            w=csv.writer(f)
            w.writerow(['run','center','shell_retained_fraction','median_rotation_retained_deg','peak_A','peak_g'])
            w.writerows(rows)
        print(rows,flush=True)
