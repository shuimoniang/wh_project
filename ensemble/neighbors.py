"""Check DPA2 neighbor capacities, including periodic images."""
from ase.io import read
import numpy as np
import csv,itertools
def neighbors(a):
    # bounded image search for these cells, positions wrapped
    assert np.linalg.norm(np.linalg.inv(a.cell.array),axis=0).max()*9<2
    r=a.get_positions(wrap=True)
    shifts=np.array(list(itertools.product(range(-2,3),repeat=3)))@a.cell.array
    v=r[:,None,None,:]-r[None,:,None,:]+shifts
    dist=np.linalg.norm(v,axis=3).reshape(len(a),-1)
    dist[dist<1e-8]=np.inf
    return dist
if __name__=="__main__":
    a=next(a for a in read('local/lgps.extxyz',':') if len(a)==50)
    with open('neighbors.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('axis h cutoff capacity max_count over_capacity changed_centers'.split())
        for k,h in itertools.product(range(3),[.001,.003,.01]):
            b=a.copy()
            b.positions[0,k]+=h
            plus=neighbors(b)
            b.positions[0,k]-=2*h
            minus=neighbors(b)
            for cutoff,n in [(9,120),(4,40)]:
                def chosen(dist):
                    return (dist<=cutoff)&(dist<=np.partition(dist,n-1,axis=1)[:,n-1,None])
                count=(plus<=cutoff).sum(1)
                swaps=np.where((chosen(plus)!=chosen(minus)).any(1)&(count>=n))[0]
                w.writerow([k,h,cutoff,n,count.max(),sum(count>n),' '.join(map(str,swaps))])
