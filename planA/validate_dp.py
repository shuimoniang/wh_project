import numpy as np, torch
from deepmd.calculator import DP
from ase.io import read
torch.serialization.add_safe_globals([np._core.multiarray.scalar,np.dtype,type(np.dtype("float64")),type(np.dtype("int64"))])
a=read('sample.xyz',index=0)
a.calc=DP(model='compatible.pt')
F=a.get_forces()
assert np.allclose(F,np.load('dp/static.npz')['F'][0])
for el in ['Li','S']:
 i=a.get_chemical_symbols().index(el)
 j=np.argmax(abs(F[i]))
 h=1e-4
 p=a.positions.copy()
 a.positions[i,j]=p[i,j]+h
 e1=a.get_potential_energy()
 a.positions[i,j]=p[i,j]-h
 e2=a.get_potential_energy()
 a.positions[:]=p
 fd=(e2-e1)/(2*h)
 print(el,i,j,F[i,j],fd)
 assert abs(fd-F[i,j])<1e-4
