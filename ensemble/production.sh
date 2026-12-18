#!/bin/bash
# Start only after the dedicated 10 ps equilibration has released its lock.
set -eu
cd "$(dirname "$0")"
run=local/qi_zig2_900K_mix_1729
test -e "$run/lock"
flock -x "$run/lock" /usr/bin/python3 qi_gate.py "$run" > local/qi_gate.json
/usr/bin/python3 -u qi.py 110000
PYTHONPATH=../github-latest:../round2 /usr/bin/python3 -m scripts.qualify_production "$run" ../round2/campaign.json local/qi_qc
/usr/bin/python3 qi_compare.py
