#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
base=$PWD
model=$1
seed=$2
case "$seed" in 2718|3141|1618) ;; *) exit 2;; esac
name=qi_zig2_900K_${model}_${seed}
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2 TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 DP_INTRA_OP_PARALLELISM_THREADS=2 DP_INTER_OP_PARALLELISM_THREADS=1
if [ "$model" = mix ]; then
    run=local/$name
    /usr/bin/python3 -u qi.py 10000 --seed "$seed"
    /usr/bin/python3 qi_gate.py "$run" > "local/gate$seed.json"
    /usr/bin/python3 -u qi.py 110000 --seed "$seed"
else
    case "$model" in dp|mpa|matter) ;; *) exit 2;; esac
    mkdir -p local/control/runs
    cd local/control
    for path in github-latest planA; do
        test -e "../$path" || ln -s "$base/../$path" "../$path"
        test "$(realpath "../$path")" = "$(realpath "$base/../$path")"
    done
    run=runs/$name
    PYTHONPATH="../planA/lib-$model:../github-latest" /usr/bin/python3 -u "$base/../round2/worker.py" "$name" "$model" 900 "$seed" ../github-latest/data/qi_zig2_relaxed.cif
fi
PYTHONPATH="$base/../github-latest:$base/../round2" /usr/bin/python3 -m scripts.qualify_production "$run" "$base/../round2/campaign.json" "$base/local/qc_$name"
