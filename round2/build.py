from pathlib import Path
import json,csv
p=Path('../github-latest')
c=json.loads((p/'configs/campaign.json').read_text())
models=['mpa','matter','dp']
seeds=[1729]
c.update(models=models,seeds=seeds,production_continuations={})
c={k:c[k] for k in ("models","seeds","start_step_fs","equilibration_steps","production_steps","production_continuations","production_cohorts")}
Path('campaign.json').write_text(json.dumps(c,indent=2))
with open('matrix.new','w') as f:
 for seed in seeds:
  for key,temps in [('qi_zig2',[700,600,800,500,900]),('prx_li3ps4',[598,548,573,498,648])]:
   for t in temps:
    for model in models:
     src='qi_zig2_relaxed.cif' if key=='qi_zig2' else f'beta_li3ps4_cells/beta_li3ps4_{t}K.extxyz'
     print(f'{key}_{t}K_{model}_{seed}',model,t,seed,p/'data'/src,sep='\t',file=f)
target=Path('matrix.tsv')
tmp=Path('matrix.new')
if target.exists():assert target.read_bytes()==tmp.read_bytes()
tmp.replace(target)
for m in models:
 file=Path(m+'.tsv')
 expected=''.join(s for s in target.read_text().splitlines(True) if s.split()[1]==m)
 if file.exists():assert file.read_text()==expected
 else:file.write_text(expected)
