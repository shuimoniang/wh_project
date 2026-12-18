set -eu
cd "$(dirname "$0")"
export CUDA_VISIBLE_DEVICES=-1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2 DP_INTRA_OP_PARALLELISM_THREADS=2 DP_INTER_OP_PARALLELISM_THREADS=1 TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1
export TF_NUM_INTRAOP_THREADS=2 TF_NUM_INTEROP_THREADS=1
lib=$1
if [ "$1" = mace ]; then lib=mpa; fi
export PYTHONPATH="local/lib:local/tf:../planA/lib-$lib:../github-latest"
if [ "$1" = m3gnet ]; then export TF_USE_LEGACY_KERAS=1; exec "$HOME/miniforge3/envs/ai4m/bin/python" -u "${ENTRY:-predict.py}" "$1" "${2:-50}"; fi
exec /usr/bin/python3 -u "${ENTRY:-predict.py}" "$1" "${2:-50}"
