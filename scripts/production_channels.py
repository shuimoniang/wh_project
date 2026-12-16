"""Check fractional Li excursions and directional MSD for production Zig_2."""
import json
import csv
from pathlib import Path
import numpy as np
from .production_local import sample

def analyze(path):
    q=json.loads(path.read_text())
    t=json.loads(path.with_name('transport.json').read_text())
    run=Path(q['run'])
    if t['coordinate_mode']!='continuous' or t['frame_dt_fs']!=10 or t['frames']!=10001:
        raise ValueError(run)
    frames=[sample(run,i) for i in range(10000,110001,1000)]
    first=frames[0]
    li=first.numbers==3
    if any(not np.array_equal(f.numbers,first.numbers) or not np.allclose(f.cell,first.cell) for f in frames):
        raise ValueError(run)
    xyz=np.stack([f.positions for f in frames])
    delta=xyz-xyz[0]
    drift=np.average(delta[:,~li],axis=1,weights=first.get_masses()[~li])
    rel=xyz[:,li]-drift[:,None]
    frac=rel@np.linalg.inv(first.cell.array)
    span=np.ptp(frac,axis=0)
    checks=(np.linalg.norm(np.diff(rel[::10],axis=0),axis=2)>=5).mean(axis=1)
    np.testing.assert_allclose(checks,q['long_range_fraction_per_10ps'])
    def fit(axis):
        return t['windows']['li_'+axis+'_c_msd_A2'][1]['candidate_D_cm2_per_s']
    dc,dp=fit('parallel'),fit('perpendicular')
    np.testing.assert_allclose((dc+2*dp)/3,q['candidate_D_cm2_s'])
    return [path.parent.name,li.sum(),*(span>=1).sum(axis=0),(span>=1).any(axis=1).sum(),
            (span>=2).any(axis=1).sum(),checks.mean(),dc,dp,dc/dp,q['status'],q['structure_diagnostic']['structural_risk_flag']]

if __name__=='__main__':
    rows=[analyze(p) for p in sorted(Path('results/production_qc').glob('qi_zig2_*/production_qc.json'))]
    with open('results/channel_diagnostics.csv','w') as f:
        w=csv.writer(f)
        w.writerow('run nLi span_a span_b span_c span_any span_two_any mean_fraction_5A_10ps candidate_Dc_cm2_s candidate_Dperp_cm2_s ratio numeric structural_risk'.split())
        w.writerows(rows)
