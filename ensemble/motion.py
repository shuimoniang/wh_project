"""Post hoc origin-matched decomposition and individual-Li sensitivity."""
import sys
import numpy as np
from replication import models,seeds,source,save,get
import mechanism  # registers the project transport and tidynamics module paths
from scripts.analyze_transport import read_positions,framework_center_displacement
from tidynamics import msd

def analyze(m,s):
    run,qc=source(m,s)
    a,r=read_positions(run,'continuous',11001)
    li=a.numbers==3
    x=r[1000:]
    u=x[:,li]-framework_center_displacement(x,li,a.get_masses())[:,None,:]
    assert len(u)==10001 and u.shape[1]==20 and np.max(np.linalg.norm(np.diff(u,axis=0),axis=2))<1.5
    c=a.cell[2]/np.linalg.norm(a.cell[2])
    par=(u@c)[...,None]
    out=[]
    for name,v in [('total',u),('c',par),('ab',u-par*c)]:
        # Use /6 for all projections so that they sum to total tracer D.
        def fit(y,t):
            q=t-t.mean()
            return np.tensordot(q,y,axes=1)/(q@q)*1e-4/6
        curves=np.column_stack([msd(w) for w in v.transpose(1,0,2)])
        ion=fit(curves[1000:2501],np.arange(1000,2501)*.01)
        D=ion.mean()
        common=fit(msd(v.mean(1))[1000:2501],np.arange(1000,2501)*.01)
        internal=fit(np.mean([msd(w) for w in (v-v.mean(1,keepdims=True)).transpose(1,0,2)],0)[1000:2501],np.arange(1000,2501)*.01)
        assert abs(common+internal-D)<1e-12
        if name=='total':
            target=get(qc/'production_qc.json')['candidate_D_cm2_s']
            assert abs(D-target)<1e-12
        # Four fixed lag knots. Each lag uses all valid origins, no overlap counted as independent.
        values=[]
        for k in (2,3,4,5):
            n=len(v)-500*k
            d=v[500*k:]-v[:n]
            total=np.sum(d*d,axis=2).mean()
            base=sum(np.sum((v[j+500:j+500+n]-v[j:j+n])**2,axis=2).mean() for j in range(0,500*k,500))
            values.append((total,base,total-base))
            assert np.isclose(total,curves[500*k].mean())
        sparse,local,cross=fit(values,np.arange(10,26,5))
        assert abs(sparse-local-cross)<1e-12
        leave=(ion.sum()-ion)/19
        out.append(dict(model=m,seed=s,projection=name,D=D,grid=sparse,local5=local,cross=cross,
                        common=common,internal=internal,max_ion=np.argmax(ion),max_share=ion.max()/ion.sum(),top3_share=np.sort(ion)[-3:].sum()/ion.sum(),
                        min_leave=leave.min(),max_leave=leave.max(),trim_top3=np.sort(ion)[:-3].mean()))
    assert abs(out[0]['D']-sum(i['D'] for i in out[1:]))<1e-12
    return out
if __name__=='__main__':
    if '--preview' in sys.argv:
        sel=[(m,s) for s in seeds for m in ('mix','matter')]
    else: sel=[(m,s) for s in seeds for m in models]
    rows=[]
    for m,s in sel:
        rows.extend(analyze(m,s))
        print(m,s,flush=True)
    save('local/preview_motion' if '--preview' in sys.argv else 'motion',rows)
