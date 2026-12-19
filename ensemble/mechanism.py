"""Resolve 5-to-10 ps growth into mobility and signed memory with identical origins."""
import csv,sys,json
from pathlib import Path
import numpy as np
sys.path[:0]=['../github-latest','../round2']
from scripts.analyze_transport import read_positions,framework_center_displacement,window_fit
from tidynamics import msd
def paths(repeat=False):
    for name in ['dp','mpa','matter']:
        key=f'qi_zig2_900K_{name}_1729'
        yield name,1729,Path('../round2/runs')/key,Path('../round2/qc')/key
    yield 'mix',1729,Path('local/qi_zig2_900K_mix_1729'),Path('local/qi_qc')
    if repeat:
        yield 'mix',2718,Path('local/qi_zig2_900K_mix_2718'),Path('local/qc2718')
        yield 'matter',2718,Path('local/control/runs/qi_zig2_900K_matter_2718'),Path('local/control/qc')
def analysis():
    rows=[]; fits=[]
    for name,seed,folder,qc in paths('--repeat' in sys.argv):
        p=json.loads((qc/'production_qc.json').read_text())
        frame,x=read_positions(folder,'continuous',11001)
        li=frame.numbers==3
        axis=frame.cell[2]/np.linalg.norm(frame.cell[2])
        x=x[1000:]
        u=x[:,li]-framework_center_displacement(x,li,frame.get_masses())[:,None,:]
        for j,r in enumerate([u,*np.array_split(u,3)]):
            c=(r@axis)[...,None]
            for direction,v in [('total',r),('c',c),('ab',r-c*axis)]:
                a=v[500:-500]-v[:-1000]
                b=v[1000:]-v[500:-500]
                def sq(x): return (x*x).sum(-1)
                base=(sq(a)+sq(b)).mean()
                cross=2*(a*b).sum(-1).mean()
                actual=sq(a+b).mean()
                assert np.isclose(base+cross,actual)
                curves=np.array([msd(t) for t in v.transpose(1,0,2)])
                t=np.arange(len(v))*.01
                dim={'total':3,'c':1,'ab':2}[direction]
                lo,hi=(5,10) if j else (10,25)
                fit=window_fit(t,curves.mean(0),lo,hi,dim)
                if direction=='total':
                    ref=p['blocks'][j-1]['log_slope'] if j else None
                    if j: assert np.isclose(fit['log_slope'],ref)
                    else: assert np.isclose(fit['candidate_D_cm2_per_s'],p['candidate_D_cm2_s'],atol=1e-12)
                rows.append([name,seed,j,direction,base/2,cross,cross/base,actual,fit['log_slope'],fit['candidate_D_cm2_per_s']])
                if direction=='total':
                    for i in range(20):
                        y=(curves.sum(0)-curves[i])/19
                        f=window_fit(t,y,lo,hi,3)
                        fits.append([name,seed,j,i,f['log_slope'],f['candidate_D_cm2_per_s']])
    for file,header,data in [('memory','model seed block direction mean5_A2 cross_A2 memory msd10_A2 alpha D',rows),
                              ('delete_li','model seed block atom alpha D',fits)]:
        with open(file+'.csv','w') as stream:
            w=csv.writer(stream,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(data)
if __name__=='__main__': analysis()
