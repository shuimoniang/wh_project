#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum --quiet -c FILES.sha256
sha256sum --quiet -c migration/weights.sha256
sha256sum --quiet -c results/trajectory_archive.sha256
tmp=$(mktemp -d)
python3 -m scripts.experiment_inventory configs/campaign.json results "$tmp/inventory.csv"
cmp results/experiment_manifest.csv "$tmp/inventory.csv"
python3 -m scripts.recheck_published > "$tmp/recomputed.csv"
git bundle list-heads migration/history.bundle
echo "Archive verified. Recomputed files: $tmp"
