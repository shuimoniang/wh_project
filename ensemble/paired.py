import csv
import numpy as np
import matplotlib.pyplot as plt
pairs=np.loadtxt('matched_controls.csv',delimiter=',',skiprows=1)[:,:3].astype(int)
def load(name):
    p=np.load('local/event_'+name+'.npz')
    assert np.array_equal(p['frame'],pairs[:,:2].ravel())
    assert (p['Z']==np.repeat([3,32,15,16],[20,2,4,24])).all()
    return p['F'][:,:20]
m,d=load('mpa'),load('dp')
def atom(f):
    return np.linalg.norm(f[np.arange(len(f)),pairs[:,2].repeat(2)],axis=1)
scores=dict(pair=atom(m-d),dp=atom(d),mpa=atom(m),frame=np.sqrt(((m-d)**2).mean((1,2))))
blocks=(pairs[:,0]-3999)//667
groups=np.unique(blocks)
draws=np.random.default_rng(1729).choice(groups,(4000,len(groups)))
idx=[np.concatenate([np.flatnonzero(blocks==g) for g in draw]) for draw in draws]
fig,axes=plt.subplots(1,4,figsize=(12,3),layout='constrained')
with open('paired.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('score blocks pairs wins median_delta lo hi'.split())
    for ax,(name,x) in zip(axes,scores.items()):
        diff=x[::2]-x[1::2]
        lo,hi=np.percentile([np.median(diff[i]) for i in idx],[2.5,97.5])
        w.writerow([name,len(groups),len(diff),sum(diff>0),np.median(diff),lo,hi])
        ax.scatter(pairs[:,0]*.015,diff*1000,s=16)
        ax.axhline(0,color='grey')
        ax.set_title(f'{name}   n={len(diff)}')
fig.supxlabel('Event time (ps)')
fig.supylabel('Event − control (meV/Å)')
fig.savefig('paired.png',dpi=160)
with open('force_disagreement.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['frame','atom','event',*scores])
    w.writerows(zip(pairs[:,:2].ravel(),pairs[:,2].repeat(2),np.tile([1,0],len(pairs)),*scores.values()))
