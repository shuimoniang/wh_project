"""Replay reviewed groups in an empty directory and compare frozen results."""
import argparse
import json
from pathlib import Path

from .advance_batch import ROOT, REFERENCE, completed, execute, read_csv, summarize


def compare(source, frozen):
    for name in ("benchmark_errors.csv", "activation_energy.csv", "diffusion_results.csv"):
        actual = (source/"tables"/name).read_bytes()
        if name == "diffusion_results.csv":
            actual = actual.replace(str(source/"qc").encode(), str(frozen/"qc").encode())
        if actual != (frozen/"tables"/name).read_bytes():
            raise ValueError(f"Mismatch in {frozen}/{name}")


def scenario(number, revision):
    if revision < 1:
        raise ValueError("Revision must be positive")
    suffix = "" if revision == 1 else f"v{revision}"
    return ROOT / f"combined{number}{suffix}"


def rebuild(number, out, revision=1):
    base = ROOT / f"batch{number}"
    combined = scenario(number, revision)
    if len(completed(read_csv(base/"inventory.csv"))) != number:
        raise ValueError("Unexpected completion count")
    out.mkdir(parents=True, exist_ok=False)
    execute("summarize_diffusion", base/"inventory.csv", base/"qc", base/"reviews.csv",
            REFERENCE, out/"tables")
    compare(out, base)
    source = base
    groups = json.loads((combined/"groups.json").read_text())
    for i, (inventory, qc, reviews) in enumerate(groups, 1):
        target = out / ("current" if i == len(groups) else f"stage{i}")
        execute("extension_snapshot", source, ROOT/inventory, qc, ROOT/reviews, target)
        source = target
    if source == base:
        raise ValueError("No extension groups")
    summarize(source)
    frozen = combined/"current"
    compare(source, frozen)
    for name in ("inventory.csv", "reviews.csv"):
        if (source/name).read_bytes() != (frozen/name).read_bytes():
            raise ValueError(name)
    execute("plot_production_transport", source/"tables", REFERENCE, source)
    print(number, "runs,", len(groups), "groups, matched both sets of tables")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("number", type=int)
    parser.add_argument("out", type=Path)
    parser.add_argument("--revision", type=int, default=1)
    args = parser.parse_args()
    rebuild(args.number, args.out, args.revision)
