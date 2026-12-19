"""Matched 900 K audit. Build from raw folders with --archive, or replot from archived JSON."""
from pathlib import Path
import csv,json,sys,shutil
import numpy as np
import matplotlib.pyplot as plt

seeds=[1729,2718,3141,1618]
models=['mix','matter','dp','mpa']
ref=float(next(csv.DictReader(open('qi_compare.csv')))['ref'])
assert np.isclose(ref,2.7020537823107873e-5,atol=1e-14)
def source(model,seed):
    from mechanism import paths
    for m,s,run,qc in paths(True):
        if (m,s)==(model,seed): return run,qc
    key=f'qi_zig2_900K_{model}_{seed}'
    base=Path('local') if model=='mix' else Path('local/control/runs')
    return base/key,Path('local/qc_'+key)

def folder(m,s):
    p=Path('evidence')/str(s)
    return p if (m,s)==('mix',1729) else p/m

def get(p):
    return json.loads(p.read_text())

def archive(seed):
    from ase.io import read
    first=None
    for m in models:
        run,qc=source(m,seed)
        dest=folder(m,seed)
        dest.mkdir(parents=True,exist_ok=True)
        chunks=sorted(run.glob('chunk-*'))
        assert len(chunks)==220
        temps=[]
        for j,ch in enumerate(chunks):
            a=get(ch/'chunk.json')
            assert a['start_step']==500*j and a['end_step']==500*(j+1)
            assert len(a['temperature_K'])==50
            temps.extend(a['temperature_K'])
        assert np.isclose(np.mean(temps[1000:]),get(qc/'production_qc.json')['temperature_mean_K'])
        a=read(chunks[0]/'trajectory.traj',0)
        if first is None: first=a
        assert np.array_equal(first.numbers,a.numbers) and np.allclose(first.cell,a.cell)
        assert np.allclose(first.positions,a.positions) and np.allclose(first.get_momenta(),a.get_momenta())
        for path in [run/'run.json',qc/'production_qc.json',qc/'transport.json']:
            shutil.copyfile(path,dest/path.name)
        if m=='mix' and seed in seeds[2:]:
            shutil.copyfile(f'local/gate{seed}.json',dest/'qi_gate.json')
    return first.get_momenta()

def row(m,s):
    p=folder(m,s)
    cfg=get(p/'run.json')
    for key,val in dict(step_fs=1,stride=10,tdamp_fs=100,temperature_K=900,seed=s,model=m,chunk=500).items():
        assert cfg[key]==val
    orig=get(folder(m,1729)/'run.json')
    for key in ['checkpoint_sha256','structure_sha256','coordinate_mode']:
        assert cfg[key]==orig[key]
    if m=='mix':
        for key in ['weights','loader_sha256','calculator_sha256']: assert cfg[key]==orig[key]
    q=get(p/'production_qc.json')
    w=get(p/'transport.json')
    assert q['total_steps']==110000 and q['equilibration_steps']==10000 and w['frames']==10001
    fit=w['windows']['li_msd_A2']
    assert [f['lag_ps'] for f in fit]==[[5,20],[10,25],[15,30]]
    lo,D,hi=[f['candidate_D_cm2_per_s'] for f in fit]
    assert D==q['candidate_D_cm2_s']
    dc,dab=[w['windows'][key][1]['candidate_D_cm2_per_s'] for key in ['li_parallel_c_msd_A2','li_perpendicular_c_msd_A2']]
    assert np.isclose(D,(dc+2*dab)/3,atol=1e-12)
    risk=q['structure_diagnostic']['structural_risk_flag']
    ok=not risk and q['status']=='numeric_checks_pass'
    blocks=q['blocks']
    return dict(seed=s,model=m,eligible=ok,status=q['status'],structural_risk=risk,mean_K=q['temperature_mean_K'],
                D=D,ref=ref,bias_pct=100*(D/ref-1),abs_dex=abs(np.log10(D/ref)),D5_20=lo,D15_30=hi,
                Dc=dc,Dab=dab,alpha=fit[1]['log_slope'],min_alpha=min(b['log_slope'] for b in blocks),
                max_alpha=max(b['log_slope'] for b in blocks),
                max_block_dev=max(abs(np.array([b['D_candidate_cm2_s'] for b in blocks])/np.median([b['D_candidate_cm2_s'] for b in blocks])-1)))
def save(file,rows):
    with open(file+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def main():
    if '--archive' in sys.argv:
        momenta=[archive(s) for s in seeds]
        assert all(not np.allclose(v,u) for i,v in enumerate(momenta) for u in momenta[:i])
    data={(s,m):row(m,s) for s in seeds for m in models}
    save('replication',list(data.values()))
    pairs=[]
    for s in seeds:
        mix=data[s,'mix']
        for m in models[1:]:
            b=data[s,m]
            ok=mix['eligible'] and b['eligible']
            gain=b['abs_dex']-mix['abs_dex']
            wins=sum(abs(np.log10(mix[k]/ref))<abs(np.log10(b[k]/ref)) for k in ['D5_20','D','D15_30'])
            pairs.append(dict(seed=s,baseline=m,eligible=ok,gain_dex=gain if ok else '',diagnostic_gain=gain,
                              windows_closer=wins,dc_contribution=(b['Dc']-mix['Dc'])/3,dab_contribution=2*(b['Dab']-mix['Dab'])/3))
    save('replication_pairs',pairs)
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained',sharey=True)
    for i,ax in enumerate(axes):
        for j,m in enumerate(models):
            for k,s in enumerate(seeds[2*i:2*i+2]):
                r=data[s,m]
                col=['#007971','#d57826','#4a6392','#945776'][j]
                ax.scatter(k+(j-1.5)*.16,r['D']*1e5,s=74,marker='o' if r['eligible'] else 'x',color=col)
        ax.axhline(ref*1e5,color='black',linestyle=':')
        ax.set(xticks=[0,1],xticklabels=seeds[2*i:2*i+2],xlim=(-.52,1.52),xlabel='Velocity seed',
               title=['Earlier seeds · completed controls','New seeds · fixed weights'][i])
    axes[0].set_ylabel('Li tracer D (10⁻⁵ cm²/s)')
    from matplotlib.lines import Line2D
    handles=[Line2D([],[],marker='o',ls='',color=c,label=l) for c,l in zip(['#007971','#d57826','#4a6392','#945776'],['Mix','MatterSim','DPA','MPA'])]
    handles.extend([Line2D([],[],color='black',ls=':',label='Qi reference'),Line2D([],[],color='black',marker='x',ls='',label='QC failed')])
    fig.supxlabel(' ',fontsize=18)
    fig.legend(handles=handles,loc='lower center',ncol=6)
    fig.savefig('replication.png',dpi=160)
if __name__=='__main__': main()
