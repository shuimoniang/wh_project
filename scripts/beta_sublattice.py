"""Partition beta-Li3PS4 sulfur motion using the initial disjoint PS4 shells."""
import csv
import json
from pathlib import Path
import numpy as np
from .production_local import sample
from .framework_order import strong_vectors, intensity
from .check_framework import sulfur_shells

def analyze(path,stop=110000):
    q=json.loads(path.read_text()) if path.is_file() else None
    run=Path(q['run']) if q else path
    if json.loads((run/'run.json').read_text())['coordinate_mode']!='continuous':
        raise ValueError(run)
    first=sample(run,0)
    p=np.flatnonzero(first.numbers==15)
    s=np.flatnonzero(first.numbers==16)[sulfur_shells(first)[0]]
    if not np.array_equal(np.sort(s.ravel()),np.flatnonzero(first.numbers==16)):
        raise ValueError('Overlapping or incomplete PS4 units')
    frames=[sample(run,i) for i in range(10000,stop+1,1000)]
    xyz=np.stack([f.positions for f in frames])
    framework=first.numbers!=3
    xyz-=np.average(xyz[:,framework],weights=first.get_masses()[framework],axis=1)[:,None,:]
    values=[run.name,q['structure_diagnostic']['max_persistent_shell_change_ps'] if q else None]
    for mask in (p,s.ravel()):
        vectors,zero=strong_vectors(first.get_scaled_positions()[mask])
        fractional=xyz[:,mask]@np.linalg.inv(first.cell.array)
        values.append(np.median([intensity(f,vectors).sum()/zero.sum() for f in fractional]))
    # Time-average over 5 ps to reduce vibrational excursions.
    averaged=xyz[1:,p].reshape(-1,5,len(p),3).mean(axis=1)
    span=np.linalg.norm(averaged[:,None]-averaged[None,:],axis=-1).max(axis=(0,1))
    values.extend([np.median(span),span.max(),int((span>=5).sum())])
    initial=np.sort(sulfur_shells(first)[0])
    values.append(np.mean([np.all(np.sort(sulfur_shells(f)[0])==initial,axis=1) for f in frames]))
    for lag in (1,20,50):
        d=xyz[lag:]-xyz[:-lag]
        dp=d[:,p,None,:]
        ds=d[:,s,:]
        internal=ds-dp
        norm2=lambda x:np.sum(x*x,axis=-1).mean()
        center,relative,total=map(norm2,(dp,internal,ds))
        cross=2*np.sum(dp*internal,axis=-1).mean()
        np.testing.assert_allclose(center+relative+cross,total)
        values.extend([center,relative,cross,total])
    return values

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--prefix90',action='store_true')
    args=parser.parse_args()
    if args.prefix90:
        rows=[analyze(Path(f'results/production/beta_li3ps4_{temp}K_m3gnet_{seed}'),100000)
              for temp in (498,548,648) for seed in (1729,2718)]
    else:
        rows=[analyze(q) for q in sorted(Path('results/production_qc').glob('beta*/production_qc.json'))]
    with open('results/beta_sublattice90.csv' if args.prefix90 else 'results/beta_sublattice.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['run','longest_exchange_ps','P_order','S_order','P_median_span_A','P_max_span_A','P_count_span_ge5A','retained_shell_fraction']+
            [f'{k}_{t}ps_A2' for t in (1,20,50) for k in ('P','relative','cross','S')])
        w.writerows(rows)
