"""Analyze short trajectories on fixed time grids; no diffusion fits."""
import csv,sys
import numpy as np
from ase.io import read
from ase.geometry import find_mic
models=['mix','dp','mpa']
def save(path,header,rows):
    with open(path+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
def stats(mode,name):
    x=np.loadtxt(f'local/{mode}_{name}.csv',delimiter=',',skiprows=1)
    assert np.array_equal(x[:,0],np.arange(0,501 if mode=='nve' else 1021,5))
    return x.T
def nve():
    rows=[]
    for model in models:
        t,e,T,d,f,s=stats('nve',model)
        de=(e-e[0])*1000/50
        rows.append([model,np.polyfit(t/1000,de,1)[0],abs(de).max(),de[-1],T.mean(),T.min(),T.max(),d.min(),f.max(),s[-1]-s[0]])
    save('nve_drift','model slope_meV_atom_ps max_meV_atom end_meV_atom mean_K min_K max_K min_A max_net_force seconds',rows)
def nvt():
    rows=[]; curves=[]; metrics=[]
    edges=np.arange(0,4.401,.1)
    for model in ['aimd']+models:
        if model=='aimd':
            frames=read('../data/reference/crysf_lgps_650K/XDATCAR',':69',format='vasp-xdatcar')
            temp=['']*3
            initial=frames[0]
        else:
            frames=read(f'local/nvt_{model}.traj','::3')
            t,e,T,d,f,s=stats('nvt',model)
            temp=[T[::3].mean(),d.min(),s[-1]-s[0]]
            if model=='mix': vel=frames[0].get_velocities()
            assert np.allclose(vel,frames[0].get_velocities())
        assert len(frames)==69 and np.allclose(frames[0].positions,initial.positions)
        assert all(np.array_equal(a.numbers,initial.numbers) and np.allclose(a.cell,initial.cell) for a in frames)
        li=initial.numbers==3
        sulfur=initial.numbers==16
        x=np.array([a.positions for a in frames])
        L=initial.cell.lengths()
        dx=np.diff(x,axis=0)
        dx-=L*np.round(dx/L)
        assert np.linalg.norm(dx,axis=2).max()<1.5
        dx-=np.average(dx[:,~li],axis=1,weights=initial.get_masses()[~li])[:,None]
        u=np.concatenate([np.zeros_like(x[:1]),dx.cumsum(0)])
        for lag in (5,10,20,40,60):
            msd=((u[lag:]-u[:-lag])**2).sum(2)
            rows.append([model,lag*15,len(msd),msd[:,li].mean(),msd[:,~li].mean()])
        v=x[:,li,None,:]-x[:,None,sulfur,:]
        dist=np.linalg.norm(v-L*np.round(v/L),axis=-1)
        g=np.histogram(dist,edges)[0]*initial.get_volume()/(dist.size*4*np.pi/3*np.diff(edges**3))
        if model=='aimd': ref=g
        curves.extend([[model,r,y] for r,y in zip(edges[:-1]+.05,g)])
        metrics.append([model,*temp,np.mean(abs(g-ref)),(dist<3).sum()/(len(x)*li.sum())])
    save('short_msd','model lag_fs origins Li_A2 framework_A2',rows)
    save('rdf','model r_A g_Li_S',curves)
    save('short_metrics','model mean_K min_A seconds rdf_MAE CN_3A',metrics)
if __name__=='__main__':
    for mode in sys.argv[1:]: {'nve':nve,'nvt':nvt}[mode]()
