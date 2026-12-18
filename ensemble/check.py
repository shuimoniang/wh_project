"""Check frame alignment and reproduce RMSE from raw forces without Gram matrices."""
import numpy as np
import csv,json
from ase.io import read
from pathlib import Path
def rows(name):
    with open(name+'.csv') as f: return list(csv.DictReader(f))
models='mace chgnet m3gnet mpa matter dp'.split()
def weights(row): return np.array([float(row[m]) for m in models])
seen=set()
for n in [50,400]:
    if not Path(f'gram{n}.npz').exists(): continue
    data=np.load(f'gram{n}.npz')
    group=data['group']
    frames=[a for a in read('local/lgps.extxyz',':') if len(a)==n]
    raw={x['row']['property_id']:x['row'] for x in json.load(open('local/rows.json'))['rows']}
    ids=[a.info['source_id'] for a in frames]
    assert list(data['ids'])==ids
    for a,i in zip(frames,ids):
        r=raw[i]
        assert r['structure_hash'] not in seen
        seen.add(r['structure_hash'])
        assert list(a.numbers)==r['atomic_numbers']
        np.testing.assert_allclose(a.get_forces(),r['atomic_forces'])
        np.testing.assert_allclose(a.positions,r['positions'])
    pred=[]
    for m in models:
        arr=np.load(f'local/{m}'+('400' if n==400 else '')+'.npz')
        assert list(arr['ids'])==ids
        pred.append(arr['F'])
    pred=np.array(pred,dtype=float)
    ref=np.array([a.get_forces() for a in frames])
    mask=np.array([a.numbers==3 for a in frames])
    def check(w,row):
        error=np.einsum('fm,mfij->fij',w,pred)-ref
        for key,e in [('Li',error[mask]),('all',error)]:
            np.testing.assert_allclose(1000*np.sqrt(np.mean(e**2)),float(row[key]),rtol=1e-7)
    for row in rows(f'force_scores{n}'):
        key=row['method']
        if n==50:
            ws={r['group']:weights(r) for r in rows('force_folds') if r['method']==key}
            w=np.array([ws[g] for g in group])
        else:
            w=np.tile(next(weights(r) for r in rows('frozen') if r['method']==key),(len(group),1))
        if not key.startswith('scaled'):
            assert w.min()>-1e-8 and np.allclose(w.sum(1),1)
        check(w,row)
    subsets=rows(f'subsets{n}')
    assert len(subsets)==63
    for row in subsets:
        w=np.array([m in row['models'].split('+') for m in models],float)
        check(np.tile(w/w.sum(),(len(group),1)),row)
    print(n,len(frames),'frames verified')
