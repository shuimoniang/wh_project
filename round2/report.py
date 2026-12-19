"""Regenerate summaries using committed chunks and first-round numeric QC."""
from pathlib import Path
import csv,json,sys
import numpy as np
from scripts import post_physics as p
from scripts.experiment_inventory import completed_steps
from scripts.analyze_transport import arrhenius
from scripts.production_local import review,sample
from scripts.run_pilot import sha256
from ase.io.trajectory import Trajectory
base=Path('../github-latest/results/stage90')
out=p.out
plt=p.plt
read=p.read
j=p.js
models=['mpa','matter','dp']
labels=dict(zip(models,['MACE-MPA-0','MatterSim-5M','DPA-SSE']))
colors=dict(zip(models,['#008678','#c35b14','#8242ac']))
systems={'qi_zig2':'LGPS Zig_2','prx_li3ps4':'β-Li₃PS₄'}
refs={(r['reference'],int(float(r['temperature_K']))):float(r['D_cm2_s']) for r in read(base/'published_diffusion.csv')}
vasp=float(next(r for r in read(base/'runtime.csv') if r['id']=='zig2_700K_matched_vasp')['seconds_per_ps'])
jobs=[line.split() for line in Path('matrix.tsv').read_text().splitlines()]
assert len(set(x[0] for x in jobs))==len(jobs)
index=[];pairs=[];good=[];bad=[];speed=[];angles=[];directions=[];fits=[]
for key,m,temp,seed,src in jobs:
 ref=next(s for s in systems if key.startswith(s))
 T=int(temp);d=Path('runs')/key;folder=Path('qc')/key;q=folder/'production_qc.json'
 n=completed_steps(d)
 status='queued' if not n else 'partial' if n<110000 else 'awaiting_QC'
 if n:
  meta=j(d/'run.json')
  assert [meta[k] for k in ('model','temperature_K','seed','device','structure_sha256','step_fs','stride')]==[m,T,int(seed),'cuda',sha256(Path(src)),1,10]
  chunks=sorted(d.glob('chunk-*'))
  times=np.array([j(c/'chunk.json')['elapsed_seconds_with_sampling'] for c in chunks[1:]])*2
  if len(times):
   t=np.median(times)
   speed.append([key,ref,T,m,n,len(times),t,*np.percentile(times,[25,75]),3600/t,vasp/t if T==700 and ref=='qi_zig2' else ''])
 if q.exists():
  a=j(q);s=a['structure_diagnostic']
  assert n==a['total_steps']==110000 and a['equilibration_steps']==10000 and Path(a['run'])==d
  risk=s['structural_risk_flag'];status='structure_risk' if risk else a['status']
  D=a['candidate_D_cm2_s'];target=refs[ref,T]
  windows=j(folder/'transport.json')['windows']
  dc,dp=[windows[k][1]['candidate_D_cm2_per_s'] for k in ('li_parallel_c_msd_A2','li_perpendicular_c_msd_A2')]
  directions.append([key,dc,dp,dc/dp if dc and dp else '',status])
  msd=read(folder/'msd.csv')[1000]
  assert float(msd['lag_ps'])==10 and float(msd['time_origins'])==9001
  pairs.append([key,ref,T,m,seed,float(msd['li_msd_A2']),float(msd['framework_msd_A2']),s['median_framework_coherent_ratio'],s['max_persistent_shell_change_ps'],risk,q])
  if status=='numeric_checks_pass' and D and D>0:
   good.append([key,ref,T,m,seed,D,target,100*(D/target-1),np.log10(D/target)])
  else:bad.append([key,D,status,risk,'/'.join(a['numeric_flags'])])
  local=folder/'local.csv'
  if not local.exists():
   with (folder/'local.tmp').open('w') as f:csv.writer(f).writerows(review(q,folder))
   (folder/'local.tmp').replace(local)
  with local.open() as f:angles.extend(csv.reader(f))
 index.append([key,ref,T,m,seed,src,10,10,max(n-10000,0)/1000,status,q if q.exists() else '',d,n])
p.table('index','id reference K model seed structure skip_ps spacing_fs production_ps status qc run steps',index)
p.table('paired','id reference K model seed Li_A2 framework_A2 coherence exchange_ps risk qc',pairs)
p.table('accuracy','id reference K model seed D_cm2_s ref_cm2_s error_pct log10_ratio',good)
p.table('excluded','id diagnostic_D status risk flags',bad)
p.table('speed','id reference K model steps blocks median_s_ps q25 q75 ps_hour cross_platform_VASP_ratio',speed)
p.table('local','id center retained_fraction median_rotation_deg peak_A peak_g',angles)
p.table('directions','id D_c D_ab ratio status',directions)
print('steps',sum(r[-1] for r in index),'of',110000*len(index),'QC',len(pairs),'eligible',len(good),'excluded',len(bad))
if not pairs:sys.exit(0)
fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for ax,ref in zip(axes,systems):
 for m in models:
  rows=[r for r in good if r[1]==ref and r[3]==m]
  ax.scatter([r[2] for r in rows],[r[7] for r in rows],color=colors[m],label=labels[m])
 ax.axhline(0,c='.4',ls=':');ax.set(title=systems[ref],xlabel='K',ylabel='D vs literature (%)')
axes[0].legend();p.save(4)
fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for ax,ref in zip(axes,systems):
 ts=sorted(set(r[2] for r in index if r[1]==ref))
 ax.plot([1000/t for t in ts],[refs[ref,t] for t in ts],'o--',color='.25',label='AIMD literature')
 for m in models:
  rows=[r for r in good if r[1]==ref and r[3]==m]
  ax.scatter([1000/r[2] for r in rows],[r[5] for r in rows],label=labels[m],color=colors[m])
  for seed in sorted(set(r[4] for r in index)):
   rr=sorted([r for r in rows if r[4]==seed],key=lambda r:r[2])
   t=[r[2] for r in rr];vals=['']*4
   if len(t)>=3:
    fit=arrhenius(t,[r[5] for r in rr]);aimd=arrhenius(t,[r[6] for r in rr])
    vals=[fit['Ea_eV'],fit['slope_standard_error_eV'],aimd['Ea_eV'],fit['Ea_eV']-aimd['Ea_eV']]
   fits.append([ref,m,seed,'/'.join(map(str,t)),'candidate' if len(t)>=3 else 'insufficient',*vals])
 ax.set(yscale='log',title=systems[ref],xlabel='1000/T (K⁻¹)',ylabel='D (cm²/s)')
axes[0].legend();p.save(5)
p.table('activation_energy','reference model seed K status Ea_eV regression_SE ref_Ea_eV delta_eV',fits)
fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
for row in speed:
 key,ref,T,m=row[:4]
 if ref!='qi_zig2' or T!=700 or row[4]!=110000:continue
 g=next((r for r in good if r[0]==key),None)
 if g:ax.scatter(row[-1],abs(g[7]),c=colors[m],label=labels[m])
 else:ax.axvline(row[-1],color=colors[m],ls=':',label=labels[m]+' excluded')
ax.set(xlabel='VASP CPU / shared GPU time per ps',ylabel='Absolute D error (%)',title='LGPS 700 K / cross-platform')
if ax.get_legend_handles_labels()[0]:ax.legend()
p.save(6)
fig,axes=plt.subplots(2,3,figsize=(12,6),layout='constrained')
for ax,t in zip(axes.flat,[600,700,800,498,548,598]):
 for r in pairs:
  if r[2]==t:ax.scatter(r[5],r[6],c=colors[r[3]],marker='x' if r[9] else 'o')
 ax.set(title=str(t)+' K',xlabel='Li MSD at 10 ps (Å²)',ylabel='Framework MSD (Å²)')
for m in models:axes[0,0].plot([],[],c=colors[m],label=labels[m])
axes[0,0].legend(fontsize=8);p.save(8)
fig,axes=plt.subplots(2,2,figsize=(11,6),layout='constrained')
beta=[]
for m in models:
 k=f'prx_li3ps4_598K_{m}_1729'
 if any(r[0]==k for r in pairs):
  frames=[sample(Path('runs')/k,s) for s in range(10000,110001,1000)]
  x=np.stack([a.positions for a in frames])
  for lag in range(1,34):
   v=p.direct(x,frames[0],lag);beta.append(dict(source=m,lag_ps=lag,origins=101-lag,**v))
p.table('beta_elements','source lag_ps origins Li framework S P',[[r[k] for k in ('source','lag_ps','origins','Li','framework','S','P')] for r in beta])
for i,rows in enumerate([read(out/'elements.csv'),beta]):
 for m in ['aimd',*models]:
  data=[r for r in rows if r['source']==m]
  if not data:continue
  for el,ls in zip(['Li','S','P','Ge'],['-','-','--',':']):
   if el=='Ge' and i:continue
   ax=axes[i,int(el!='Li')]
   ax.plot([float(r['lag_ps']) for r in data],[float(r[el]) for r in data],ls,c=colors.get(m,'#162e45'),label=labels.get(m,m) if el=='Li' else None)
   ax.set(xlabel='Lag (ps)',ylabel='MSD (Å²)',title=['CrySF 650 K','β 598 K'][i]+(' / Li' if el=='Li' else ' / S solid, P dashed'+('' if i else ', Ge dotted')))
 if axes[i,0].lines:axes[i,0].legend(fontsize=8)
p.save(2)
