"""Rank individual Li errors within each frame without pooling different systems."""
import numpy as np
from scipy.stats import spearmanr
from ase.io import read
import csv
frames=read('local/lgps.extxyz',':')
out=[]
for n in (50,400):
    a=[x for x in frames if len(x)==n]
    mask=np.array([x.numbers==3 for x in a])
    def li(f):
        return f[mask].reshape(len(a),-1,3)
    ref=li(np.array([x.get_forces() for x in a]))
    def load(name):
        p=np.load('local/'+name+('400' if n==400 else '')+'.npz')
        assert list(p['ids'])==[x.info['source_id'] for x in a]
        return li(p['F'])
    m,d=load('mpa'),load('dp')
    norm=lambda x:np.linalg.norm(x,axis=2)
    err=norm(d-ref)
    k=err.shape[1]//5
    for name,y in [('DPA',norm(d)),('pair',norm(m-d))]:
        rho=[spearmanr(u,e).statistic for u,e in zip(y,err)]
        hits=[len(set(u.argsort()[-k:])&set(e.argsort()[-k:])) for u,e in zip(y,err)]
        out.append([n,name,len(a),k,np.median(rho),sum(hits),len(a)*k,np.mean(hits)/k])
with open('atoms.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('atoms method frames k median_rho hits total recall'.split())
    w.writerows(out)
