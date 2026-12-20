"""Recompute the three diffusion fits from archived MSD curves using NumPy."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / 'evidence' / 'msd.npz'


def build():
    from replication import seeds, models, source
    arrays = {}
    for seed in seeds:
        for model in models:
            _, qc = source(model, seed)
            with (qc / 'msd.csv').open() as stream:
                columns = stream.readline().strip().split(',')
                if arrays:
                    assert columns == arrays['columns'].tolist()
                arrays['columns'] = np.array(columns)
                arrays[f'{model}_{seed}'] = np.loadtxt(stream, delimiter=',')
    np.savez_compressed(ARCHIVE, **arrays)


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=1e-8, atol=1e-12)


def slope(x, y):
    dx = x - np.mean(x)
    return (dx @ y) / (dx @ dx)


def verify():
    with (ROOT / 'replication.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    expected = {f'{m}_{s}' for m in ('mix','matter','mpa','dp') for s in (1729,2718,3141,1618)}
    assert len(rows) == len(expected) == 16
    passed = 0
    with np.load(ARCHIVE, allow_pickle=False) as z:
        assert set(z.files) == expected | {'columns'}
        assert list(z['columns'][:5]) == ['lag_ps','time_origins','li_msd_A2',
                                         'li_parallel_c_msd_A2','li_perpendicular_c_msd_A2']
        for r in rows:
            model, seed = r['model'], r['seed']
            key = f'{model}_{seed}'
            expected.remove(key)
            data = z[key]
            assert data.shape == (10001, 8) and np.isfinite(data).all()
            t, n, total, c, ab = data.T[:5]
            close(t, np.arange(10001) * .01)
            close(n, np.arange(10001, 0, -1))
            close(total, c + ab)
            for lo, hi, label in [(5,20,'D5_20'), (10,25,'D'), (15,30,'D15_30')]:
                mask = (t >= lo) & (t <= hi)
                close(slope(t[mask], total[mask]) * 1e-4 / 6, float(r[label]))
                if label == 'D':
                    close(slope(np.log(t[mask]), np.log(total[mask])), float(r['alpha']))
                    close(slope(t[mask], c[mask]) * 1e-4 / 2, float(r['Dc']))
                    close(slope(t[mask], ab[mask]) * 1e-4 / 4, float(r['Dab']))
            folder = ROOT / 'evidence' / seed
            if key != 'mix_1729':
                folder /= model
            q = json.loads((folder / 'production_qc.json').read_text())
            close(q['candidate_D_cm2_s'], float(r['D']))
            close(float(r['ref']), 2.7020537823107873e-5)
            ratio = float(r['D']) / float(r['ref'])
            close(100*(ratio-1), float(r['bias_pct']))
            close(abs(np.log10(ratio)), float(r['abs_dex']))
            blocks = q['blocks']
            d = np.array([b['D_candidate_cm2_s'] for b in blocks])
            ok = len(blocks)==3 and all(.8 <= b['log_slope'] <= 1.2 for b in blocks)
            ok = ok and np.max(abs(d/np.median(d)-1)) <= .30
            assert ok == (q['block_status'] == 'passes_within_trajectory_diagnostic')
            eligible = q['status']=='numeric_checks_pass' and not q['structure_diagnostic']['structural_risk_flag']
            assert eligible == (r['eligible']=='True')
            passed += int(eligible)
    assert not expected and passed == 11
    print('Verified 16 MSD curves, 48 total fits, 32 directional fits and 11/16 eligible runs.')


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    verify()
