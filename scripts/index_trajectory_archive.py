"""Create a SHA-256 index of committed simulation inputs and ASE restart files."""
import csv
import hashlib
import json
import sys
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):
            h.update(block)
    return h.hexdigest()

def files(inventory):
    limits={}
    with inventory.open() as f:
        for row in csv.DictReader(f):
            if row['run_manifest'] and int(row['checkpoint_steps']):
                run=Path(row['run_manifest']).parent
                limits[run]=max(limits.get(run,0),int(row['checkpoint_steps']))
    for run,end in sorted(limits.items()):
        yield run/'run.json'
        cursor=0
        for chunk in sorted(run.glob('chunk-*')):
            if cursor==end:
                break
            info=json.loads((chunk/'chunk.json').read_text())
            if info['start_step']!=cursor or not cursor<info['end_step']<=end:
                raise ValueError(chunk)
            cursor=info['end_step']
            for name in ('chunk.json','trajectory.traj','thermostat.npz'):
                yield chunk/name
        if cursor!=end:
            raise ValueError(run)

if __name__=='__main__':
    inventory=Path(sys.argv[1])
    output=Path(sys.argv[2])
    total=count=runs=0
    with output.with_suffix('.tmp').open('w') as out:
        for path in [inventory,*files(inventory)]:
            if not path.stat().st_size:
                raise ValueError(path)
            out.write(f'{digest(path)}  {path}\n')
            total+=path.stat().st_size
            count+=1
            runs+=path.name=='run.json'
    output.with_suffix('.tmp').replace(output)
    print(f'{runs} unique runs, {count} files, {total} bytes')
