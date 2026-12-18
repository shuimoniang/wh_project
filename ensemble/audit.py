"""Run from project root. Rebuild snapshot with --refresh when both run trees exist."""
import csv, json, sys
from pathlib import Path
from math import log10
from statistics import mean
from collections import defaultdict

out = Path(__file__).parent
old = Path('github-latest')
post = old/'results/post_physics'
def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def save(name, rows):
    with (out/name).open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerows(rows)

if '--refresh' in sys.argv:
    refs = {r['K']: r['aimd'] for r in read(post/'accuracy.csv') if r['reference']=='qi_zig2'}
    rows = [['batch','K','seed','model','D','ref']]
    for r in read(post/'index.csv'):
        if r['reference']=='qi_zig2' and r['status']=='released_per_seed' and r['risk']=='False':
            d = json.loads((old/r['qc']).read_text())['candidate_D_cm2_s']
            rows.append(['old',r['K'],r['seed'],r['model'],d,refs[r['K']]])
    for r in read(Path('round2/results/post_physics/accuracy.csv')):
        if r['reference']=='qi_zig2':
            rows.append(['new',r['K'],r['seed'],r['model'],r['D_cm2_s'],r['ref_cm2_s']])
    save('snapshot.csv',rows)

groups = defaultdict(dict)
refs = {}
for r in read(out/'snapshot.csv'):
    key = r['batch'], int(r['K']), r['seed']
    assert r['model'] not in groups[key]
    assert refs.setdefault(key,r['ref']) == r['ref']
    groups[key][r['model']] = log10(float(r['D'])/float(r['ref']))

for batch, models in [('old',['mace','chgnet']),('new',['matter','dp','mpa'])]:
    points = defaultdict(list)
    for (b,t,s),g in sorted(groups.items()):
        if b==batch and set(models)<=g.keys():
            points[t].append([g[m] for m in models])
    avg = {t:list(map(mean,zip(*v))) for t,v in points.items()}
    print(batch, 'paired seeds', {t:len(v) for t,v in points.items()})
    for name,i in list(zip(models,range(len(models))))+[('equal',None)]:
        e = {t:mean(v) if i is None else v[i] for t,v in avg.items()}
        print(name, e, 'MAE',mean(map(abs,e.values())))
        if len(e)>1:
            print('leave-temperature-out offset MAE',mean(abs(x-mean(y for k,y in e.items() if k!=t)) for t,x in e.items()))
    print('all paired cases positive in listed model order:',all(min(v)>0 and v==sorted(v) for vs in points.values() for v in vs))
