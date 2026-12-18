"""Static results, diagnostic sample sizes, and model-specific screening."""
import csv
import numpy as np
import matplotlib.pyplot as plt
def rows(name):
    with open(name+'.csv') as f: return list(csv.DictReader(f))
fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained')
a,b,c,d,e,f=axes.ravel()
colors=['#2f6690','#e07a5f','#17877a','#633f78','#a67923','#536475']
snap=rows('snapshot')
for i,m in enumerate(['mace','chgnet','mpa','matter','dp']):
    sample=[r for r in snap if r['model']==m]
    for j,t in enumerate(sorted({int(r['K']) for r in sample})):
        v=[float(r['D'])/float(r['ref']) for r in sample if int(r['K'])==t]
        a.scatter(np.full(len(v),t+6*(i-2)),v,c=colors[i],s=22,label=m if j==0 else None)
a.axhline(1,color='grey',ls='--')
a.set(title='Qi LGPS · one dot per qualified seed',xlabel='Temperature (K)',ylabel='D / reference',yscale='log')
a.legend(ncol=2,fontsize=8)
s=rows('slopes')
labels=[r['model'] for r in s]
x=np.arange(6)
for j,target in enumerate(['all','Li']):
    b.bar(x+(j-.5)*.37,[float(r[target]) for r in s],.37,color=colors[j],label=target)
b.axhline(1,color='grey',ls='--')
b.set(xticks=x,xticklabels=labels,title='50 atoms · force slope vs DFT')
b.legend()
z=np.array([[float(r[m]) for m in labels] for r in rows('cosine')])
c.imshow(z,cmap='RdBu_r',vmin=-1,vmax=1)
for (i,j),value in np.ndenumerate(z):
    c.text(j,i,f'{value:.2f}',ha='center',va='center',color='white' if abs(value)>.6 else 'black',fontsize=9)
c.set(xticks=x,xticklabels=labels,yticks=x,yticklabels=labels,title='50 atoms · Li residual cosine')
for ax,n,title in [(d,50,'Held source'),(e,400,'Frozen weights')]:
    data={r['method']:r for r in rows(f'force_scores{n}')}
    for i,metric in enumerate(['all','Li']):
        bars=ax.bar(np.arange(4)+(i-.5)*.4,[float(data[m][metric]) for m in ['single','single_li','two_li','fit_li']],.4,label=metric,color=colors[i])
        ax.bar_label(bars,fmt='%.1f',fontsize=8)
    ax.set(title=f'{title} · {n} atoms',ylabel='Force RMSE (meV/Å)',xticks=range(4),xticklabels=['All single','Li single','Pair Li','Fit Li'],ylim=(0,125))
    ax.legend()
for i,m in enumerate(['pair','trio','dp_norm']):
    a1={r['target']:r for r in rows('risk_targets') if r['atoms']=='400' and r['score']==m}
    f.bar(np.arange(4)+(i-1)*.25,[int(a1[k]['hits']) for k in ['dp','mpa','mix','matter']],.25,label=m,color=colors[i])
f.axhline(121/54,ls='--',color='grey',label='random')
f.set(xticks=range(4),xticklabels=['DPA','MPA','Mix','MatterSim'],title='400 atoms · top 11 errors recovered',ylim=(0,12))
f.legend(ncol=2,fontsize=8)
fig.savefig('overview.png',dpi=150)
