"""Build a new baseline and a reviewed extension scenario without modifying earlier batches."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .summarize_diffusion import read_csv, write_csv

ROOT = Path("results/recheck")
REFERENCE = Path("results/reference/arrhenius/published_diffusion.csv")
DEFAULT_GROUPS = [
    ["chg700-long/extension.csv", "results/extension_qc", "chg700-long/decisions.csv"],
    ["combined38/mace600.csv", "results/mace_extension_qc", "combined38/decisions.csv"],
]


def index(rows):
    result = {}
    for row in rows:
        key = row["run_id"]
        if key in result:
            raise ValueError(f"Duplicate entry for {key}")
        result[key] = row
    return result


def completed(rows):
    jobs = index(r for r in rows if r["stage"] == "production_candidate")
    if len(jobs) != 90:
        raise ValueError("Expected the full 90-condition campaign")
    physical = {(r["reference_id"], r["temperature_K"], r["model"], r["seed"]) for r in jobs.values()}
    if len(physical) != len(jobs):
        raise ValueError("Repeated physical condition")
    return {k: r for k, r in jobs.items() if r["state"] == "target_reached_pending_qc"}


def validate_transition(old, new, decisions):
    for key, row in old.items():
        if row != new.get(key):
            raise ValueError(f"Existing completed entry changed: {key}")
    if set(new) - set(old) != set(decisions):
        raise ValueError("Require exactly one explicit decision per newly completed run")
    for key, decision in decisions.items():
        qc = Path(decision["qc_root"]) / key / "production_qc.json"
        record = json.loads(qc.read_text())
        if (qc.parent.name != key or Path(record["run"]) != Path(new[key]["run_manifest"]).parent
                or record["total_steps"] != 110000 or not Path(decision["evidence"]).is_file()):
            raise ValueError(key)
        if decision["transport_review"] == "pass" and record["status"] != "numeric_checks_pass":
            raise ValueError(f"Failed transport checks: {key}")
        if decision["structure_review"] == "pass" and record["structure_diagnostic"]["structural_risk_flag"]:
            raise ValueError(f"Structure alert requires separate adjudication: {key}")


def execute(script, *args):
    subprocess.run([sys.executable, "-m", "scripts." + script, *args], check=True)


def summarize(folder):
    execute("summarize_diffusion", folder/"inventory.csv", folder/"qc", folder/"reviews.csv",
            REFERENCE, folder/"tables")


def advance(base, inventory, additions, groups):
    old = completed(read_csv(base/"inventory.csv"))
    new = completed(read_csv(inventory))
    decisions = index(read_csv(additions))
    reviews = read_csv(base/"reviews.csv")
    if set(index(reviews)) != set(old):
        raise ValueError("Base reviews do not cover exactly the completed runs")
    validate_transition(old, new, decisions)
    baseline = ROOT / f"batch{len(new)}"
    combined = ROOT / f"combined{len(new)}"
    if baseline.exists() or combined.exists():
        raise FileExistsError("Use a fresh batch number")
    extra = set()
    for path, _, _ in groups:
        ids = set(index(read_csv(ROOT/path)))
        if not ids <= set(new) or ids & extra:
            raise ValueError("Unfinished or repeated extension group")
        extra.update(ids)
    baseline.mkdir()
    shutil.copy2(inventory, baseline/"inventory.csv")
    shutil.copytree(base/"qc", baseline/"qc")
    for key, decision in decisions.items():
        shutil.copytree(Path(decision["qc_root"])/key, baseline/"qc"/key)
        reviews.append({k: decision[k] for k in reviews[0]})
    write_csv(baseline/"reviews.csv", list(reviews[0]), reviews)
    summarize(baseline)
    render_groups(baseline, combined, groups)
    print(baseline, combined/"current", len(new), len(extra))


def render_groups(baseline, combined, groups):
    combined.mkdir()
    (combined/"groups.json").write_text(json.dumps(groups, indent=2) + "\n")
    source = baseline
    for n, (path, qc, review) in enumerate(groups, 1):
        target = combined / ("current" if n == len(groups) else f"stage{n}")
        execute("extension_snapshot", source, ROOT/path, qc, ROOT/review, target)
        source = target
    summarize(source)
    execute("plot_production_transport", source/"tables", REFERENCE, source)



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("additions", type=Path)
    parser.add_argument("--group", nargs=3, action="append", default=[])
    parser.add_argument("--prior-revision", type=int, default=1)
    args = parser.parse_args()
    if args.prior_revision < 1:
        parser.error("Revision must be positive")
    suffix = "" if args.prior_revision == 1 else f"v{args.prior_revision}"
    prior = ROOT / (args.base.name.replace("batch", "combined") + suffix) / "groups.json"
    if suffix and not prior.is_file():
        parser.error("Missing prior revision")
    groups = json.loads(prior.read_text()) if prior.exists() else DEFAULT_GROUPS
    advance(args.base, args.inventory, args.additions, groups + args.group)
