"""Read-only checkpoint audit. Use a frozen inventory to avoid racing writers."""
import csv
import json
import statistics
import sys
from pathlib import Path
import numpy as np
from ase.io.trajectory import Trajectory
from .run_pilot import sha256

def audit(row):
    path=Path(row['run_manifest'])
    meta=json.loads(path.read_text())
    run=path.parent
    end=int(row['checkpoint_steps'])
    target=int(row['target_total_steps'])
    for key in ['model','temperature_K','seed','structure']:
        if meta[key] != (float(row[key]) if key in ('temperature_K','seed') else row[key]):
            raise ValueError((path,key))
    if sha256(Path(meta['structure']))!=meta['structure_sha256']:
        raise ValueError(path)
    weights=Path('migration/weights/2023-12-03-mace-128-L1_epoch-199.model')
    if not weights.exists():
        weights=Path('/tmp/umlip-ref')/weights.name
    if meta['model']=='mace' and sha256(weights)!=meta['checkpoint_sha256']:
        raise ValueError('MACE weights changed')
    chunks=sorted(p for p in run.glob('chunk-*') if int(p.name.split('-')[1])<=end)
    last=chunks[-1]
    rates=[]
    boundary = meta.get("lineage", {}).get("cpu_end_step", 0)
    for folder in chunks[-20:]:
        q=json.loads((folder/'chunk.json').read_text())
        if q["start_step"] >= boundary:
            rates.append(q['elapsed_seconds_with_sampling']/(q['end_step']-q['start_step']))
    if q['end_step']!=end:
        raise ValueError(last)
    with Trajectory(last/'trajectory.traj') as traj:
        frame=traj[-1]
        expected_frames = (q["end_step"] - q["start_step"]) // meta["stride"] + int(q["start_step"] == 0)
        if len(traj) != expected_frames or not frame.has('momenta'):
            raise ValueError(last)
        np.testing.assert_allclose(frame.get_temperature(),q['temperature_K'][-1],rtol=1e-9)
        if not np.isfinite(frame.positions).all():
            raise ValueError(last)
    with np.load(last/'thermostat.npz') as state:
        for key in ['eta','p_eta']:
            if state[key].shape!=(3,) or not np.isfinite(state[key]).all():
                raise ValueError((last,key))
    return [row['run_id'],str(last),end,target-end,meta['cpu_ids'][0],
            round(statistics.median(rates)*(target-end)/60,2) if rates else None,
            sha256(path),sha256(last/'trajectory.traj'),sha256(last/'thermostat.npz')]

if __name__=='__main__':
    with open(sys.argv[1]) as f:
        records=[audit(r) for r in csv.DictReader(f) if r['stage']=='production_candidate' and int(r['checkpoint_steps'])]
    w=csv.writer(sys.stdout)
    w.writerow('run chunk step remaining cpu estimated_minutes manifest_sha256 trajectory_sha256 thermostat_sha256'.split())
    w.writerows(records)
