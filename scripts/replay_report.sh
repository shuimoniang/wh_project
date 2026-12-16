#!/bin/bash
# Run from project-work with the analysis environment active.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES='' MPLBACKEND=Agg
batch=${1:?specify baseline batch}
revision=${2:-1}
root=results/recheck
out=$(mktemp -d "$root/replay-$batch-XXXXXXXX")
echo "Replaying in $out"
python -m scripts.summarize_runtime results "$out/runtime.csv"
cmp results/runtime.csv "$out/runtime.csv"
python -m scripts.hardware_runtime "$out/hardware.csv"
cmp results/recheck/post88/timing/hardware.csv "$out/hardware.csv"
python -m scripts.rebuild_snapshot "$batch" "$out/snapshot" --revision "$revision"
tables="$out/snapshot/current/tables"
python -m scripts.seed_coverage "$tables" "$out"
python -m scripts.released_msd "$tables" "$out/released_msd.csv"
python -m scripts.beta_reference_audit "$out/snapshot/current" > "$out/beta_audit.csv"
python -m scripts.error_envelope "$tables" "$out/error_envelope.csv"
python -m scripts.beta_order_pair "$root/batch$batch" "$out/beta_order_pair.svg"
for script in core_msd_check core_msd_plot sulfur_registry plot_sulfur_registry; do
    python -m "scripts.$script" --out "$out"
done
for script in chg_temperature_review chg_temperature_bounds; do
    python -m "scripts.$script" "$root/combined67" --out "$out"
done
python -m scripts.beta_registry 1729 2718 3141 --out "$out"
for file in chg700-long/direct_msd.csv chg700-long/windows.csv sulfur_registry34.csv combined67/chg_temperature.csv combined67/chg_bounds.csv beta648/registry_1729_2718_3141.csv; do
    cmp "$root/$file" "$out/${file##*/}"
done
if [[ "$batch" == 88 && "$revision" == 1 ]]; then
    python -m scripts.duration_window_effect "$root/batch88" "$out/snapshot/current" "$out/duration_window.csv"
    python -m scripts.plot_duration_window "$out/duration_window.csv" "$out/duration_window.svg"
    cmp "$root/post88/duration_window.csv" "$out/duration_window.csv"
    mkdir "$out/paired"
    python -m scripts.matched_initial_fit "$out/snapshot/current" "$out/paired"
    for file in initial.csv matched.csv; do
        cmp "$root/paired87/$file" "$out/paired/$file"
    done
    python -m scripts.direct_window_audit "$out/snapshot/current" "$out/direct"
    for file in seeds.csv groups.csv; do
        cmp "$root/direct88/$file" "$out/direct/$file"
    done
    python -m scripts.check_replay88 "$out"
fi
printf 'Report replay finished in %s\n' "$out"
