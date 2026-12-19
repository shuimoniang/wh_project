import sys,os,torch,json,fcntl,time
from pathlib import Path
from types import SimpleNamespace
from importlib.metadata import version
sys.path.insert(0,str(Path("../github-latest").resolve()))
from scripts import run_pilot as rp
import numpy as np
from ase.io import read
name,model,T,seed,src=sys.argv[1:]
folder=Path('runs')/name
folder.mkdir(parents=True,exist_ok=True)
lock=(folder/'lock').open('a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
base=Path('../planA')
weight=base/dict(matter='matter.pth',mpa='mpa.model',dp='compatible.pt')[model]
pkg=dict(matter='mattersim',mpa='mace-torch',dp='deepmd-kit')[model]
assert torch.cuda.is_available() and torch.cuda.device_count()==1
def parameters(a):
 return dict(model=model,package_version=version(pkg),ase_version=version('ase'),structure=src,structure_sha256=rp.sha256(a.structure),checkpoint_sha256=rp.sha256(weight),temperature_K=int(T),seed=int(seed),step_fs=1,tdamp_fs=100,stride=10,chunk=500,coordinate_mode='continuous',device='cuda',gpu=torch.cuda.get_device_name(),backend=pkg,torch_version=str(torch.__version__))
def calculator(*args):
 start=time.monotonic()
 if model=='matter':
  from mattersim.forcefield import MatterSimCalculator
  calc=MatterSimCalculator(load_path=str(weight.resolve()),device='cuda',compute_stress=False)
 elif model=='mpa':
  from mace.calculators import MACECalculator
  calc=MACECalculator(model_paths=str(weight),device='cuda',default_dtype='float32')
 else:
  torch.serialization.add_safe_globals([np._core.multiarray.scalar,(np._core.multiarray.scalar,'numpy.core.multiarray.scalar'),np.dtype,type(np.dtype('float64')),type(np.dtype('int64'))])
  from deepmd.calculator import DP
  calc=DP(model=str(weight))
 loaded=time.monotonic()
 a=read(src);a.calc=calc
 e=a.get_potential_energy(); f=a.get_forces()
 assert np.isfinite(e) and np.isfinite(f).all() and torch.cuda.max_memory_allocated()>0
 print(name,'load',loaded-start,'warmup',time.monotonic()-loaded,'E',e,'maxF',abs(f).max(),'gpu_bytes',torch.cuda.max_memory_allocated(),flush=True)
 return calc
rp.parameters=parameters
rp.calculator=calculator
rp.run(SimpleNamespace(model=model,structure=Path(src),checkpoint=weight,temperature=int(T),seed=int(seed),step_fs=1,stride=10,chunk=500,steps=110000,output=folder))
