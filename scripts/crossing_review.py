"""Split 200 ps MSD into within-half and cross-boundary displacement pairs."""
import argparse
import csv
from pathlib import Path

import numpy as np

from .analyze_transport import framework_center_displacement, mean_msd, read_positions


def split(xyz, lag):
    half = len(xyz)//2
    if len(xyz) != 2*half + 1 or not 1 <= lag <= half:
        raise ValueError("Expected two equal intervals with a common boundary")
    d = xyz[lag:] - xyz[:-lag]
    square = (d**2).sum(axis=2).mean(axis=1)
    crossing = (np.arange(len(square)) < half) & (np.arange(len(square)) + lag > half)
    if crossing.sum() != lag-1:
        raise ValueError(lag)
    return square[~crossing], square[crossing]


def review(seed, temperature=800, model="mace"):
    cohort = "beta_li3ps4" if temperature in (498, 548, 573) else "qi_zig2"
    name = f"{cohort}_{temperature}K_{model}_{seed}"
    run = Path("results/extensions") / name
    qc = Path("results/mace_extension_qc" if temperature in (600, 800) else f"results/mace{temperature}_extension_qc")
    if model == "mace" and temperature in (498, 548, 573):
        qc = Path(f"results/beta{temperature}_extension_qc")
    elif model == "chgnet" and temperature in (650, 800):
        qc = Path(f"results/chg{temperature}_extension_qc")
    elif model != "mace":
        raise ValueError((model, temperature))
    msd = np.loadtxt(qc/name/"msd.csv", delimiter=",", skiprows=1)
    frame, pos = read_positions(run, "continuous", 21001)
    pos = pos[1000:]
    li = frame.numbers == 3
    xyz = pos[:, li] - framework_center_displacement(pos, li, frame.get_masses())[:, None]
    within = (mean_msd(xyz[:10001]) + mean_msd(xyz[10000:]))/2
    for lag in (1000, 2000, 2500, 5000):
        inside, cross = split(xyz, lag)
        np.testing.assert_allclose(inside.mean(), within[lag], rtol=1e-9)
        np.testing.assert_allclose((inside.sum()+cross.sum())/(len(xyz)-lag), msd[lag, 2], rtol=1e-9)
    for low, high in [(10, 25), (20, 50)]:
        idx = np.arange(low*100, high*100+1)
        x = idx/100
        all_d, within_d = np.polyfit(x, np.column_stack((msd[idx, 2], within[idx])), 1)[0]*1e-4/6
        yield [seed, low, high, all_d, within_d, 100*(within_d/all_d-1),
               (idx[0]-1)/(len(xyz)-idx[0]), (idx[-1]-1)/(len(xyz)-idx[-1])]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("seeds", type=int, nargs="+")
    parser.add_argument("--temperature", type=int, choices=(498, 500, 548, 573, 600, 650, 700, 800), default=800)
    parser.add_argument("--model", choices=("chgnet", "mace"), default="mace")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.model == "chgnet" and args.temperature not in (650, 800):
        parser.error("CHGNet requires 650 or 800 K")
    if args.model == "mace" and args.temperature == 650:
        parser.error("650 K requires --model chgnet")
    group = f"beta{args.temperature}" if args.temperature in (498, 548, 573) else f"mace{args.temperature}"
    if args.model == "chgnet":
        group = f"chg{args.temperature}"
    destination = args.out or Path(f"results/recheck/{group}-long") / ("cross_" + "_".join(map(str, args.seeds)) + ".csv")
    rows = [row for seed in args.seeds for row in review(seed, args.temperature, args.model)]
    with destination.open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow("seed low_ps high_ps D_all D_within change_pct cross_fraction_low cross_fraction_high".split())
        writer.writerows(rows)
