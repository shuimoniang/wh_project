"""Validate downloaded force data and extract two local extended XYZ files."""
from pathlib import Path
import json,math,collections,hashlib
p=Path(__file__).parent/'local'
for name in ['rows.json','test.extxyz']:
    print(name,hashlib.sha256((p/name).read_bytes()).hexdigest())
symbols={3:'Li',32:'Ge',15:'P',16:'S'}
counts=collections.Counter()
ids=set()
with (p/'lgps.extxyz').open('w') as f:
    for x in json.loads((p/'rows.json').read_text())['rows']:
        r=x['row']
        assert not x.get('truncated_cells') and r['method']=='DFT-PBE'
        assert r['chemical_formula_reduced']=='GeLi10P2S12' and all(r['pbc'])
        ids.add(r['configuration_id'])
        n=r['nsites']
        counts[n]+=1
        lattice=' '.join(str(v) for row in r['cell'] for v in row)
        print(n,file=f)
        print(f'Lattice="{lattice}" Properties=species:S:1:pos:R:3:forces:R:3 energy={r["energy"]} pbc="T T T" source_id={r["property_id"]}',file=f)
        assert len(r['atomic_numbers'])==n
        for z,a,b in zip(r['atomic_numbers'],r['positions'],r['atomic_forces'],strict=True):
            assert len(a)==len(b)==3 and all(map(math.isfinite,a+b))
            print(symbols[z],*a,*b,file=f)
print(counts,len(ids))
total=aimd=li=0
with (p/'test.extxyz').open() as f,(p/'Li48P16S63_aimd.extxyz').open('w') as out:
    for line in f:
        total+=1
        header=next(f)
        assert 'species:S:1:pos:R:3:forces:R:3' in header
        atoms=[next(f) for _ in range(int(line))]
        c=collections.Counter()
        for a in atoms:
            el,*v=a.split()
            assert len(v)==6 and all(math.isfinite(float(i)) for i in v)
            c[el]+=1
        if c=={'Li':3*c['P'],'P':c['P'],'S':4*c['P']}:
            li+=1
        if c==dict(Li=48,P=16,S=63) and 'label=AIMD_li3ps4 ' in header:
            aimd+=1
            out.writelines([line,header,*atoms])
print(total,li,aimd)
