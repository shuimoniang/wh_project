"""Compare installed model assets with the archive before any simulation."""
import argparse
import hashlib
import importlib.util
from pathlib import Path

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model',choices=['mace','chgnet','m3gnet'])
    args=parser.parse_args()
    root=Path(importlib.util.find_spec(args.model).origin).parent
    for line in Path('migration/weights.sha256').read_text().splitlines():
        expected,name=line.split('  ',1)
        source=Path(name)
        if args.model=='mace' and name.endswith('.model'):
            actual=source
        elif args.model=='chgnet' and name.endswith('.pth.tar'):
            actual=root/'pretrained'/'0.3.0'/source.name
        elif args.model=='m3gnet' and source.parent.name=='MP-2021.2.8-EFS':
            actual=root/'models'/source.parent.name/source.name
        else:
            continue
        if hashlib.sha256(actual.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Weight mismatch: {actual}')
        print('OK',actual)
if __name__=='__main__':
    main()
