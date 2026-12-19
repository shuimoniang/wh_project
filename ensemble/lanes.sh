#!/bin/bash
# Two queues can start while the matching 2718 worker holds its lock.
set -eu
cd "$(dirname "$0")"
case "$1" in
 mpa) tasks="mix:3141 mpa:3141 mix:1618 mpa:1618";;
 dp) tasks="matter:3141 dp:3141 matter:1618 dp:1618";;
 *) exit 2;;
esac
exec 9>"local/lane_$1.lock"
flock -n 9
ready=local/control/runs/qi_zig2_900K_${1}_2718
test -e "$ready/lock"
flock "$ready/lock" test -s "$ready/chunk-000110000/chunk.json"
for task in $tasks; do
    model=${task%:*}
    seed=${task#*:}
    if [ -s "local/qc_qi_zig2_900K_${model}_${seed}/production_qc.json" ]; then continue; fi
    echo "$(date -Iseconds) $task"
    bash replicate.sh "$model" "$seed" >"local/$model$seed.log" 2>&1
done
