"""Locked 900 K comparison; retain diagnostic estimates even if excluded."""
import csv,json,math,sys
from pathlib import Path
snap=[r for r in csv.DictReader(open('snapshot.csv')) if r['batch']=='new' and r['K']=='900']
ref=float(snap[0]['ref'])
assert len(snap)==3 and all(float(r['ref'])==ref for r in snap)
rows=[]
for name in ['matter','dp','mpa']+(['mix'] if '--baseline' not in sys.argv else []):
    folder=Path('local/qi_qc') if name=='mix' else Path(f'../round2/qc/qi_zig2_900K_{name}_1729')
    q=json.loads((folder/'production_qc.json').read_text())
    assert q['total_steps']==110000 and q['equilibration_steps']==10000 and q['temperature_K']==900
    D=q['candidate_D_cm2_s']
    if name!='mix': assert math.isclose(D,float(next(r for r in snap if r['model']==name)['D']))
    blocks=[s['D_candidate_cm2_s'] for s in q['blocks']]
    risk=q['structure_diagnostic']['structural_risk_flag']
    ok=q['status']=='numeric_checks_pass' and not risk
    rows.append([name,ok,q['status'],risk,D,ref,100*(D/ref-1),abs(math.log10(D/ref)) if D>0 else '',*blocks])
with open('qi_baseline.csv' if '--baseline' in sys.argv else 'qi_compare.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('model eligible status structural_risk candidate_D ref pct abs_dex block1 block2 block3'.split())
    w.writerows(rows)
