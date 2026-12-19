import numpy as np,csv
from ase.io import read
from ase.data import atomic_masses
from pathlib import Path
from itertools import combinations
ref=np.load('aimd.npz')
models=['mpa','matter','dp']
def msd(x,Z,cell,step):
 d=np.diff(x,axis=0)@np.linalg.inv(cell)
 x=np.concatenate([np.zeros_like(x[:1]),np.cumsum((d-np.rint(d))@cell,axis=0)])
 x-=np.average(x[:,Z!=3],axis=1,weights=atomic_masses[Z[Z!=3]])[:,None,:]
 r=x[::30//step]
 sq=((r[20:]-r[:-20])**2).sum(-1)
 return np.stack([sq[:,Z==z].mean(1) for z in [3,16]],axis=1)
with open('short.csv','w') as f:
 w=csv.writer(f);w.writerow(['system','model','T_last_half_K','Li_MSD_A2','S_MSD_A2'])
 m=msd(**ref,step=15)
 for key,u in [('all',m),('first',m[:14])]:w.writerow(['cry','AIMD_'+key,'',*u.mean(0)])
 for name in ['mace','chgnet','m3gnet']:
  folder=Path('../results/pilot/crysf_lgps_650K_'+name+'_1729')
  a=sum([read(folder/f'chunk-{n:09}/trajectory.traj',':') for n in [500,1000]],[])
  assert len(a)==101 and np.allclose(a[0].positions,ref['x'][0])
  w.writerow(['cry',name,np.mean([i.get_temperature() for i in a[51:]]),*msd(np.array([i.positions for i in a]),a[0].numbers,a[0].cell.array,10).mean(0)])
 for key in ['cry','qi','beta']:
  for name in models:
   path=Path(name)/(key+'.npz')
   if not path.exists():continue
   a=np.load(path)
   assert a['x'].shape[0]==101 and all(np.isfinite(v).all() for v in a.values())
   if key=='cry':assert np.allclose(a['x'][0],ref['x'][0])
   w.writerow([key,name,a['temp'][51:].mean(),*msd(a['x'],a['Z'],a['cell'],10).mean(0)])
with open('pairs.csv','w') as f:
 w=csv.writer(f);w.writerow(['a','b','Li_force_component_RMS_eV_A','overall_force_component_RMS_eV_A','centered_E_RMS_meV_atom'])
 for a,b in combinations(models,2):
  if not all(Path(k,'static.npz').exists() for k in [a,b]):continue
  s,t=[np.load(k+'/static.npz') for k in [a,b]]
  delta=s['F']-t['F']
  assert delta.shape==(12,50,3) and np.isfinite(delta).all()
  w.writerow([a,b,np.sqrt(np.mean(delta[:,ref['Z']==3]**2)),np.sqrt(np.mean(delta**2)),np.std(s['E']-t['E'])*20])
