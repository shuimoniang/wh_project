"""Energy minus integrated force across the Li y neighbor crossing."""
import csv
from predict import calc,name
from neighbors import neighbors
from ase.io import read
import numpy as np
assert name=='dp'
a=next(a for a in read('local/lgps.extxyz',':') if len(a)==50)
a.calc=calc
y=a.positions[0,1]
prev=None
with open('crossing.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('offset_A energy_eV force_y residual_eV changed_centers'.split())
    for offset in np.linspace(-.003,.003,25):
        a.positions[0,1]=y+offset
        e=a.get_potential_energy()
        fy=a.get_forces()[0,1]
        d=neighbors(a)
        sel=d<=np.partition(d,119,axis=1)[:,119,None]
        residual=0; changed=[]
        if prev is not None:
            x0,e0,f0,s0=prev
            residual=e-e0+.5*(offset-x0)*(fy+f0)
            changed=np.where((sel!=s0).any(1))[0]
        w.writerow([offset,e,fy,residual,' '.join(map(str,changed))])
        prev=offset,e,fy,sel
