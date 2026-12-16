"""Report block and seed diagnostics without releasing candidate D."""
import csv
import json
import statistics
import sys
from pathlib import Path

def audit(root):
    records = {}
    for path in sorted(root.glob('*/production_qc.json')):
        q = json.loads(path.read_text())
        s = q['structure_diagnostic']
        with path.with_name('msd.csv').open() as stream:
            point = next(r for r in csv.DictReader(stream) if abs(float(r['lag_ps'])-20)<1e-6)
        values = [b['D_candidate_cm2_s'] for b in q['blocks']]
        median = statistics.median(values) if all(values) else None
        flags = []
        for i,b in enumerate(q['blocks'],1):
            slope = b['log_slope']
            if slope is None or not .8 <= slope <= 1.2:
                flags.append(f'B{i}_slope={slope}')
            if median and abs(values[i-1]/median-1) > .30:
                flags.append(f'B{i}_relative={values[i-1]/median-1:+.5f}')
        name = path.parent.name
        records[name] = dict(run=name, numerical=q['status'], block_issues='|'.join(flags),
            order=s['median_framework_coherent_ratio'], shell_ps=s['max_persistent_shell_change_ps'],
            risk=s['structural_risk_flag'],framework_msd20_A2=point['framework_msd_A2'],
            Li_msd20_A2=point['li_msd_A2'],candidate_only_cm2_s=q['candidate_D_cm2_s'])
    for name,row in records.items():
        group = [r['candidate_only_cm2_s'] for k,r in records.items()
                 if k.rsplit('_',1)[0]==name.rsplit('_',1)[0]]
        row['seed_count']=len(group)
        row['seed_ratio']=max(group)/min(group) if len(group)>1 and all(x and x>0 for x in group) else None
        yield row

if __name__ == '__main__':
    rows = list(audit(Path(sys.argv[1])))
    writer = csv.DictWriter(sys.stdout,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
