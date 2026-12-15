# Zig_2 兼容性短测复现

从项目根目录运行。以下隔离路径是本次工作会话使用的路径。模型文件和依赖变更后须重新核验 SHA-256 和记录版本。

```bash
python3 -m pip install --no-deps --target /tmp/umlip-torch-stack \
  mace-torch==0.3.15 chgnet==0.3.8 e3nn==0.4.4 opt-einsum-fx==0.1.4 \
  matscipy==1.1.1 tidynamics==1.1.2 lmdb==3.0.0 nvidia-ml-py3==7.352.0 \
  python-hostlist==2.3.0 torch-dftd==0.5.3
mkdir -p /tmp/umlip-ref
curl -fL https://github.com/ACEsuit/mace-foundations/releases/download/mace_mp_0/2023-12-03-mace-128-L1_epoch-199.model \
  -o /tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model
env PYTHONPATH=/tmp/umlip-torch-stack OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=-1 \
  python3 scripts/smoke_models.py mace data/qi_zig2_relaxed.cif /tmp/umlip-mace-recheck \
  --checkpoint /tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model
env PYTHONPATH=/tmp/umlip-torch-stack OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=-1 \
  python3 scripts/smoke_models.py chgnet data/qi_zig2_relaxed.cif /tmp/umlip-chgnet-recheck
/home/ubuntu/miniforge3/envs/ai4m/bin/python -m pip install --no-deps \
  --target /tmp/umlip-tf-legacy tf-keras==2.20.1
env PYTHONPATH=/tmp/umlip-tf-legacy TF_USE_LEGACY_KERAS=1 TF_NUM_INTEROP_THREADS=1 \
  TF_NUM_INTRAOP_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=-1 \
  /home/ubuntu/miniforge3/envs/ai4m/bin/python scripts/smoke_models.py m3gnet \
  data/qi_zig2_relaxed.cif /tmp/umlip-m3gnet-recheck
```

Torch 路线复用本机 Python 3.10.12、ASE 3.26.0、PyTorch 2.9.1、pymatgen 2025.6.14。M3GNet 路线复用 `ai4m` 的 TensorFlow 2.20.0、ASE 3.26.0、M3GNet 0.2.4 和随软件打包的 `MP-2021.2.8-EFS`。MACE 和 e3nn 使用可信发布件的旧 PyTorch 格式。当前环境允许 PyTorch 对这些发布件按 legacy 格式加载，其他来源权重不适用。
