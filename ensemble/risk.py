"""Exploratory top-20% retrieval of high frame-wise Li force RMSE."""
import csv
import numpy as np
from scipy.stats import spearmanr
import matplotlib.pyplot as plt
w=.34885369697399476
def rho(a,b): return spearmanr(a,b)[0]
rows=[]
for n in [50,400]:
    p=np.load(f'gram{n}.npz')
    g=p['group']
    groups=np.unique(g)
    def norm(v): return np.sqrt(v@p['G'][:,1]@v)
    m,b,d,r=np.eye(7)[3:]
    pair=norm(m-d)
    tri=np.sqrt((pair**2+norm(m-b)**2+norm(b-d)**2)/3)
    k=int(np.ceil(len(g)*.2))
    def top(x): return np.argsort(x).argsort()>=len(x)-k
    def center(x):
        return np.concatenate([y-y.mean() for h in groups if len(y:=x[g==h])>1])
    fig,axes=plt.subplots(1,4,figsize=(12,3),layout='constrained')
    for ax,(target,v) in zip(axes,dict(dp=d,mpa=m,mix=w*m+(1-w)*d,matter=b).items()):
        e=norm(v+r)
        for name,x in dict(pair=pair,trio=tri,dp_norm=norm(d),mpa_norm=norm(m)).items():
            hits=sum(top(x)&top(e))
            expected=sum(top(x)[g==h].sum()*top(e)[g==h].mean() for h in groups)
            drops={h:rho(x[g!=h],e[g!=h]) for h in groups}
            rows.append([n,target,name,k,hits,k*k/len(g),expected,hits*len(g)/k**2,rho(x,e),rho(center(x),center(e)),min(drops.values()),min(drops,key=drops.get),','.join(h for h in groups if drops[h]*rho(x,e)<0)])
        ax.scatter(pair*1000,e*1000,c=np.unique(g,return_inverse=True)[1],cmap='tab10',s=16)
        ax.set_title(f'{target}   ρ={rho(pair,e):.2f}')
    fig.supxlabel('MPA–DPA Li disagreement (meV/Å)')
    fig.supylabel('Li force RMSE (meV/Å)')
    fig.savefig(f'risk{n}.png',dpi=160)
with open('risk_targets.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('atoms target score k hits random_expected stratified_expected fold rho centered_rho min_drop_rho min_group sign_flips'.split())
    writer.writerows(rows)
