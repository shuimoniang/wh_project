import sys
import numpy as np
from ase.io import read
from predict import calc,name
frames=read('local/event.xyz',':')
f=[]
for a in frames:
    a.calc=calc
    f.append(a.get_forces())
assert np.isfinite(f).all()
np.savez('local/event_'+name+'.npz',F=f,frame=[a.info['frame'] for a in frames],Z=[a.numbers for a in frames])
