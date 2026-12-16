"""Capture installed versions without recording environment variables or package URLs."""
import sys
import importlib.metadata as md
print('#',sys.version.split()[0], sys.platform)
for name in ('numpy scipy ase tidynamics matplotlib pandas pymatgen spglib torch torch-geometric mace-torch e3nn opt-einsum-fx matscipy chgnet fastatomstruct fastatomstruct-xla-cpu tensorflow tf-keras keras m3gnet protobuf h5py lmdb torch-dftd').split():
    try:
        print(name+'=='+md.version(name))
    except md.PackageNotFoundError:
        pass
