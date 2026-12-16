"""Independent fixed-lag displacement sums from ASE ULM, without FFT."""
import csv
import json
from pathlib import Path
import numpy as np
from ase.io import ulm
from ase.data import atomic_masses

def verify(qc):
    record=json.loads(qc.read_text())
    root=Path(record['run'])
    config=json.loads((root/'run.json').read_text())
    if (config['coordinate_mode'],config['stride'],config['step_fs'],config['chunk'])!=('continuous',10,1,500):
        raise ValueError(root)
    coords=[]
    end = record["total_steps"]
    if end not in (110000, 210000) or record["equilibration_steps"] != 10000:
        raise ValueError("Unsupported production interval")
    scale = (end - 10000) // 100000
    for step in range(10000,end+1,500):
        with ulm.open(root/f'chunk-{step:09d}'/'trajectory.traj') as reader:
            if step==10000:
                atoms=reader[0].numbers
                cell=np.array(reader[0].cell)
            if len(reader)!=50 or not np.array_equal(reader[0].numbers,atoms):
                raise ValueError(step)
            coords.extend(reader[j].positions for j in range(49 if step==10000 else 0,50))
    xyz=np.asarray(coords)
    jump=abs(np.diff(xyz,axis=0)@np.linalg.inv(cell)).max()
    if jump>=.5:
        raise ValueError(f'Possible wrapping in {root}: {jump}')
    li=atoms==3
    weights=atomic_masses[atoms[~li]]
    weights=weights/weights.sum()
    table=np.genfromtxt(qc.with_name('msd.csv'),delimiter=',',names=True)
    rows=[]
    if len(table) != len(xyz) or len(xyz) != 10000 * scale + 1:
        raise ValueError("MSD series and production length mismatch")
    for shift in sorted({1,500,1000,2000,2500,3000,2500*scale,3000*scale}):
        raw=xyz[shift:]-xyz[:-shift]
        center=np.einsum('iaj,a->ij',raw[:,~li],weights)
        delta=raw[:,li]-center[:,None,:]
        total=np.sum(delta**2)/np.prod(delta.shape[:2])
        parallel=np.mean((delta@cell[2])**2)/np.dot(cell[2],cell[2])
        obs=table[shift]
        expected=[obs[k] for k in ('li_msd_A2','li_parallel_c_msd_A2','li_perpendicular_c_msd_A2')]
        actual=np.array([total,parallel,total-parallel])
        np.testing.assert_allclose(actual,expected,rtol=1e-10,atol=1e-10)
        if obs['time_origins']!=len(delta) or abs(obs['lag_ps']-shift/100)>1e-9:
            raise ValueError(shift)
        rows.append([qc.parent.name,shift/100,len(delta),*actual,max(abs(actual-expected)),jump])
    use=(table['lag_ps']>=10*scale)&(table['lag_ps']<=25*scale)
    slope=np.polyfit(table['lag_ps'][use],table['li_msd_A2'][use],1)[0]
    np.testing.assert_allclose(slope*1e-16/1e-12/6,record['candidate_D_cm2_s'],rtol=1e-10,atol=1e-15)
    return rows

if __name__=='__main__':
    with open('results/direct_msd_check.csv','w') as f:
        writer=csv.writer(f)
        writer.writerow('run lag_ps origins total_A2 parallel_A2 perpendicular_A2 max_abs_error_A2 max_frame_fraction'.split())
        for p in sorted(Path('results/production_qc').glob('*/production_qc.json')):
            writer.writerows(verify(p))
            f.flush()
