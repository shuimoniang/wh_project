"""Run a checkpointed Qi Zig_2 trajectory using round2 integration code."""
import argparse,fcntl,sys,json
from pathlib import Path
from types import SimpleNamespace
from importlib.metadata import version
from hybrid import Hybrid,W
sys.path.insert(0,str(Path('../github-latest').resolve()))
from scripts import run_pilot as rp

def main():
    p=argparse.ArgumentParser()
    p.add_argument('steps',type=int,choices=range(500,110001,500),metavar='STEPS')
    p.add_argument('--seed',type=int,default=1729)
    opts=p.parse_args()
    folder=Path(f'local/qi_zig2_900K_mix_{opts.seed}')
    folder.mkdir(exist_ok=True)
    with open(folder/'lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        cfg=json.loads(Path('../round2/runs/qi_zig2_900K_dp_1729/run.json').read_text())
        src=Path(cfg['structure'])
        assert rp.sha256(src)==cfg['structure_sha256']
        assert cfg['step_fs']==1 and cfg['tdamp_fs']==100 and cfg['stride']==10 and cfg['chunk']==500
        assert cfg['temperature_K']==900 and cfg['seed']==1729 and version('ase')==cfg['ase_version']
        hashes=[rp.sha256(Path('../planA')/s) for s in ('mpa.model','compatible.pt')]
        assert hashes[1]==cfg['checkpoint_sha256']
        assert hashes[0]=='75428afe3a1d7d8062e19bcaabd5c433623cabf308242ec9fb493e38604fb638'
        cfg.update(model='mix',backend='hybrid',seed=opts.seed,weights=[W,1-W],checkpoint_sha256=hashes,
                   calculator_sha256=rp.sha256(Path('hybrid.py')),loader_sha256=rp.sha256(Path('predict.py')))
        for k in ('torch_version','gpu','package_version'): del cfg[k]
        rp.parameters=lambda args:cfg
        calc=Hybrid()
        rp.calculator=lambda *args:calc
        try:
            rp.run(SimpleNamespace(model='mix',structure=src,checkpoint=None,temperature=900,seed=opts.seed,
                                   step_fs=1,stride=10,chunk=500,steps=opts.steps,output=folder))
        finally:
            calc.close()
if __name__=='__main__': main()
