#!/usr/bin/env bash
# Explicit one-model GPU compatibility test only, after allocation and authorization.
set -euo pipefail
cd "$(dirname "$0")/.."
model=${1:?choose mace chgnet or m3gnet}
args=()
case "$model" in
  mace) args=(--checkpoint migration/weights/2023-12-03-mace-128-L1_epoch-199.model) ;;
  chgnet) ;;
  m3gnet) export TF_USE_LEGACY_KERAS=1 ;;
  *) exit 2 ;;
esac
sha256sum --quiet -c migration/weights.sha256
python migration/check_weights.py "$model"
out="results/gpu_probe/${model}_$(date +%Y%m%dT%H%M%S)"
mkdir -p results/gpu_probe
test ! -e "$out"
python -m scripts.smoke_models "$model" data/qi_zig2_relaxed.cif "$out" --device cuda "${args[@]}"
python migration/compare_probe.py "$out" | tee "$out/first_frame_check.json"
