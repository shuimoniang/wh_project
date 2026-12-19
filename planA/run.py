import sys,time
from pathlib import Path
import numpy as np, torch
from ase import units
from ase.io import read,write
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution,Stationary
from ase.md.nose_hoover_chain import NoseHooverChainNVT
name=sys.argv[1]
out=Path(name)
out.mkdir(exist_ok=True)
assert torch.cuda.is_available()
print(torch.cuda.get_device_name())
if name=='matter':
 from mattersim.forcefield import MatterSimCalculator
 calc=MatterSimCalculator(load_path=str(Path('matter.pth').resolve()),device='cuda',compute_stress=False)
elif name=='mpa':
 from mace.calculators import MACECalculator
 calc=MACECalculator(model_paths='mpa.model',device='cuda',default_dtype='float32')
elif name=='dp':
 torch.serialization.add_safe_globals([np._core.multiarray.scalar,(np._core.multiarray.scalar,"numpy.core.multiarray.scalar"),np.dtype,type(np.dtype("float64")),type(np.dtype("int64"))])
 from deepmd.calculator import DP
 calc=DP(model='compatible.pt')
else: raise ValueError(name)
base=Path('../github-latest/data')
frames=read('sample.xyz',index=':')
energies=[];forces=[]
for a in frames:
 a.calc=calc
 energies.append(a.get_potential_energy())
 forces.append(a.get_forces())
assert torch.cuda.max_memory_allocated()>0
print('GPU peak bytes',torch.cuda.max_memory_allocated())
np.savez(out/'static.npz',E=energies,F=forces)
for key,a,T in [('cry',frames[0].copy(),650),('qi',read(base/'qi_zig2_relaxed.cif'),700),('beta',read(base/'beta_li3ps4_cells/beta_li3ps4_598K.extxyz'),598)]:
 path=out/(key+'.npz')
 if path.exists(): continue
 a.calc=calc
 MaxwellBoltzmannDistribution(a,temperature_K=T,rng=np.random.default_rng(1729))
 Stationary(a)
 dyn=NoseHooverChainNVT(a,timestep=units.fs,temperature_K=T,tdamp=100*units.fs)
 data=[]
 start=time.monotonic()
 for i in range(101):
  if i: dyn.run(10)
  data.append((a.positions.copy(),a.get_temperature(),a.get_potential_energy()))
  if i%20==0: print(key,i*10,data[-1][1],time.monotonic()-start)
  assert 0<data[-1][1]<3000
 x,temp,E=map(np.array,zip(*data))
 np.savez(path,x=x,temp=temp,E=E,Z=a.numbers,cell=a.cell.array)
