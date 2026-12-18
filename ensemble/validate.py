from hybrid import Hybrid
from ase.io import read
import time,csv,numpy as np
frames=[a for a in read('local/lgps.extxyz',':') if len(a)==50][:3]
ref=[np.load('local/'+n+'.npz')['F'] for n in ('mpa','dp')]
calc=Hybrid()
def evaluate(a):
    a.calc=calc
    f=a.get_forces()
    return np.array([v[0] for v in calc.parts]+[a.get_potential_energy()]),np.array([v[1] for v in calc.parts]+[f])
try:
    saved=[]
    for i,a in enumerate(frames):
        e,f=evaluate(a)
        saved.append((e,f))
        err=[abs(f[j]-ref[j][i]).max() for j in range(2)]
        print('cache',i,err,flush=True)
        assert max(err)<.001
    np.savez('local/checks.npz',E=[x[0] for x in saved],F=[x[1] for x in saved])
    a=frames[0]
    e,f=saved[0]
    for name,j in [('dp',1),('mpa',0),('mix',2)]:
        calc.select(name)
        ee,ff=evaluate(a)
        print(name,abs(ee[-1]-e[j]),abs(ff[-1]-f[j]).max())
        assert abs(ee[-1]-e[j])<.001 and abs(ff[-1]-f[j]).max()<.001
    perm=abs(evaluate(a[::-1])[1][:,::-1]-f).max()
    print('perm',perm)
    assert perm<.001
    with open('calculator_checks.csv','w') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow('model atom element axis h force fd abs_err'.split())
        for i in [0,20]:
            for k in range(3):
                for h in [.001,.003,.01]:
                    b=a.copy()
                    b.positions[i,k]+=h
                    plus=evaluate(b)[0]
                    b.positions[i,k]-=2*h
                    fd=(evaluate(b)[0]-plus)/(2*h)
                    for name,v,u in zip(['mpa','dp','mix'],f[:,i,k],fd):
                        w.writerow([name,i,a[i].symbol,k,h,v,u,abs(u-v)])
    times=[]
    for j in range(100):
        a.positions[0,0]+=.0001
        start=time.monotonic()
        evaluate(a)
        times.append(time.monotonic()-start)
    print('median',np.median(times),'peak',[x[2] for x in calc.parts])
finally:
    calc.close()
