#!/usr/bin/env bash
# Read committed chunks only. Run from the project root after the queue exits.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
snapshot=$(mktemp -d)
printf 'Staging directory %s\n' "$snapshot"
python3 -m scripts.experiment_inventory configs/campaign.json results "$snapshot/experiment_manifest.csv"
python3 -m scripts.audit_resume "$snapshot/experiment_manifest.csv" > "$snapshot/checkpoint_audit.csv"
python3 -m scripts.remaining_cost "$snapshot/experiment_manifest.csv" > "$snapshot/remaining_cost.csv"
python3 -m scripts.summarize_diffusion "$snapshot/experiment_manifest.csv" results/production_qc configs/transport_reviews.csv results/reference/arrhenius/published_diffusion.csv "$snapshot/tables"
python3 -m scripts.audit_seed_qc results/production_qc > "$snapshot/seed_audit.csv"
sha256sum --quiet -c results/trajectory_archive.sha256
cp "$snapshot"/*.csv results/
cp "$snapshot"/tables/*.csv results/production_tables/
python3 -m scripts.plan_remaining >results/resume_plan.csv
python3 -m scripts.recheck_published >results/published_arithmetic.csv
python3 -m scripts.index_trajectory_archive results/experiment_manifest.csv results/trajectory_archive.sha256
sha256sum --quiet -c results/trajectory_archive.sha256
