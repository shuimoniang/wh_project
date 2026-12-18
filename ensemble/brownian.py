"""QC false rejection diagnostic, never used to replace locked QC."""
import csv
import numpy as np
from scipy.fft import rfft,irfft,next_fast_len
def slopes(x):
    # x [trajectory, time, Li * xyz]. Origin-averaged squared increments by FFT.
    n=x.shape[1]
    size=next_fast_len(2*n)
    sums=np.cumsum((x*x).sum(-1),axis=1)
    auto=irfft((abs(rfft(x,n=size,axis=1))**2).sum(-1),n=size,axis=1)[:,:n]
    k=np.arange(50,101)
    y=(sums[:,-1,None]-sums[:,k-1]+sums[:,n-k-1]-2*auto[:,k])/(n-k)
    t=k*.1
    def fit(t,y):
        v=t-t.mean()
        return y@v/(v@v)
    return fit(np.log(t),np.log(y)),fit(t,y)
rng=np.random.default_rng(1729)
rows=[]
for ratio in [1,3]:
    for ions in [20,80]:
        alphas=[]; slopes_D=[]
        for _ in range(120):
            x=rng.normal(size=(30,334,ions*3))
            x[:,:,2::3]*=np.sqrt(ratio)
            x=x.cumsum(1)
            a,d=slopes(x)
            alphas.extend(a)
            slopes_D.extend(d)
        a=np.array(alphas).reshape(-1,3)
        d=np.array(slopes_D).reshape(-1,3)
        consistent=(abs(d/np.median(d,axis=1)[:,None]-1)<=.3).all(1)
        ok=((a>=.8)&(a<=1.2)).all(1)
        rows.append([ratio,ions,len(a),(a.min(1)<=.76707634).mean(),(~ok).mean(),(~consistent).mean(),(~(ok&consistent)).mean()])
with open('brownian.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('anisotropy ions triples p_min_le_observed p_alpha_fail p_D_fail p_either_fail'.split())
    w.writerows(rows)
