import argparse
from pathlib import Path

import numpy as np
from ase import units
from ase.io import read
from ase.md.verlet import VelocityVerlet

from .smoke_models import calculator


def main():
    parser = argparse.ArgumentParser(description="Compare fixed-physical-length NVE drift across timesteps")
    parser.add_argument("model", choices=["mace", "chgnet", "m3gnet"])
    parser.add_argument("start_frame", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--checkpoint", type=Path)
    args = parser.parse_args()
    if args.model == "mace" and args.checkpoint is None:
        parser.error("mace requires the original checkpoint")

    initial = read(args.start_frame, index=-1)
    if not initial.has("momenta"):
        raise ValueError("The initial snapshot must contain momenta")
    potential = calculator(args.model, args.checkpoint)
    with args.output.open("x") as stream:
        stream.write("dt_fs,step,time_fs,total_eV_per_atom,delta_meV_per_atom,temperature_K\n")
        for timestep in (0.5, 1.0, 2.0):
            atoms = initial.copy()
            atoms.calc = potential
            dynamics = VelocityVerlet(atoms, timestep=timestep * units.fs)
            initial_energy = atoms.get_total_energy() / len(atoms)
            for step in range(round(50 / timestep) + 1):
                if step:
                    dynamics.run(1)
                total_energy = atoms.get_total_energy() / len(atoms)
                temperature = atoms.get_temperature()
                if not np.isfinite([total_energy, temperature]).all():
                    raise ValueError(f"Invalid state at timestep {timestep}, step {step}")
                delta = 1000 * (total_energy - initial_energy)
                stream.write(f"{timestep},{step},{step*timestep},{total_energy},{delta},{temperature}\n")
                stream.flush()


if __name__ == "__main__":
    main()
