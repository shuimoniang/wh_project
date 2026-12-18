"""CrySF segment 2. All indices zero-based unless named raw_step."""
import csv, hashlib
from pathlib import Path
import numpy as np
from ase import Atoms
from ase.io import write
from scipy.ndimage import uniform_filter1d
path=Path('../data/reference/crysf_lgps_650K/XDATCAR')
assert hashlib.sha256(path.read_bytes()).hexdigest()=='06e99d4454aa2a8641982f6de20bc2bfad9232f62f3ec78416283f814384b7e8'
lines=path.read_text().splitlines()
a=Atoms('Li20Ge2P4S24',cell=np.loadtxt(lines[2:5]),pbc=True)
assert [int(l.split('=')[-1]) for l in lines[7::51]]==list(range(10,133331,10))
x=np.loadtxt([l for l in lines[7:] if not l.startswith('Direct')]).reshape(-1,50,3)
dx=np.diff(x,axis=0)
r=np.cumsum(np.concatenate([x[:1],dx-dx.round()]),axis=0)@a.cell.array
assert np.linalg.norm(np.diff(r,axis=0),axis=2).max()<1.5
r-=np.average(r[:,20:],axis=1,weights=a.get_masses()[20:])[:,None]
u=r[:,:20]
def smooth(v): return uniform_filter1d(v,20,axis=0)
m=smooth(u)
s=np.sqrt(np.maximum(0,(smooth(u*u)-m*m).sum(2)))
# windows [-24,-5] and [5,24]
d=np.linalg.norm(m[39:]-m[:-39],axis=2)
stable=np.maximum(s[39:],s[:-39])<=.7
t=np.arange(len(d))+14
cut=int(len(x)*.3)
def events(th,lo,hi):
    out=[]
    for i in range(20):
        idx=np.where((t>=lo+24)&(t<hi-24)&stable[:,i]&(d[:,i]>=th))[0]
        for cl in np.split(idx,np.where(np.diff(idx)>40)[0]+1):
            if len(cl):
                j=cl[d[cl,i].argmax()]
                out.append((int(t[j]),i,d[j,i]))
    return sorted(out)
for th in [1.5,2,2.5]: print('dev',th,len(events(th,0,cut)))
ev=events(2,cut,len(x))
print('held',len(ev))
def save(name,header,rows):
    with open(name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
save('events','frame raw_step time_ps atom distance_A',[(j,(j+1)*10,j*.015,i,v) for j,i,v in ev])
rng=np.random.default_rng(1729)
pairs=[]; used=[]
for k in rng.permutation(len(ev)):
    j,i,v=ev[k]
    if any(abs(j-z)<50 for z in used): continue
    ok=(t>=cut+24)&(t<len(x)-24)&stable[:,i]&(d[:,i]<.5)&(abs(t-j)<=200)
    for z in used+[j]: ok &= abs(t-z)>=50
    for b,h,_ in ev:
        if h==i: ok &= abs(t-b)>=50
    if ok.any():
        l=rng.choice(np.where(ok)[0])
        pairs.append((j,int(t[l]),i,v,d[l,i]))
        used.extend([j,t[l]])
    if len(pairs)==24: break
print(len(pairs))
save('matched_controls','event control atom event_A control_A',pairs)
frames=[]
for j in used:
    a.set_scaled_positions(x[j])
    a.info['frame']=int(j)
    frames.append(a.copy())
write('local/event.xyz',frames,format='extxyz')
# Published centers are in the original cell frame. Use wrapped coordinates.
sites=np.loadtxt(path.with_name('SitesMap.dat'))[:,1:4]
cell=a.cell.lengths()
def assignment(j,i):
    delta=x[j-24:j+25,i,None,:]-sites/cell
    lab=np.linalg.norm((delta-delta.round())*cell,axis=2).argmin(axis=1)
    result=[]
    for seq in [lab[:20],lab[-20:]]:
        count=np.bincount(seq)
        result.extend([count.argmax()+1,count.max()/20])
    return result
save('site_check','event control atom e_from e_occ1 e_to e_occ2 c_from c_occ1 c_to c_occ2',
     [[j,l,i,*assignment(j,i),*assignment(l,i)] for j,l,i,*_ in pairs])
