#!/usr/bin/env bash
set -eu
deadline=$(( $(date +%s) + 3500 ))
test -f results/pilot/qi_zig2_700K_mace_1729_rust/chunk-000104000/chunk.json
test -f results/production/qi_zig2_900K_chgnet_1729/chunk-000108000/chunk.json
bash scripts/run_priority_queue.sh 7 "$deadline" priority &
a=$!
bash scripts/run_priority_queue.sh 4 "$deadline" extension &
b=$!
status=0
wait "$a" || status=1
wait "$b" || status=1
PYTHONPATH=/tmp/umlip-torch-stack OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m scripts.collect_production_qc configs/campaign.json results results/production_qc
exit "$status"
