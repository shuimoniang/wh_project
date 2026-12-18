#!/bin/bash
set -eu
cd "$(dirname "$0")"
run=local/qi_zig2_900K_mix_2718
/usr/bin/python3 -u qi.py 10000 --seed 2718
/usr/bin/python3 qi_gate.py "$run" >local/gate2718.json
/usr/bin/python3 -u qi.py 110000 --seed 2718
PYTHONPATH=../github-latest:../round2 /usr/bin/python3 -m scripts.qualify_production "$run" ../round2/campaign.json local/qc2718
