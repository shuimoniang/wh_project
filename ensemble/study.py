"""CPU only. All errors are signed log10 ratios before aggregation."""
import csv, math, random, statistics as st
from collections import defaultdict
from pathlib import Path
root = Path(__file__).parent
def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))
def write(name, header, rows):
    with (root/name).open('w') as f:
        w=csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

data=defaultdict(dict)
ref={}
for r in read(root/'snapshot.csv'):
    t=int(r['K'])
    ref[t]=float(r['ref'])
    data[t,r['seed']][r['model']]=float(r['D'])
models=['mace','chgnet','m3gnet','mpa','matter','dp']
if __name__=='__main__' and not (root/'excluded.csv').exists():
    excluded=[]
    for batch in ['github-latest','round2']:
        for r in read(root.parent/batch/'results/post_physics/excluded.csv'):
            if r['id'].startswith('qi_zig2_') and r['diagnostic_D']:
                excluded.append([r['id'],r['diagnostic_D'],r['status']])
    write('excluded.csv','id D status',excluded)
bad=defaultdict(list)
for r in read(root/'excluded.csv'):
    _,_,k,m,s=r['id'].split('_')
    bad[m].append(float(r['D'])/ref[int(k[:-1])])
def fit(x,y):
    b=st.linear_regression(x,y)
    return b.intercept,b.slope
def ea(t,y):
    return -fit([1000/k for k in t],y)[1]*1000*8.617333262e-5*math.log(10)
summary=[]
for m in models:
    z=defaultdict(list)
    for (t,s),g in data.items():
        if m in g:
            z[t].append(math.log10(g[m]/ref[t]))
    ts=sorted(z)
    y=[st.mean(z[t]) for t in ts]
    baseline=[math.log10(ref[t]) for t in ts]
    extra=['']*3
    if len(ts)>=3:
        extra=[st.correlation(ts,y),ea(ts,baseline),ea(ts,[a+b for a,b in zip(y,baseline)])]
    summary.append([m,sum(map(len,z.values())),sum(e<0 for v in z.values() for e in v),len(bad[m]),sum(e<1 for e in bad[m]),len(ts),*extra])
print(summary)
write('bias.csv','model accepted negative excluded excluded_negative temperatures r_T_logbias Ea_ref_eV Ea_model_eV',summary)

pairs=defaultdict(list)
for (t,s),g in data.items():
    if {'mace','chgnet'}<=g.keys():
        pairs[t].append([math.log10(g[m]/ref[t]) for m in models[:2]])
def evaluate(p):
    vals={t:[sum(col)/len(v) for col in zip(*v)] for t,v in p.items()}
    rows=[]
    for test in sorted(vals):
        train=[t for t in vals if t!=test]
        x=[1000/t for t in train]
        for mode in ('raw','offset','arrhenius'):
            residual=[]
            for i in range(2):
                y=[vals[t][i] for t in train]
                a,b={'raw':(0,0),'offset':(st.mean(y),0),'arrhenius':fit(x,y)}[mode]
                residual.append([vals[t][i]-a-b*1000/t for t in train+[test]])
            u,v=residual
            d=[a-b for a,b in zip(u[:-1],v[:-1])]
            den=sum(a*a for a in d)
            w=max(0,min(1,-sum(a*b for a,b in zip(d,v))/den)) if den else .5
            for name,q in [('mace',1),('chgnet',0),('equal',.5),('optimal',w)]:
                rows.append([test,len(p[test]),mode,name,q,q*u[-1]+(1-q)*v[-1]])
        a,b=fit(x,[math.log10(ref[t]) for t in train])
        rows.append([test,len(p[test]),'reference','only','',a+b*1000/test-math.log10(ref[test])])
    return rows
def scores(rows):
    e=defaultdict(list)
    for t,n,mode,name,w,y in rows:
        e[mode,name].append(abs(y))
    return {k:st.mean(v) for k,v in e.items()}
rows=evaluate(pairs)
write('folds.csv','K n mode method mace_weight signed_log10_error',rows)
base=scores(rows)
rng=random.Random(1729)
samples=defaultdict(list)
for _ in range(2000):
    z=scores(evaluate({t:rng.choices(v,k=len(v)) for t,v in pairs.items()}))
    for key,val in z.items():
        samples[key].append(val)
def interval(x):
    y=sorted(x)
    return y[49],y[1949]
out=[]
for k,v in base.items():
    other=(k[0],'mace') if k[0]!='reference' else k
    delta=[a-b for a,b in zip(samples[k],samples[other])]
    out.append([*k,v,*interval(samples[k]),*interval(delta)])
    print(*k,*(round(a,5) for a in out[-1][2:]))
write('scores.csv','mode method MAE_dex p025 p975 delta_vs_same_mode_mace_p025 delta_p975',out)
