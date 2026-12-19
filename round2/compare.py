from pathlib import Path
import csv,json
import numpy as np
from scripts import post_physics as p
out=p.out
base=Path('../github-latest/results')
colors=['#008678','#c35b14','#8242ac']
old=['mace','chgnet','m3gnet'];new=['mpa','matter','dp']
labels=['MACE-MP-0','CHGNet','M3GNet','MACE-MPA-0','MatterSim-5M','DPA-SSE']
systems=['qi_zig2','prx_li3ps4']
temps=[[500,600,700,800,900],[498,548,573,598,648]]
refs={(r['reference'],int(float(r['temperature_K']))):float(r['D_cm2_s']) for r in p.read(base/'stage90/published_diffusion.csv')}
plt=p.plt
rows=[]
for i,ref in enumerate(systems):
 for T in temps[i]:
  for m in old+new:
   name=('beta_li3ps4' if i and m in old else ref)+f'_{T}K_{m}_1729'
   q=(base/'recheck/batch90/qc' if m in old else Path('qc'))/name/'production_qc.json'
   if not q.exists() and m in new:continue
   a=p.js(q);s=a['structure_diagnostic']
   assert a['total_steps']==110000 and a['equilibration_steps']==10000 and a['temperature_K']==T
   tr=p.js(q.with_name('transport.json'));w=tr['windows']['li_msd_A2']
   D=a['candidate_D_cm2_s'];risk=s['structural_risk_flag']
   ok=not risk and a['status']=='numeric_checks_pass' and D and D>0
   target=refs[ref,T]
   rows.append(dict(id=name,reference=ref,K=T,model=m,seed=1729,D_cm2_s=D if ok else '',diagnostic_D=D,ref_D=target,error_pct=(D/target-1)*100 if ok else '',status='risk' if risk else 'pass' if ok else 'excluded',flags='/'.join(a['numeric_flags']),T_mean=a['temperature_mean_K'],alpha=w[1]['log_slope'] if w[1] else '',coherence=s['median_framework_coherent_ratio'],exchange_ps=s['max_persistent_shell_change_ps'],qc=q))
with (out/'six_models.csv').open('w') as f:
 writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
fig,(ax,bx)=plt.subplots(2,1,figsize=(11,6.8),gridspec_kw={'height_ratios':[1,2]},layout='constrained')
for k,m in enumerate(new):
 g=[r for r in rows if r['model']==m and r['status']=='pass']
 for r in g:
  t=temps[systems.index(r['reference'])].index(r['K'])+5*systems.index(r['reference'])
  ax.bar(t+(k-1)*.25,r['error_pct'],width=.23,color=colors[k])
  ax.text(t+(k-1)*.25,r['error_pct'],f"{r['error_pct']:+.0f}%",ha="center",va="bottom",fontsize=8)
ax.set(xlim=(-.5,9.5),xticks=[],ylabel='D error (%)',title='Eligible single trajectories only  /  empty columns have no accepted estimate')
ax.margins(y=.2)
for i,m in enumerate(old+new):
 for r in rows:
  if r['model']!=m:continue
  slot=systems.index(r['reference'])
  t=5*slot+temps[slot].index(r['K'])
  v=r['status'];c={'pass':'#127361','excluded':'#edf1f4','risk':'#923950'}[v]
  bx.add_patch(plt.Rectangle((t-.49,i-.48),.98,.96,color=c))
  bx.text(t,i,{'pass':'Pass','excluded':'QC','risk':'Risk'}[v],ha='center',va='center',color='#374860' if v=='excluded' else 'white')
bx.set(xlim=(-.5,9.5),ylim=(5.5,-.5),yticks=range(6),yticklabels=labels,xticks=range(10),xticklabels=temps[0]+temps[1],xlabel='LGPS (K)                                          β-Li₃PS₄ (K)')
bx.grid(False);bx.axhline(2.5,color='.3');bx.axvline(4.5,color='.3')
fig.suptitle('Same seed 1729 and 100 ps production    /    QC = sampling exclusion    /    Risk = framework flag')
p.save(4)
fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for i,ax in enumerate(axes):
 ts=temps[i]
 ax.plot([1000/t for t in ts],[refs[systems[i],t] for t in ts],'o--',color='.25',label='AIMD literature')
 for k,m in enumerate(new):
  rs=[r for r in rows if r['reference']==systems[i] and r['model']==m and r['diagnostic_D']]
  for accepted in [True,False]:
   pts=[r for r in rs if (r['status']=='pass')==accepted]
   ax.scatter([1000/r['K'] for r in pts],[r['diagnostic_D'] for r in pts],marker='o' if accepted else 'x',color=colors[k],label=labels[k+3] if accepted else None)
 ax.set(yscale='log',title=['LGPS Zig_2','β-Li₃PS₄'][i],xlabel='1000/T (K⁻¹)',ylabel='D (cm²/s)')
axes[0].legend();fig.suptitle('● eligible     × excluded diagnostic slope only     /     no model fit')
p.save(5)
fig,(ax,bx)=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
ss={r['model']:r for r in p.read(out/'speed.csv') if r['K']=='700'}
for k,m in enumerate(new):
 a=ss[m];x=float(a['median_s_ps']);ratio=float(a['cross_platform_VASP_ratio'])
 ax.barh(k,x,color=colors[k]);ax.text(x+1,k,f'{x:.1f}',va='center')
 bx.barh(k,ratio,color=colors[k]);bx.text(ratio+1,k,f'{ratio:.1f}×',va='center')
for a,title in zip([ax,bx],['Shared L20 (seconds per ps)','VASP 1 CPU core / shared L20']):
 a.set(yticks=range(3),yticklabels=labels[3:],title=title);a.invert_yaxis();a.margins(x=.22)
fig.suptitle('LGPS 700 K    /    cross-platform timing only    /    all three D estimates excluded')
p.save(6)
