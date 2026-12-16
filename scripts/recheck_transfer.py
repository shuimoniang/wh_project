"""Rebuild diagnostics in a separate directory from the transferred evidence."""
import csv
from pathlib import Path
from . import production_local, production_channels, beta_sublattice

out = Path('results/recheck')
rows = []
for line in (out/'supp.txt').read_text().splitlines():
    fields = line.split()
    if len(fields) == 13 and fields[0] in {'498','523','548','573','598','648'} and fields[1] == '0':
        rows.append(tuple(float(fields[i]) for i in (0,2,6,7,8,9,10)))
with open('data/zguns_beta_li3ps4_unstrained.csv') as source:
    reader = csv.reader(source)
    next(reader)
    assert len(rows) == 15 and sorted(rows) == sorted(tuple(map(float,r)) for r in reader), rows
print("Table S3 matched",len(rows))
for name, func, pattern in [('channel_diagnostics',production_channels.analyze,'qi*'),('beta_sublattice',beta_sublattice.analyze,'beta*')]:
    with open('results/'+name+'.csv') as source, (out/(name+'.csv')).open('w') as target:
        target.write(source.readline())
        writer = csv.writer(target)
        for path in sorted((out/'qc').glob(pattern+'/production_qc.json')):
            writer.writerow(func(path))
with (out/'local.csv').open('w') as target:
    writer = csv.writer(target)
    writer.writerow(['run','center','shell_retained_fraction','median_rotation_retained_deg','peak_A','peak_g'])
    for path in sorted((out/'qc').glob('*/production_qc.json')):
        if '900K' in str(path) or '548K' in str(path):
            writer.writerows(production_local.review(path,out))
