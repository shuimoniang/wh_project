"""Diagnostic truncated trajectories only. Never writes production tables."""
import csv
import json
from pathlib import Path
from itertools import product
import numpy as np
from ase.io import ulm, read
from .qualify_production import temperatures, structure_diagnostics, long_range_displacements
from .check_diffusion_blocks import block_diagnostics
from .analyze_transport import save_msd, window_fit
from .experiment_inventory import completed_steps

def inspect(run,out):
    cfg=json.loads((run/'run.json').read_text())
    if (completed_steps(run)<100000 or (cfg['model'],cfg['coordinate_mode'],cfg['stride'],cfg['step_fs'],cfg['chunk'])!=('mace','continuous',10,1,500)):
        raise ValueError(run)
    frame=read(run/'chunk-000000500/trajectory.traj',index=0)
    pos=[]
    for end in range(500,100001,500):
        with ulm.open(run/f'chunk-{end:09d}'/'trajectory.traj') as data:
            if len(data)!=50+(end==500) or not np.array_equal(frame.numbers,data[0].numbers):
                raise ValueError(run)
            pos.extend(data[j].positions for j in range(len(data)))
    pos=np.asarray(pos)
    t=temperatures(run,10,10000,100000)
    structure=structure_diagnostics(frame,pos,1000,10)
    fractions=long_range_displacements(frame,pos[1000:],10)
    blocks,status=block_diagnostics(frame,pos,1000,.01,5,9.99)
    transport=save_msd(run,out,10,'continuous',1000,frame,pos)
    result=dict(structure=structure,temp_mean=float(t.mean()),fractions=fractions,blocks=blocks,
        block_status=status,window_status=transport['fit_status'],fits=transport['windows']['li_msd_A2'])
    (out/'sensitivity.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':
    root=Path('results/sensitivity90')
    cfg=json.loads(Path('configs/campaign.json').read_text())
    for temp,seed in product([700,600,800],[1729,2718]):
        key=f'qi_zig2_{temp}K_mace_{seed}'
        folder=root/key
        if not (folder/'sensitivity.json').exists():
            inspect(Path('results')/cfg['production_continuations'].get(key,'production/'+key),folder)
        d=json.loads((folder/'sensitivity.json').read_text())
        print(key,d['block_status'],d['window_status'],d['structure'],d['fits'][1],flush=True)
    with (root/'prefix_check.csv').open('w') as stream:
        writer=csv.writer(stream)
        writer.writerow('run scaled90_D fixed90_D fixed100_D fixed90_log_slope blocks90 windows90 order90 risk90 intervals_over_threshold'.split())
        for folder in sorted(root.glob('qi_*')):
            d=json.loads((folder/'sensitivity.json').read_text())
            table=np.genfromtxt(folder/'msd.csv',delimiter=',',names=True)
            fixed=window_fit(table['lag_ps'],table['li_msd_A2'],10,25,3)
            path=Path('results/production_qc')/folder.name/'production_qc.json'
            full=json.loads(path.read_text())['candidate_D_cm2_s'] if path.exists() else None
            writer.writerow([folder.name,d['fits'][1]['candidate_D_cm2_per_s'],fixed['candidate_D_cm2_per_s'],
                full,fixed['log_slope'],d['block_status'],d['window_status'],d['structure']['median_framework_coherent_ratio'],
                d['structure']['structural_risk_flag'],sum(x>=.25 for x in d['fractions'])])
