from pathlib import Path
import numpy as np
from ase.io import read
from scripts import post_physics as p
from scripts.framework_order import intensity,strong_vectors
from scripts.analyze_transport import transport_curves
p.models=['mpa','matter','dp']
p.names=['aimd']+p.models
p.C=dict(zip(p.names,p.C.values()))
root=Path('../planA')
a=read(root/'sample.xyz',index=0)
xyz={}
for m in p.names:
 z=np.load(root/'aimd.npz' if m=='aimd' else root/m/'cry.npz')
 assert np.array_equal(z['Z'],a.numbers) and np.allclose(z['cell'],a.cell.array)
 x=z['x'][:67:2] if m=='aimd' else z['x'][::3]
 assert len(x)==34 and np.allclose(x[0],a.positions)
 d=np.diff(x,axis=0)/a.cell.lengths()
 xyz[m]=np.concatenate([x[:1],x[:1]+np.cumsum((d-np.rint(d))*a.cell.lengths(),axis=0)])
p.local(a,xyz)
plt=p.plt
mask=a.numbers!=3
peaks,start=strong_vectors(a.get_scaled_positions()[mask])
fig,axes=plt.subplots(4,3,figsize=(11,9),layout='constrained')
order=[];heat=[];elem=[];matched=[]
for i,(m,x) in enumerate(xyz.items()):
 vals=[intensity(y[mask]/a.cell.lengths(),peaks).sum()/start.sum() for y in x]
 t=np.arange(len(x))*.03
 axes[i,2].plot(t,vals,color=p.C[m]);axes[i,2].axhline(.35,ls=':',color='k')
 axes[i,2].set(xlabel='Time (ps)',title=m+' / coherence',ylim=(0,1.1))
 order.extend(zip([m]*len(t),t,vals))
 for j,s in enumerate(['Li','P']):
  v=p.distances(x,a,s);grid=[]
  for k,block in enumerate(np.split(v[:33],3)):
   r,g=p.rdf(block,a,.1);grid.append(g)
   heat.extend([m,s,k*.33,h,y] for h,y in zip(r,g))
  im=axes[i,j].imshow(np.array(grid).T,origin='lower',extent=[0,.99,0,4],aspect='auto',vmin=0,vmax=[5,25][j],cmap='magma')
  axes[i,j].set(ylim=(1.5,4),xlabel='Time (ps)',ylabel='r (Å)',title=m+' / '+s+'–S')
  fig.colorbar(im,ax=axes[i,j])
 curves=transport_curves(x,~mask,a.get_masses(),a.cell.array)
 for k in range(1,12):
  v=p.direct(x,a,k)
  elem.append([m,k*.03,len(x)-k,*v.values()])
  for key in ['Li','framework']:
   y=curves[key.lower()+'_msd_A2'][k]
   np.testing.assert_allclose(y,v[key],atol=1e-9,rtol=0)
   matched.append([m,key,k*.03,len(x)-k,y,v[key]])
p.save(9)
p.table('order','source time_ps coherence',order)
p.table('heat','source element start_ps r_A g',heat)
p.table('matched','source species lag_ps origins FFT direct',matched)
p.table('elements','source lag_ps origins Li framework S P Ge',elem)
fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for j,s in enumerate(['Li','framework']):
 for m in p.names:
  q=[r for r in matched if r[:2]==[m,s]]
  axes[j].plot([r[2] for r in q],[r[4] for r in q],label=m,c=p.C[m])
 axes[j].set(xlabel='Lag (ps)',ylabel='MSD (Å²)',title=s+' / first 0.99 ps')
axes[0].legend()
p.save(3)
