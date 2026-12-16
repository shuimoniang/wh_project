"""Print bounded CPU commands only. No job submission or execution."""
import csv
import json
import shlex
import sys
from pathlib import Path

def plan():
    with open('results/remaining_cost.csv') as f:
        rates={(r['reference'],r['model']):float(r['median_s_step']) for r in csv.DictReader(f)}
    with open('results/experiment_manifest.csv') as f:
        rows=[r for r in csv.DictReader(f) if r['stage']=='production_candidate' and int(r['checkpoint_steps'])<int(r['target_total_steps'])]
    def cost(r):
        return rates[r['reference_id'],r['model']]*(int(r['target_total_steps'])-int(r['checkpoint_steps']))/3600
    def priority(r):
        core=r['reference_id']=='qi_zig2' and int(r['temperature_K']) in (600,700,800)
        return (0 if r['run_manifest'] else 1 if core and r['model']!='m3gnet' else 2,-cost(r))
    load=[0.]*8
    jobs=[]
    for r in sorted(rows,key=priority):
        if r['run_manifest']:
            run=Path(r['run_manifest']).parent
            cpu,=json.loads(Path(r['run_manifest']).read_text())['cpu_ids']
        else:
            run=Path('results/production')/r['run_id']
            cpu=load.index(min(load))
        model=r['model']
        python='python3'
        packages='/tmp/umlip-torch-stack'
        opts=[]
        if model=='mace':
            packages='/tmp/umlip-fastatomstruct:'+packages
            opts=['--backend','fastatomstruct','--checkpoint','/tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model']
        if model=='m3gnet':
            packages='/tmp/umlip-tf-legacy'
            python='/home/ubuntu/miniforge3/envs/ai4m/bin/python'
        args=['env','PYTHONPATH='+packages,'CUDA_VISIBLE_DEVICES=-1','OMP_NUM_THREADS=1','MKL_NUM_THREADS=1',
              'OPENBLAS_NUM_THREADS=1','RAYON_NUM_THREADS=1','FASTATOMSTRUCT_NO_TELEMETRY=1',
              'TF_USE_LEGACY_KERAS=1','TF_NUM_INTEROP_THREADS=1','TF_NUM_INTRAOP_THREADS=1',
              'taskset','-c',str(cpu),python,'-m','scripts.run_pilot',model,r['structure'],str(run),
              '--steps',r['target_total_steps'],'--seed',r['seed'],'--temperature',r['temperature_K'],*opts]
        guard=('test -f '+shlex.quote(str(run/'run.json'))+'; ') if r['run_manifest'] else ''
        cmd=('( set -eu; exec 9>results/production/.cpu-%d.lock; flock -n 9; '%cpu+guard+
             'left=$(( ${APPROVED_DEADLINE_EPOCH:?} - $(date +%s) )); test "$left" -gt 0; '+
             'timeout --kill-after=15s "$left" '+shlex.join(args)+' >> '+shlex.quote(str(run)+'.log')+' 2>&1 )')
        jobs.append((cpu,r['run_id'],round(cost(r),3),cmd))
        load[cpu]+=cost(r)
    return sorted(jobs,key=lambda j:j[0])

if __name__=='__main__':
    writer=csv.writer(sys.stdout)
    writer.writerow(['cpu','run','estimated_core_hours','bash_command'])
    writer.writerows(plan())
