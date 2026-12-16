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

### 单 GPU 节点预检（尚无 GPU 实测）

只在已分配一张可见 GPU 且已获预算的环境中执行。沿用调度器的可见设备，不调用屏蔽 CUDA 的 CPU 队列。各环境须安装支持本节点驱动的 PyTorch 或 TensorFlow。以实际路径替换原权重和解释器。当前主机无 GPU，已验证拒绝启动，未验证实际 GPU 速度或数值一致性。

```bash
python3 -m scripts.smoke_models mace data/qi_zig2_relaxed.cif results/gpu_probe/mace --device cuda --checkpoint /tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model
python3 -m scripts.smoke_models chgnet data/qi_zig2_relaxed.cif results/gpu_probe/chgnet --device cuda
TF_USE_LEGACY_KERAS=1 /home/ubuntu/miniforge3/envs/ai4m/bin/python -m scripts.smoke_models m3gnet data/qi_zig2_relaxed.cif results/gpu_probe/m3gnet --device cuda
```

smoke.json 记录设备与框架，检查模型权重放置不代表全部算子均在 GPU 上运行。先比较同构型初始能量、力和温度稳定性，再对各材料实测稳态吞吐。run_pilot 支持 --device cuda 与默认后端组合。使用独立目录和新种子，禁止拼接 CPU 与 GPU 轨迹。CPU 数据保留原清单格式。GPU 工作流计时单独报告，不混入单核 C7 对比。
