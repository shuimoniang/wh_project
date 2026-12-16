"""Independent arithmetic audit of released Zig_2 comparisons and same-core timings."""
from pathlib import Path
import csv
import json
import math
import statistics
import sys
from collections import defaultdict

def records(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def check(name,actual,stored):
    if not math.isclose(actual,float(stored),rel_tol=1e-10,abs_tol=1e-15):
        raise ValueError((name,actual,stored))
    writer.writerow([name,actual,stored,abs(actual-float(stored))])

def slope(path):
    rows=[r for r in records(path) if 10<=float(r['lag_ps'])<=25]
    if len(rows)!=1501:
        raise ValueError(path)
    x=[float(r['lag_ps'])-17.5 for r in rows]
    y=[float(r['li_msd_A2']) for r in rows]
    return math.fsum(a*b for a,b in zip(x,y))/math.fsum(a*a for a in x)*1e-4/6

def transport():
    table=Path('results/production_tables')
    pixels={r['temperature_K']:float(r['marker_y_px']) for r in records(Path('data/qi_zig2_digitization.csv'))}
    samples=defaultdict(dict)
    for r in records(table/'diffusion_results.csv'):
        if r['reference_id']!='qi_zig2' or r['status']!='released_per_seed':
            continue
        d=slope(Path(r['qc']).with_name('msd.csv'))
        check(r['run_id'],d,r['D_cm2_s'])
        samples[r['model'],r['temperature_K']][r['seed']]=d
    expected={k for k,v in samples.items() if len(v)>=2 and max(v.values())<=1.5*min(v.values())}
    for r in records(table/'benchmark_errors.csv'):
        if r['reference_id']!='qi_zig2':
            continue
        temp=r['temperature_K']
        key=(r['model'],temp)
        expected.remove(key)
        if set(r['seeds'].split('/'))!=set(samples[key]):
            raise ValueError(key)
        ds=list(samples[key].values())
        mean=math.prod(ds)**(1/len(ds))
        ref=1e-6*100**((968-pixels[temp])/183)
        for col,val in [('reference_D_cm2_s',ref),('D_geomean_cm2_s',mean),('absolute_error_cm2_s',abs(mean-ref)),
                        ('relative_error',mean/ref-1),('log10_error',abs(math.log10(mean)-math.log10(ref)))]:
            check('_'.join((*key,col)),val,r[col])
    if expected:
        raise ValueError(expected)

def timing():
    rows={r['id']:r for r in records(Path('results/runtime.csv'))}
    folder=Path('results/smoke/vasp_onecore')
    raw=[float(s.split()[-1]) for s in (folder/'ionic_timing.log').read_text().splitlines() if 'LOOP+' in s]
    if len(raw)!=30 or (folder/'electronic_convergence.log').read_text().count('EDIFF is reached')!=30:
        raise ValueError('Incomplete BO steps')
    base=statistics.median(statistics.mean(raw[i:i+5]) for i in range(10,30,5))
    for model in ('vasp','mace','chgnet','m3gnet'):
        row=rows['zig2_700K_matched_'+model]
        value=base
        if model!='vasp':
            times=[]
            for replica in range(1,4):
                root=Path('results/performance/matched_700K')/f'{model}_rep{replica}'
                for step in (15,20,25,30):
                    info=json.loads((root/f'chunk-{step:09d}'/'chunk.json').read_text())
                    times.append(info['elapsed_seconds_with_sampling']/5)
            value=statistics.median(times)
            for suffix in ('step','ps'):
                check(model+'_speed_'+suffix,base/value,row['BO_AIMD_speed_ratio_per_'+suffix])
        check(model+'_seconds_per_ps',500*value,row['seconds_per_ps'])

if __name__=='__main__':
    writer=csv.writer(sys.stdout)
    writer.writerow(['metric','recomputed','reported','absolute_difference'])
    transport()
    timing()
