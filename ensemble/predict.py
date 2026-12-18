import os
import sys, time
from pathlib import Path
import numpy as np
from ase.io import read
name=sys.argv[1]
if name in ('mace','mpa'):
    from mace.calculators import MACECalculator
    weights='../planA/mpa.model' if name=='mpa' else str(next(Path('../migration/weights').glob('*epoch*model')))
    calc=MACECalculator(model_paths=weights,device=os.getenv('POT_DEVICE','cpu'),default_dtype='float32')
elif name=='dp':
    import torch
    torch.serialization.add_safe_globals([np._core.multiarray.scalar,(np._core.multiarray.scalar,"numpy.core.multiarray.scalar"),np.dtype,type(np.dtype("float64")),type(np.dtype("int64"))])
    from deepmd.calculator import DP
    calc=DP(model='../planA/compatible.pt')
elif name=='matter':
    from mattersim.forcefield import MatterSimCalculator
    calc=MatterSimCalculator(load_path=str(Path('../planA/matter.pth').resolve()),device=os.getenv('POT_DEVICE','cpu'),compute_stress=False)
else:
    from scripts.smoke_models import calculator
    calc=calculator(name,None)
if __name__=="__main__":
    f=[]; ids=[]; start=time.time()
    for a in read('local/lgps.extxyz',':'):
        if len(a)!=int(sys.argv[2]): continue
        ids.append(a.info['source_id'])
        a.calc=calc
        f.append(a.get_forces())
        if len(f)%10==1: print(len(f),time.time()-start)
    assert len(f)==(46 if sys.argv[2]=="50" else 54) and np.isfinite(f).all()
    np.savez_compressed('local/'+name+("" if sys.argv[2]=="50" else sys.argv[2])+".npz",F=f,ids=ids)
