"""Fixed-composition ASE potential with isolated model environments."""
import os, sys, subprocess, time, csv
from multiprocessing import Pipe
import numpy as np
from ase.calculators.calculator import Calculator, all_changes

W=.34885369697399476
def worker():
    from multiprocessing.connection import Connection
    from predict import calc,name
    import torch
    from importlib.metadata import version
    c=Connection(int(sys.argv[2]))
    print(name,version({'dp':'deepmd-kit','mpa':'mace-torch'}[name]),torch.__version__,os.getpid(),flush=True)
    while True:
        a=c.recv()
        if a is None: break
        a.calc=calc
        e,f=a.get_potential_energy(),a.get_forces()
        peak=torch.cuda.max_memory_allocated()
        if os.environ['POT_DEVICE']=='cuda': assert peak>0
        c.send((e,f,peak))

class Hybrid(Calculator):
    implemented_properties=['energy','forces']
    def __init__(self,device='cuda'):
        super().__init__()
        self.clients=[]
        self.active=(0,1)
        for name in ('mpa','dp'):
            c,s=Pipe()
            env=dict(os.environ,OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',
                     DP_INTRA_OP_PARALLELISM_THREADS='2',DP_INTER_OP_PARALLELISM_THREADS='1',
                     POT_DEVICE=device,CUDA_VISIBLE_DEVICES='0' if device=='cuda' else '-1',
                     TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD='1',PYTHONPATH='../planA/lib-'+name)
            p=subprocess.Popen([sys.executable,'-u',__file__,name,str(s.fileno())],pass_fds=[s.fileno()],env=env)
            s.close()
            self.clients.append((c,p))
    def close(self):
        for c,p in self.clients:
            try: c.send(None)
            except OSError: pass
            c.close()
            try: p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.terminate()
                p.wait()
    def select(self,name):
        self.active={'mpa':(0,),'dp':(1,),'mix':(0,1)}[name]
        self.reset()
    def calculate(self,atoms=None,properties=None,system_changes=all_changes):
        super().calculate(atoms,properties,system_changes)
        for i in self.active: self.clients[i][0].send(self.atoms)
        self.parts=[]
        for i in self.active:
            c=self.clients[i][0]
            if not c.poll(180): raise TimeoutError(i)
            e,f,peak=c.recv()
            assert f.shape==(len(self.atoms),3) and np.isfinite(e) and np.isfinite(f).all()
            self.parts.append((float(e),f.astype(float),peak))
        weights=[W,1-W] if len(self.parts)==2 else [1.]
        self.results={name:sum(w*v[k] for w,v in zip(weights,self.parts))
                      for k,name in enumerate(('energy','forces'))}

if __name__=='__main__': worker()
