"""Isolate a reviewed full-seed extension scenario; never replace the 100 ps records."""
import argparse
import json
from pathlib import Path

from .summarize_diffusion import read_csv, write_csv
from .extension_review import validate_parent
from .experiment_inventory import completed_steps


def replace_group(inventory, reviews, updates, qc_root, evidence):
    expected = {1729, 2718, 3141}
    if len(updates) != 3 or {int(r["seed"]) for r in updates} != expected:
        raise ValueError("Need a full independent triplet")
    if len({(r["model"],r["temperature_K"],r["reference_id"]) for r in updates}) != 1:
        raise ValueError("Mixed extension group")
    for updated in updates:
        key = updated["run_id"]
        original, = [r for r in inventory if r["stage"] == "production_candidate" and r["run_id"] == key]
        if any(original[k] != updated[k] for k in ("temperature_K","reference_id","structure","seed","model","step_fs","equilibration_steps")):
            raise ValueError(key)
        if (int(original["checkpoint_steps"]) != 110000 or int(updated["target_total_steps"]) != 210000
                or int(updated["checkpoint_steps"]) != 210000):
            raise ValueError("Unfinished branch")
        path = Path(updated["run_manifest"])
        meta = json.loads(path.read_text())
        parent, _ = validate_parent(path.parent, meta, updated["model"], int(updated["temperature_K"]), int(updated["seed"]))
        if parent != Path(original["run_manifest"]).parent or completed_steps(path.parent) != 210000:
            raise ValueError("Incorrect parent or extension")
        qc = json.loads((qc_root/key/"production_qc.json").read_text())
        if Path(qc["run"]) != path.parent or qc["total_steps"] != 210000:
            raise ValueError("Extension QC mismatch")
        review, = [r for r in reviews if r["run_id"] == key]
        decision, = [r for r in evidence if r["run_id"] == key]
        if not decision["evidence"] or not Path(decision["evidence"]).is_file() or decision["evidence"] == review["evidence"]:
            raise ValueError("Extension must have its own scientific review")
        original.update(updated)
        review.update(decision)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base",type=Path)
    parser.add_argument("inventory",type=Path)
    parser.add_argument("extension_qc",type=Path)
    parser.add_argument("decisions",type=Path)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    inventory = read_csv(args.base/"inventory.csv")
    reviews = read_csv(args.base/"reviews.csv")
    extra = read_csv(args.inventory)
    replace_group(inventory,reviews,extra,args.extension_qc,read_csv(args.decisions))
    replacements = {r["run_id"] for r in extra}
    (args.out/"qc").mkdir(parents=True,exist_ok=False)
    for row in inventory:
        if row["stage"] != "production_candidate" or row["state"] != "target_reached_pending_qc":
            continue
        key = row["run_id"]
        root = args.extension_qc if key in replacements else args.base/"qc"
        source = root/key
        if not (source/"production_qc.json").is_file():
            raise ValueError(key)
        import os
        link = args.out/"qc"/key
        link.symlink_to(os.path.relpath(source,link.parent),target_is_directory=True)
    write_csv(args.out/"inventory.csv",list(inventory[0]),inventory)
    write_csv(args.out/"reviews.csv",list(reviews[0]),reviews)
