"""Frozen LGPS weights on composition-selected LiPS-25 test frames."""
import csv
from ase.io import iread
import numpy as np
from hybrid import Hybrid,W
def main():
    calc=Hybrid('cpu')
    rows=[]
    try:
        for i,a in enumerate(iread('local/test.extxyz')):
            if a.get_chemical_formula(empirical=True)=='Li3PS4': group='Li3PS4'
            elif a.info.get('label')=='AIMD_li3ps4':
                assert a.get_chemical_formula()=='Li48P16S63'
                group='Li48P16S63'
            else: continue
            assert a.pbc.all()
            ref=a.get_forces()
            a.calc=calc
            mix=a.get_forces()
            m,d=[v[1] for v in calc.parts]
            assert np.allclose(mix,W*m+(1-W)*d)
            for scope,mask in [('Li',a.numbers==3),('all',a.numbers>0)]:
                err=[(v-ref)[mask]*1000 for v in [m,d,mix,(m+d)/2]]
                rows.append([group,i,scope,mask.sum(),*[np.sqrt(np.mean(e**2)) for e in err],np.mean(err[0]*err[1])])
            print(group,i,flush=True)
    finally: calc.close()
    assert len(rows)==88
    with open('transfer_frames.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('group index scope count mpa dp mix equal cross'.split())
        w.writerows(rows)
    with open('transfer.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('group scope frames mpa dp mix equal wins_mpa wins_dp residual_cosine'.split())
        for g in ['Li3PS4','Li48P16S63']:
            for s in ['Li','all']:
                data=np.array([r[4:] for r in rows if r[0]==g and r[2]==s])
                assert np.isfinite(data).all()
                rmse=np.sqrt((data[:,:4]**2).mean(0))
                w.writerow([g,s,len(data),*rmse,*(data[:,2,None]<data[:,:2]).sum(0),data[:,4].mean()/np.prod(rmse[:2])])
if __name__=='__main__': main()
