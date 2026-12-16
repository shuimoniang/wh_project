#!/bin/bash
set -euo pipefail
out=${1:?output directory}
mkdir "$out"
export OPENBLAS_NUM_THREADS=1
for t in 498 548 648; do
    for seed in 1729 2718; do
        cell=beta_li3ps4_${t}K
        id=${cell}_m3gnet_${seed}
        python -m scripts.site_hops "results/production/$id" \
          "data/reference/aflow_beta_li3ps4/site_maps/${cell}_sites.dat" \
          "$out/$id" --map-structure "data/beta_li3ps4_cells/$cell.extxyz" \
          --frame-fs 10 --coordinates continuous --sample-fs 10 --skip-fs 10000 --duration-fs 100000
        echo "$id"
    done
done
