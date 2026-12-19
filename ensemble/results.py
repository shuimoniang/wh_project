"""Audit both seeds and archive QC, manifests and window-level comparisons."""
from mechanism import paths
from ase.io import read
import csv,json,shutil
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
ref=float(next(csv.DictReader(open('qi_compare.csv')))['ref'])
rows=[]
initial={}
fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for name,seed,run,qc in paths(repeat=True):
    out=Path('evidence')/str(seed)/name
    if (name,seed)==('mix',1729): out=out.parent
    out.mkdir(parents=True,exist_ok=True)
    m=json.loads((run/'run.json').read_text())
    assert (m['seed'],m['model'],m['temperature_K'],m['step_fs'],m['tdamp_fs'],m['stride'])==(seed,name,900,1,100,10)
    a=read(run/'chunk-000000500/trajectory.traj',0)
    b=initial.setdefault(seed,a)
    assert np.array_equal(a.numbers,b.numbers) and np.allclose(a.cell,b.cell)
    assert np.allclose(a.positions,b.positions) and np.allclose(a.get_momenta(),b.get_momenta())
    chunks=sorted(run.glob('chunk-*'))
    assert len(chunks)==220
    elapsed=0
    for j,ch in enumerate(chunks):
        data=json.loads((ch/'chunk.json').read_text())
        assert (data['start_step'],data['end_step'])==(j*500,(j+1)*500)
        elapsed+=data['elapsed_seconds_with_sampling']
    for file in (run/'run.json',qc/'production_qc.json',qc/'transport.json'):
        shutil.copyfile(file,out/file.name)
    p=json.loads((out/'production_qc.json').read_text())
    w=json.loads((out/'transport.json').read_text())['windows']
    eligible=p['status']=='numeric_checks_pass' and not p['structure_diagnostic']['structural_risk_flag']
    D=p['candidate_D_cm2_s']
    assert p['total_steps']==110000 and p['equilibration_steps']==10000
    assert D==w['li_msd_A2'][1]['candidate_D_cm2_per_s']
    values=[z['candidate_D_cm2_per_s'] for z in w['li_msd_A2']]
    c,ab=[w[key][1]['candidate_D_cm2_per_s'] for key in ['li_parallel_c_msd_A2','li_perpendicular_c_msd_A2']]
    assert abs((c+2*ab)/3-D)<1e-12
    rows.append([name,seed,eligible,p['status'],*values,c,ab,100*(D/ref-1),abs(np.log10(D/ref)),elapsed/3600])
    ax=axes[int(seed==2718)]
    color=dict(mix='#007971',matter='#d57826',dp='#4a6392',mpa='#945776')[name]
    ax.plot(range(3),np.array(values)*1e5,'o-' if eligible else 'o--',color=color,
            label=name.upper()+('' if eligible else ' (QC fail)'),markerfacecolor=color if eligible else 'white')
assert len(initial)==2 and not np.allclose(initial[1729].get_momenta(),initial[2718].get_momenta())
for ax,seed in zip(axes,[1729,2718]):
    ax.axhline(ref*1e5,color='black',ls=':',label='Qi reference')
    ax.set(xticks=range(3),xticklabels=['5–20','10–25','15–30'],xlabel='Fit window (ps)',title=f'900 K · seed {seed}',ylim=(2.45,5.6))
    ax.legend(ncol=2,fontsize=8)
axes[0].set_ylabel('Li tracer D (10⁻⁵ cm²/s)')
fig.savefig('transport.png',dpi=170)
with open('transport.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('model seed eligible status D5_20 D10_25 D15_30 Dc Dab pct abs_dex sampled_hours'.split())
    w.writerows(rows)
