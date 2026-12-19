import numpy as np, csv
from pathlib import Path
from analyze import msd,ref,models
# Each window uses 14 starting times at 30 fs spacing, as in short.csv
m=msd(**ref,step=15)
w=np.array([m[k:k+14].mean(0) for k in range(0,len(m)-13,34)])
print('AIMD windows',w.shape, np.percentile(w,[5,50,95],axis=0))
with open('structure.csv','w') as f:
 out=csv.writer(f)
 out.writerow(['system','model','initial_PS4_sets_retained_fraction','P_S_fourth_max_A','P_S_fifth_min_A'])
 for key in ['cry','qi','beta']:
  frames=[]
  for model in models:
   path=Path(model,key+'.npz')
   if not path.exists():continue
   a=np.load(path);x=a['x'];z=a['Z'];cell=a['cell']
   assert x.shape==(101,len(z),3)
   frames.append(x[0])
   d=(x[:,z==15,None]-x[:,None,z==16])@np.linalg.inv(cell)
   r=np.linalg.norm((d-np.rint(d))@cell,axis=-1)
   ids=np.sort(r.argsort()[:,:,:4],axis=-1)
   distances=np.sort(r,axis=-1)
   out.writerow([key,model,(ids==ids[:1]).all(-1).mean(),distances[:,:,3].max(),distances[:,:,4].min()])
  assert np.allclose(frames,frames[0])
