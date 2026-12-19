import numpy as np, hashlib
from ase.io import read,write
from pathlib import Path
f=Path('../data/reference/crysf_lgps_650K/XDATCAR')
assert hashlib.sha256(f.read_bytes()).hexdigest()=='06e99d4454aa2a8641982f6de20bc2bfad9232f62f3ec78416283f814384b7e8'
a=read(f,index=':',format='vasp-xdatcar')
assert len(a)==13333
assert np.allclose(a[0].positions,read(f.parent/'first_frame.extxyz').positions)
write('sample.xyz',a[::1200],format='extxyz')
np.savez('aimd.npz',x=[i.positions for i in a],Z=a[0].numbers,cell=a[0].cell.array)
