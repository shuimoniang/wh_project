from check import w
import numpy as np,csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
rows=list(csv.DictReader(open('short.csv')))
names=['mpa','matter','dp','mace','chgnet','m3gnet']
labels=['MACE-MPA-0','MatterSim-5M','DPA-SSE','MACE-MP-0','CHGNet','M3GNet']
fig,axes=plt.subplots(1,2,figsize=(10,4.6),sharey=True)
for i,ax in enumerate(axes):
 lo,mid,hi=np.percentile(w[:,i],[5,50,95])
 ax.axvspan(lo,hi,color='#dcf1e8')
 ax.axvline(mid,color='#328269',ls='--')
 for j,name in enumerate(names):
  v=float(next(a for a in rows if a['model']==name and a['system']=='cry')[['Li_MSD_A2','S_MSD_A2'][i]])
  ax.scatter(v,5-j,s=60,color='#0054a3' if j<3 else '#806457')
  ax.annotate(f'{v:.3f}',(v,5-j),xytext=(9,0),textcoords='offset points',va='center')
 ax.set_ylim(-.6,5.6)
 ax.set_xlim(0,[6.6,1.26][i])
 ax.set_yticks(range(6),labels[::-1])
 ax.spines[['top','right','left']].set_visible(False)
 ax.tick_params(axis='y',length=0)
 ax.set_title(['Li MSD','S MSD'][i]+' ($\\mathrm{Å}^2$)',loc='left')
 ax.axhline(2.5,color='.85')
fig.suptitle('CrySF LGPS   /   650 K   /   MSD at 0.60 ps lag',weight='bold')
fig.subplots_adjust(left=.19,top=.8,bottom=.2,wspace=.08)
fig.text(.04,.05,'Green band and dashed line: AIMD 5th–95th percentiles and median across 196 windows. Each dot: one initial 1 ps run.',fontsize=9)
fig.savefig('pilot.png',dpi=160)
