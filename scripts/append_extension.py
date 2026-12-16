"""Append one reviewed triplet without changing the baseline or an earlier analysis."""
import argparse
import json
from pathlib import Path

from .advance_batch import ROOT, completed, index, read_csv, render_groups
from .extension_snapshot import replace_group
from .rebuild_snapshot import scenario


def append(number, revision, group):
    previous = scenario(number, revision)
    target = scenario(number, revision + 1)
    prior = json.loads((previous / "groups.json").read_text())
    inventory = read_csv(previous / "current/inventory.csv")
    reviews = read_csv(previous / "current/reviews.csv")
    if len(completed(inventory)) != number:
        raise ValueError("Unexpected number of completed trajectories")
    rows = read_csv(ROOT / group[0])
    decisions = read_csv(ROOT / group[2])
    if set(index(rows)) != set(index(decisions)):
        raise ValueError("Require one decision per extension")
    replace_group(inventory, reviews, rows, Path(group[1]), decisions)
    render_groups(ROOT / f"batch{number}", target, prior + [group])
    print(target / "current")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("number", type=int)
    parser.add_argument("revision", type=int)
    parser.add_argument("group", nargs=3)
    args = parser.parse_args()
    append(args.number, args.revision, args.group)
