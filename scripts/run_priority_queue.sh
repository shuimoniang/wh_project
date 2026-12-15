#!/usr/bin/env bash
set -euo pipefail

cpu=${1:?Pass the CPU number}
deadline=${2:?Pass the authorized deadline as a Unix timestamp}
phase=${3:-priority}
root=results/production
mkdir -p "$root"

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES=-1 RAYON_NUM_THREADS=1
export FASTATOMSTRUCT_NO_TELEMETRY=1
export TF_USE_LEGACY_KERAS=1 TF_NUM_INTEROP_THREADS=1 TF_NUM_INTRAOP_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2

simulate() {
  local model=$1 structure=$2 output=$3 temperature=$4 seed=$5 steps=$6
  shift 6
  local remaining=$(( deadline - $(date +%s) ))
  local python=python3 packages=/tmp/umlip-torch-stack
  local options=()
  (( remaining > 0 ))
  case "$model" in
    mace)
      packages=/tmp/umlip-fastatomstruct:/tmp/umlip-torch-stack
      options=(--backend fastatomstruct --checkpoint /tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model)
      ;;
    m3gnet)
      python=/home/ubuntu/miniforge3/envs/ai4m/bin/python
      packages=/tmp/umlip-tf-legacy
      ;;
  esac
  printf '%s CPU %s %s → %s steps\n' "$(date -Iseconds)" "$cpu" "$output" "$steps"
  timeout --kill-after=15s "$remaining" env PYTHONPATH="$packages" taskset -c "$cpu" "$python" \
    -m scripts.run_pilot "$model" "$structure" "$output" --steps "$steps" \
    --temperature "$temperature" --seed "$seed" "${options[@]}" "$@" >> "$output.log" 2>&1
  local goal
  printf -v goal 'chunk-%09d' "$steps"
  test -f "$output/$goal/chunk.json"
}

zig2() {
  local model=$1 temperature=$2 seed=$3
  simulate "$model" data/qi_zig2_relaxed.cif "$root/qi_zig2_${temperature}K_${model}_${seed}" \
    "$temperature" "$seed" 110000
}

beta() {
  local model=$1 temperature=$2 seed=$3
  simulate "$model" "data/beta_li3ps4_cells/beta_li3ps4_${temperature}K.extxyz" \
    "$root/beta_li3ps4_${temperature}K_${model}_${seed}" "$temperature" "$seed" 110000
}

wait_for_checkpoint() {
  local run=$1 steps=$2 goal
  printf -v goal 'chunk-%09d' "$steps"
  printf '%s CPU %s waiting for %s/%s\n' "$(date -Iseconds)" "$cpu" "$run" "$goal"
  while [ ! -f "$run/$goal/chunk.json" ]; do
    (( $(date +%s) < deadline ))
    sleep 30
  done
}

if [ "$phase" = extension ]; then
  # Yield each core until its existing priority work has committed the final checkpoint.
  case "$cpu" in
    0) wait_for_checkpoint "$root/qi_zig2_600K_m3gnet_2718" 110000 ;;
    1) wait_for_checkpoint "$root/qi_zig2_700K_m3gnet_2718" 110000 ;;
    2) wait_for_checkpoint "$root/qi_zig2_600K_chgnet_2718" 110000 ;;
    3) wait_for_checkpoint "$root/qi_zig2_800K_m3gnet_2718" 110000 ;;
    4) wait_for_checkpoint "$root/qi_zig2_700K_chgnet_3141" 110000 ;;
    5) wait_for_checkpoint results/performance/matched_700K/m3gnet_rep3 30 ;;
    6) wait_for_checkpoint "$root/qi_zig2_800K_mace_2718" 110000 ;;
    *) printf 'No extension queue for CPU %s\n' "$cpu" >&2; exit 2 ;;
  esac
  exec 9>"$root/.cpu-${cpu}.lock"
  remaining=$(( deadline - $(date +%s) ))
  (( remaining > 0 ))
  flock -w "$remaining" 9
  case "$cpu" in
    0) beta m3gnet 648 1729; beta m3gnet 648 2718 ;;
    1) beta m3gnet 548 1729; beta m3gnet 548 2718 ;;
    2) simulate chgnet data/qi_zig2_relaxed.cif results/pilot/qi_zig2_700K_chgnet_1729 700 1729 110000 ;;
    3) beta m3gnet 498 1729; beta m3gnet 498 2718 ;;
    4) zig2 chgnet 900 1729 ;;
    5) beta chgnet 648 1729 ;;
    6) beta mace 648 1729 ;;
  esac
  exit
fi

if [ "$phase" != priority ]; then
  printf 'Unknown queue phase %s\n' "$phase" >&2
  exit 2
fi
exec 9>"$root/.cpu-${cpu}.lock"
flock -n 9

case "$cpu" in
  0) zig2 mace 600 1729; zig2 m3gnet 600 1729; zig2 m3gnet 600 2718 ;;
  1) zig2 mace 700 2718; zig2 m3gnet 700 1729; zig2 m3gnet 700 2718 ;;
  2) zig2 chgnet 600 1729; zig2 chgnet 600 2718 ;;
  3) zig2 mace 800 1729; zig2 m3gnet 800 1729; zig2 m3gnet 800 2718 ;;
  4) zig2 chgnet 700 2718; zig2 chgnet 700 3141 ;;
  5)
    zig2 chgnet 800 1729
    zig2 chgnet 800 2718
    timing=results/performance/matched_700K
    mkdir -p "$timing"
    for model in mace chgnet m3gnet; do
      for replica in 1 2 3; do
        simulate "$model" results/smoke/vasp_onecore/POSCAR "$timing/${model}_rep${replica}" \
          700 1729 30 --step-fs 2 --stride 5 --chunk 5
      done
    done
    ;;
  6)
    simulate chgnet data/reference/crysf_lgps_650K/first_frame.extxyz \
      results/pilot/crysf_lgps_650K_chgnet_1729 650 1729 30000
    zig2 mace 800 2718
    ;;
  7)
    zig2 mace 600 2718
    simulate mace data/qi_zig2_relaxed.cif results/pilot/qi_zig2_700K_mace_1729_rust 700 1729 110000
    ;;
  *) printf 'No priority queue for CPU %s\n' "$cpu" >&2; exit 2 ;;
esac
