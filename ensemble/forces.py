"""Per-frame sufficient statistics. Final vector is negative DFT force."""
import csv,json,sys,itertools
import numpy as np
from scipy.optimize import minimize
from scipy.stats import spearmanr
models='mace chgnet m3gnet mpa matter dp'.split()
def save(file,head,rows):
    with open(file+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)
def build(n):
    from ase.io import read
    frames=[a for a in read('local/lgps.extxyz',':') if len(a)==n]
    ids=[a.info['source_id'] for a in frames]
    meta={x['row']['property_id']:x['row']['names'][0].split('_set')[0].split('-data')[0] for x in json.load(open('local/rows.json'))['rows']}
    forces=[]
    for m in models:
        p=np.load(f'local/{m}{n}.npz' if n!=50 else f'local/{m}.npz')
        assert list(p['ids'])==ids
        forces.append(p['F'])
    forces.append(-np.array([a.get_forces() for a in frames]))
    grams=[]
    for a,v in zip(frames,np.array(forces).transpose(1,0,2,3)):
        li=a.numbers==3
        assert li.sum()==n*0.4
        grams.append([x@x.T/x.shape[1] for x in (v.reshape(7,-1),v[:,li].reshape(7,-1))])
    np.savez_compressed(f'gram{n}.npz',G=grams,ids=ids,group=[meta[i] for i in ids])
if '--build' in sys.argv: build(int(sys.argv[sys.argv.index('--build')+1]))
p=np.load('gram50.npz')
G,groups=p['G'],p['group']
assert len(set(p['ids']))==46 and np.isfinite(G).all()
I=np.eye(6)
subsets=[('+'.join(models[i] for i in s),I[list(s)].mean(0)) for k in range(1,7) for s in itertools.combinations(range(6),k)]
def mse(g,w):
    v=np.r_[w,1]
    return v@g@v
def choices(g):
    H=g.mean(0)
    b=min(I,key=lambda w:mse(H[0],w))
    scale=-(b@H[0,:6,6])/(b@H[0,:6,:6]@b)
    yield 'single',b
    yield 'scaled',scale*b
    li=min(I,key=lambda w:mse(H[1],w))
    yield 'single_li',li
    yield 'scaled_li',li*(-(li@H[1,:6,6])/(li@H[1,:6,:6]@li))
    yield 'new_equal',I[3:].mean(0)
    yield 'pair',I[[3,5]].mean(0)
    yield 'all_equal',I.mean(0)
    # Best two members selected on training frames with analytic convex weight.
    for j in (0,1):
        def bestpair(ab):
            a,b=ab
            d=a-b
            z=H[j]
            t=np.clip(-d@(z[:6,:6]@b+z[:6,6])/(d@z[:6,:6]@d),0,1)
            return b+d*t
        yield ('two_all','two_li')[j],min(map(bestpair,itertools.combinations(I,2)),key=lambda w:mse(H[j],w))
    for j,name in enumerate(['all','li']):
        yield 'subset_'+name,min(subsets,key=lambda z:mse(H[j],z[1]))[1]
        res=minimize(lambda w:mse(H[j],w),I.mean(0),method='SLSQP',bounds=[(0,1)]*6,
                     constraints=dict(type='eq',fun=lambda w:w.sum()-1),tol=1e-12)
        assert res.success
        yield 'fit_'+name,res.x
def results(g,w):
    return np.sqrt(mse(g,w))*1000
def summarize(g,label):
    rows=[]
    for name,w in subsets:
        rows.append([name,*results(g.mean(0),w)])
    save('subsets'+label,'models all Li',rows)
    print(label,rows[:6])
    print('best descriptive',min(rows,key=lambda x:x[1]),min(rows,key=lambda x:x[2]))
summarize(G,'50')
H=G.mean(0)
save('slopes','model all Li',[[m,*(-H[:,i,6]/H[:,6,6])] for i,m in enumerate(models)])
V=np.c_[I,np.ones(6)]
R=V@H[1]@V.T
save('cosine','model '+' '.join(models),[[m,*row] for m,row in zip(models,R/np.sqrt(np.outer(R.diagonal(),R.diagonal())))])
rows=[];pred={};rank=[]
for group in np.unique(groups):
    test=groups==group
    for name,w in choices(G[~test]):
        e=results(G[test],w)
        pred.setdefault(name,np.zeros((len(G),2)))[test]=e
        rows.append([group,test.sum(),name,*w,*np.sqrt((e**2).mean(0))])
save('force_folds','group n method '+' '.join(models)+' all Li',rows)
def compare(pred,groups,label):
    rng=np.random.default_rng(1729)
    unique,idx=np.unique(groups,return_inverse=True)
    counts=np.array([np.bincount(v,minlength=len(unique)) for v in rng.integers(len(unique),size=(3000,len(unique)))])[:,idx]
    def score(e):
        return np.sqrt(counts@(e**2)/counts.sum(1))
    base=score(pred['single_li'][:,1])
    out=[]
    for name,e in pred.items():
        dif=100*(1-score(e[:,1])/base)
        out.append([name,100*(1-np.linalg.norm(e[:,1])/np.linalg.norm(pred['single_li'][:,1])),*np.quantile(dif,[.025,.975])])
    save('gains'+label,'method Li_gain_pct p025 p975',out)
def report(pred,label):
    out=[]
    for name,e in pred.items():
        out.append([name,*np.sqrt((e**2).mean(0)),(e[:,0]<pred['single'][:,0]-1e-8).sum(),(e[:,1]<pred['single_li'][:,1]-1e-8).sum()])
    print(label,np.round(np.array([x[1:] for x in out]),3))
    save('force_scores'+label,'method all Li wins_all wins_Li',out)
report(pred,'50')
compare(pred,groups,'50')
save('frame_scores','id group '+' '.join(pred),[[i,g,*[e[k,1] for e in pred.values()]] for k,(i,g) in enumerate(zip(p['ids'],groups))])
def selection(g,err,label):
    for idx in [list(range(6)),[3,4,5]]:
        h=g[:,1][:,idx][:,:,idx]
        u=np.sqrt(h.trace(axis1=1,axis2=2)/len(idx)-h.mean((1,2)))
        k=int(np.ceil(len(g)/5))
        hits=len(set(u.argsort()[-k:])&set(err.argsort()[-k:]))
        rank.append([label,len(idx),spearmanr(u,err).statistic,k,hits])
selection(G,pred['single_li'][:,1],50)
if '--external' in sys.argv:
    q=np.load('gram400.npz')
    assert not set(p['ids'])&set(q['ids'])
    g=q['G']
    summarize(g,'400')
    test={name:results(g,w) for name,w in choices(G)}
    report(test,'400')
    compare(test,q['group'],'400')
    selection(g,test['single_li'][:,1],400)
    save('frozen','method '+' '.join(models),[[name,*w] for name,w in choices(G)])
print(rank)
save('selection','size members spearman top_n hits',rank)
