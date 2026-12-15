import argparse
import json
from itertools import islice
from pathlib import Path

import numpy as np
from ase import units
from scipy.integrate import cumulative_trapezoid
from tidynamics import acf

from .analyze_transport import ANGSTROM2_PER_PS_TO_CM2_PER_S, trajectory_frames


def tracer_vacf(velocities, lithium, masses):
    if not lithium.any() or lithium.all():
        raise ValueError("Tracer VACF requires both Li and framework atoms")
    framework = ~lithium
    drift = np.average(velocities[:, framework], axis=1, weights=masses[framework])
    lithium_velocity = velocities[:, lithium]
    relative = lithium_velocity - drift[:, None, :]
    return tuple(acf(components.reshape(len(velocities), -1)) / lithium.sum() for components in (relative, lithium_velocity))


def main():
    parser = argparse.ArgumentParser(description="Integrate a sampled Li tracer VACF as a Green–Kubo diagnostic")
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--skip-frames", type=int, required=True)
    parser.add_argument("--stop-frame", type=int, required=True)
    parser.add_argument("--sample-stride", type=int, default=1)
    parser.add_argument("--max-lag-ps", type=float, required=True)
    args = parser.parse_args()
    if not 0 <= args.skip_frames < args.stop_frame or args.sample_stride < 1:
        parser.error("Specify an increasing frame window and positive stride")

    run = json.loads((args.run / "run.json").read_text())
    cadence_ps = run["step_fs"] * run["stride"] * args.sample_stride / 1000
    indices = range(args.skip_frames, args.stop_frame, args.sample_stride)
    if not np.isfinite(args.max_lag_ps) or not cadence_ps <= args.max_lag_ps <= (len(indices) - 1) * cadence_ps / 3:
        parser.error("Maximum lag must lie within one third of the sampled trajectory span")
    frames = iter(islice(trajectory_frames(args.run), args.skip_frames, args.stop_frame, args.sample_stride))
    first = next(frames, None)
    if first is None or not first.has("momenta"):
        raise ValueError("Expected committed frames with stored ASE momenta")
    velocities = [first.get_velocities()]
    for frame in frames:
        if not frame.has("momenta") or not np.array_equal(frame.numbers, first.numbers):
            raise ValueError("Missing momenta or inconsistent atom ordering")
        velocities.append(frame.get_velocities())
    stacked = np.asarray(velocities) * units.fs * 1000
    if len(stacked) != len(indices) or not np.isfinite(stacked).all():
        raise ValueError("Requested velocity samples unavailable or non-finite")

    vacf = tracer_vacf(stacked, first.numbers == 3, first.get_masses())
    lags = np.arange(len(stacked)) * cadence_ps
    selected = lags <= args.max_lag_ps + 1e-12
    lags = lags[selected]
    relative, lab = (curve[selected] for curve in vacf)
    integral = [cumulative_trapezoid(curve, lags, initial=0) * ANGSTROM2_PER_PS_TO_CM2_PER_S / 3 for curve in (relative, lab)]
    args.output.mkdir(parents=True, exist_ok=False)
    np.savetxt(
        args.output / "green_kubo.csv", np.column_stack([lags, relative, lab, *integral]), delimiter=",", comments="",
        header="lag_ps,framework_vacf_A2_ps2,lab_vacf_A2_ps2,framework_integral_cm2_s,lab_integral_cm2_s",
    )
    (args.output / "green_kubo.json").write_text(json.dumps({
        "trajectory": str(args.run), "status": "diagnostic_requires_correlation_convergence",
        "start_frame": args.skip_frames, "stop_frame_exclusive": args.stop_frame,
        "cadence_fs": cadence_ps * 1000, "sampled_frames": len(stacked), "max_lag_ps": float(lags[-1]),
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
