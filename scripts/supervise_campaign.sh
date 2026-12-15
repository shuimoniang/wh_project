#!/usr/bin/env bash
set -euo pipefail

deadline=${1:?Pass the authorized deadline as a Unix timestamp}
root=results/production
qc=results/production_qc
mkdir -p "$root" "$qc"
exec 8>"$root/.supervisor.lock"
flock -n 8

pids=()
for cpu in 0 1 2 3 4 5 6 7; do
  (
    bash scripts/run_priority_queue.sh "$cpu" "$deadline"
    if [ "$cpu" -lt 7 ]; then
      bash scripts/run_priority_queue.sh "$cpu" "$deadline" extension
    fi
  ) >> "$root/cpu-${cpu}-supervisor.log" 2>&1 &
  pids+=("$!")
done

env PYTHONPATH=/tmp/umlip-torch-stack OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  nice python3 -m scripts.collect_production_qc configs/campaign.json results "$qc" \
  --deadline "$deadline" >> "$qc/collector.log" 2>&1 &
pids+=("$!")

failed=0
for pid in "${pids[@]}"; do
  if ! wait "$pid"; then
    printf '%s queue or QC worker %s ended early; see its run log\n' "$(date -Iseconds)" "$pid" >&2
    failed=1
  fi
done
exit "$failed"
