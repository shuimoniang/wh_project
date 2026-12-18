#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1
name=qi_zig2_900K_matter_2718
mkdir -p local/runs
test ! -e runs || exit 2
# Run the unchanged round2 worker from a dedicated directory with matching relative paths.
base=$PWD
mkdir -p local/control/runs
cd local/control
for path in github-latest planA; do
    test -e "../$path" || ln -s "$base/../$path" "../$path"
    test "$(realpath "../$path")" = "$(realpath "$base/../$path")"
done
PYTHONPATH=../github-latest /usr/bin/python3 -u "$base/../round2/worker.py" "$name" matter 900 2718 ../github-latest/data/qi_zig2_relaxed.cif
PYTHONPATH=../github-latest:"$base/../round2" /usr/bin/python3 -m scripts.qualify_production "runs/$name" "$base/../round2/campaign.json" qc
