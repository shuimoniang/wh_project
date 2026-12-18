"""Compare Li-force error screening with inexpensive magnitude controls."""
import csv
import numpy as np
from scipy.stats import spearmanr
from pathlib import Path
rows=[]
for n in (50,400):
    if not Path(f'gram{n}.npz').exists(): continue
    p=np.load(f'gram{n}.npz')
    h=p['G'][:,1]
    def norm(v):
        return np.sqrt(v@h@v)
    # H contains forces of six models and negative DFT.
    eye=np.eye(7)
    mpa,dp,minus_ref=eye[[3,5,6]]
    err=norm(dp+minus_ref)
    for method,v in [('dp_strength',dp),('mpa_strength',mpa),('pair_disagreement',mpa-dp)]:
        u=norm(v)
        k=int(np.ceil(len(u)/5))
        chosen=u.argsort()[-k:]
        hits=len(set(chosen)&set(err.argsort()[-k:]))
        # Remove group means to check whether ranking merely recognizes hot groups.
        def center(x):
            y=x.copy()
            for group in np.unique(p['group']):
                mask=p['group']==group
                y[mask]-=x[mask].mean()
            return y
        rows.append([n,method,spearmanr(u,err).statistic,spearmanr(center(u),center(err)).statistic,
                     k,hits,err[chosen].mean()/err.mean()])
with open('screen.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('atoms method rho centered_rho selected hits enrichment'.split())
    w.writerows(rows)
