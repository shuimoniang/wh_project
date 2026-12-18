"""Paired initial conditions. Preserve raw trajectories for matched analysis."""
import csv,time,sys
from pathlib import Path
import numpy as np
from ase import units
from ase.io import read,Trajectory
from ase.md.verlet import VelocityVerlet
from ase.md.nose_hoover_chain import NoseHooverChainNVT
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution,Stationary
from hybrid import Hybrid

def run(calc,mode,name):
    calc.select(name)
    if mode=='nve':
        a=read('../round2/runs/qi_zig2_900K_dp_1729/chunk-000010000/trajectory.traj')
        assert a.has('momenta') and 800<a.get_temperature()<1200
        dyn=VelocityVerlet(a,units.fs)
        steps=500
    else:
        a=read('../data/reference/crysf_lgps_650K/first_frame.extxyz')
        MaxwellBoltzmannDistribution(a,temperature_K=650,rng=np.random.default_rng(1729))
        Stationary(a)
        dyn=NoseHooverChainNVT(a,units.fs,temperature_K=650,tdamp=100*units.fs)
        steps=1020
    a.calc=calc
    start=time.monotonic()
    with Trajectory(f'local/{mode}_{name}.traj','w') as tr,open(f'local/{mode}_{name}.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('fs total_eV T_K min_A net_force wall_s'.split())
        for j in range(steps+1):
            if j: dyn.run(1)
            if j%5: continue
            dist=a.get_all_distances(mic=True)
            np.fill_diagonal(dist,np.inf)
            row=[j,a.get_total_energy(),a.get_temperature(),dist.min(),np.linalg.norm(a.get_forces().sum(0)),time.monotonic()-start]
            w.writerow(row)
            assert np.isfinite(row).all() and row[3]>1 and 100<row[2]<2000
            tr.write(a)
            if j%100==0:
                print(mode,name,*row,flush=True)
                f.flush()
if __name__=='__main__':
    calc=Hybrid()
    try:
        for mode in sys.argv[1:]:
            assert mode in ('nve','nvt')
            for name in ('mix','dp','mpa'): run(calc,mode,name)
    finally:
        calc.close()
