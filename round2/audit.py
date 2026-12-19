from pathlib import Path
import csv,json,hashlib
import numpy as np
from ase.io.trajectory import Trajectory
from xml.etree import ElementTree
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def table(name):return list(csv.DictReader((out/(name+'.csv')).open()))
out=Path('results/post_physics')
a=table('index')
assert len(a)==len({r['id'] for r in a})==30
expected={(ref,str(t),m,'1729') for ref,T in [('qi_zig2',[500,600,700,800,900]),('prx_li3ps4',[498,548,573,598,648])] for t in T for m in ['mpa','matter','dp']}
assert {(r['reference'],r['K'],r['model'],r['seed']) for r in a}==expected
weights={m:sha('../planA/'+w) for m,w in [('mpa','mpa.model'),('dp','compatible.pt'),('matter','matter.pth')]}
with open('integrity.csv','w') as f:
 w=csv.writer(f);w.writerow(['id','chunks','frames','atoms','steps','sha256_trajectory_digest_chain'])
 for r in a:
  d=Path(r['run']);meta=load(d/'run.json')
  assert meta['structure_sha256']==sha(meta['structure']) and meta['checkpoint_sha256']==weights[r['model']]
  assert meta['seed']==1729 and meta['temperature_K']==int(r['K']) and meta['model']==r['model'] and meta['device']=='cuda'
  n=50 if r['reference']=='qi_zig2' else 128
  chunks=sorted(d.glob('chunk-*'));assert len(chunks)==220
  frames=0;h=hashlib.sha256()
  for i,c in enumerate(chunks):
   j=load(c/'chunk.json')
   assert j['start_step']==i*500 and j['end_step']==(i+1)*500 and len(j['temperature_K'])==50
   assert np.isfinite(j['temperature_K']).all() and j['elapsed_seconds_with_sampling']>0
   tr=c/'trajectory.traj';h.update(bytes.fromhex(sha(tr)))
   with Trajectory(tr) as t:
    assert len(t)==50+(i==0)
    frames+=len(t);last=t[-1]
    assert len(last)==n and np.isfinite(last.positions).all() and last.pbc.all()
   with np.load(c/'thermostat.npz') as state:assert all(np.isfinite(state[k]).all() for k in ['p_eta','eta'])
  assert frames==11001
  q=load(Path(r['qc']));assert q['equilibration_steps']==10000 and q['total_steps']==110000
  assert load(Path(r['qc']).with_name('transport.json'))['frames']==10001
  w.writerow([r['id'],len(chunks),frames,n,110000,h.hexdigest()])
assert len(table('six_models'))==60 and len(table('directions'))==len(table('paired'))==len(table('speed'))==30
assert sorted(i['id'] for i in table('accuracy')+table('excluded'))==sorted(i['id'] for i in a)
for i in range(1,10):assert ElementTree.parse(out/f'fig{i}.svg').getroot().tag.endswith('svg')
print('30 trajectories, 6600 chunks, 330030 frames, 3300000 steps, QC and 9 SVGs verified')
