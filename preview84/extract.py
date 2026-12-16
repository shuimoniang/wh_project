import numpy as np,json,glob,ase.io,os
from pathlib import Path
out=Path(__file__).resolve().parent
os.chdir(out.parent)
for f in sorted(glob.glob('results/recheck/combined84/current/qc/qi_zig2_700*/production_qc.json')):
 p=json.load(open(f))['run']; name='_'.join(p.split('_')[-2:]); dest=out/(name+'.npz')
 if dest.exists():continue
 frames=[]
 for step in range(10000,110001,500):
  with ase.io.Trajectory(f'{p}/chunk-{step:09}/trajectory.traj') as tr:
   a=tr[-1]
   frames.extend([a.positions] if step==10000 else [b.positions for b in tr])
 C=a.cell.array;s=np.array(a.get_chemical_symbols());x=np.array(frames)@np.linalg.inv(C);assert len(x)==10001
 d=np.diff(x,axis=0);d-=np.rint(d);assert abs(d).max()<.45
 y=np.concatenate([np.zeros_like(x[:1]),np.cumsum(d@C,axis=0)])
 y-=np.average(y[:,s!='Li'],axis=1,weights=a.get_masses()[s!='Li'])[:,None]
 lag=np.array([1,5,10,25,50,100,200,300,500,750,1000,1250,1500,1750,2000,2250,2500])
 ms=np.array([((y[t:]-y[:-t])**2).sum(2).mean(0) for t in lag])
 z=x[:-1:10];v=z[:,s=='Li',None]-z[:,None,s=='S'];r=np.linalg.norm((v-np.rint(v))@C,axis=-1)
 edges=np.linspace(0,4,81)
 g=np.array([np.histogram(b,edges)[0] for b in np.split(r,10)])*a.get_volume()/(100*r.shape[1]*r.shape[2]*4*np.pi/3*np.diff(edges**3))
 np.savez(dest,lag=lag*.01,ms=ms,s=s,g=g,source=p);print(name,flush=True)
