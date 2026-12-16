# 同 CPU 分子动力学计时

单核 VASP 任务用与三势相同的 50 原子 Zig_2 晶胞，700 K，VASP 6.5.1 gamma-only、PBE PAW、280 eV、NVT、2 fs。四 MPI rank 的 12 步短测单独保留。单 rank 初次在第一离子步的 Davidson `hamil` 调用中异常退出，后续只修改进程栈上限，`ulimit -s unlimited` 后进入自洽和离子推进。计时采样间隔为 10 fs。

以现有 12 步配置为母本，将 `NSW = 12` 替换为 `NSW = 30`、`NBLOCK = 1` 替换为 `NBLOCK = 5`。使用 `results/smoke/vasp/POSCAR` 和同一 (Li,Ge,P,S) 顺序的本地 PAW 配置。POTCAR 的 SHA-256 已在 `docs/gate_log.md` 登记。VASP MPI 运行需要本地 IPC 授权。

```bash
ulimit -s unlimited
env LD_LIBRARY_PATH=/home/ubuntu/intel/oneapi/2025.2/lib:/home/ubuntu/intel/oneapi/mpi/latest/lib \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 I_MPI_FABRICS=shm I_MPI_PIN=0 \
  timeout 600 taskset -c 5 /home/ubuntu/intel/oneapi/mpi/latest/bin/mpiexec -n 1 \
  /home/ubuntu/src/vasp/vasp.6.5.1/bin/vasp_gam > vasp.stdout 2>&1
```

丢弃前 10 个离子步计时，随后按 5 步分块检查波动。记录每步 SCF 是否达到 EDIFF，电子冷启动和权重加载另报。记录 VASP 稳态离子步 `LOOP+` 计时与 ASE checkpoint 块墙钟，比较采样间隔和输出内容。ASE 块含轨迹写入，VASP 自带电子日志，两者的程序内部 I/O 计时覆盖需要明确说明。物理时长成本使用真实积分步长，VASP 为 2 fs，ASE 为 1 fs。该 BO NVT 实测基线独立于 Dryad 原始 Car–Parrinello 轨迹。

## 单核实测结果

30 个离子步全部达到 EDIFF。XDATCAR 读回为 6 帧，符合 10 fs 写出间隔。首步 26.8034 s，第 11–30 步中位数 9.69535 s/step，四分位区间 [9.50770, 9.83808] s/step，四个五步块均值 9.03660、9.89516、9.75990、10.16616 s/step。按 2 fs 积分步长为 4847.675 s/ps（0.743 ps/h）。归档见 `results/smoke/vasp_onecore/`。完整 OUTCAR 的 SHA-256 为 `7600fc743a72b9e0536e91064e78748b0379cf64590da019263892ca86736e46`。

对照给出阶段性数值，使用同一 CPU 型号同等单核分配与同采样间隔。进程分别绑定不同核且曾并发，各势的热平衡进度和写入内容也有差异。

| 势 | 使用的 ASE 试跑计时 | s/step | s/ps | BO AIMD/MLIP 每步比 | BO AIMD/MLIP 每 ps 比 |
|---|---|---:|---:|---:|---:|
| MACE-MP-0 | 首个 500 步，含热浴启动 | 0.6250 | 625.0 | 15.5 | 7.76 |
| CHGNet | 500–2000 步，3 块中位数 | 0.2117 | 211.7 | 45.8 | 22.9 |
| M3GNet | 2000–12000 步，20 块中位数 | 0.04038 | 40.38 | 240 | 120 |

DFT 计时来自文本中的 30 条 `LOOP+`，模型块原始墙时取自 `results/pilot/qi_zig2_700K_*_1729/chunk-*/chunk.json`。C7 保持 PARTIAL，待统一稳态部分与记录测量边界后复核。

## 保持 MACE 权重的 CPU 加速

采用 fastatomstruct 2.3.0 的 Rust/XLA CPU 后端，与 mace-torch 0.3.15 读取同一个官方 MACE-MP-0 medium 检查点，均用 float32。对 Zig_2、CrySF LGPS 及 β-Li₃PS₄ 各做原结构和八个 0.005 Å 随机位移构型的能量、力、应力比较。最大偏差分别为 3.34×10⁻⁶ eV/atom、4.18×10⁻⁶ eV/Å、6.0×10⁻⁸ eV/Å³。丢弃前两个求值，三体系中位数求值加速为 2.18、2.36、2.62 倍。编译首次耗时约 23 s。基准绑定 CPU 7，并与该核上的 β 试跑重叠，绝对耗时会受竞争影响，结果作为后端选型依据。此实验衡量求值，完整 MD 加速须用单独 NVT 轨迹计时。

Zig_2 700 K 已提交新目录 `results/pilot/qi_zig2_700K_mace_1729_rust`，30 ps 目标。原 mace-torch 轨迹继续保存，后端与版本写入新轨迹的 run.json，检查点不会跨后端拼接。[原始一致性与计时](../results/performance/mace_cpu_backend_parity.json)

30 ps 试跑已完成。去除 2 ps 后，MACE Rust/XLA 的 56 个 500 步块中位数为 0.3572 s/step，对照 torch 的 8 个块中位数 0.6359 s/step。计入保存样本的完整 ASE MD 加速约为 1.78 倍。现有单核 BO AIMD 与 MACE Rust/XLA 的条件性每步比为 27.14，每 ps 比为 13.57。相同汇总下 CHGNet 与 M3GNet 的每 ps 比为 22.83 与 118.18。支持范围仍由 I/O 边界、阶段和 CPU 竞争限定。[重建的计时表](../results/runtime.csv)

条件性速度图同时列出每步和每物理 ps 的结果，误差线为观察区块的四分位范围。VASP 使用第 11–30 步每步时间，三势使用 2–30 ps 内的 500 步区块；后续续跑不会进入这一计时样本。图中倍数采用各自墙钟中位数的比值。[实测速度图](../results/performance/zig2_700K_runtime.svg)

```bash
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.summarize_runtime results /tmp/zig2-runtime.csv
PYTHONPATH=/tmp/umlip-torch-stack MPLBACKEND=Agg python3 -m scripts.plot_runtime \
  /tmp/zig2-runtime.csv /tmp/zig2-runtime.svg
```

```bash
python3 -m pip install --no-deps --only-binary=:all: --target /tmp/umlip-fastatomstruct \
  fastatomstruct==2.3.0 fastatomstruct-xla-cpu==2026.6.23
env FASTATOMSTRUCT_NO_TELEMETRY=1 PYTHONPATH=/tmp/umlip-fastatomstruct:/tmp/umlip-torch-stack \
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 \
  taskset -c 7 python3 -m scripts.compare_mace_backends \
  /tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model /tmp/mace-backend-recheck.json \
  data/qi_zig2_relaxed.cif data/reference/crysf_lgps_650K/first_frame.extxyz \
  data/beta_li3ps4_cells/beta_li3ps4_648K.extxyz
```

## 同核短程复测

已核对 VASP 6.5.1 本地 `src/main.F` 的计时范围。`LOOP+` 起于离子循环，包含离子积分、电子预测和 XDATCAR 写入，止于该离子步末。ASE 的块时间包含 MD 推进与 `Trajectory` 写入，排除模型加载与关停，以及每块之后的恢复状态保存。受控复测对三势使用上述 VASP 的 POSCAR、700 K、2 fs、10 fs 写出间隔和同一 Intel Xeon Gold 6430 的 CPU 5。每种势三个独立进程重复同一 30 步计时任务。重复使用同一个 ASE 速度种子；VASP 与 ASE 使用各自的 Nosé–Hoover 实现和速度初始化，且 VASP 的电子日志比 ASE 丰富。计时比较针对固定晶胞短程 BO/MLIP NVT 计算任务，模拟物理时间为 0.06 ps，预热后的对照段为 0.04 ps。

三势计时排在 CPU 5 的两条 CHGNet 正式生产之后。每个进程舍弃步 1–10，用步 11–30 的四个 5 步块。VASP 从同一批原始 `LOOP+` 日志用等宽窗口集计，各步均须电子收敛。脚本核对 MLIP 的输入哈希、步长、采样、温度、亲和性和区块，三次完整运行后才写入该势的比值。三势各三次复测全部完成。VASP PREC Normal，EDIFF 1E-5 eV。C7 通过。[运行队列](../scripts/run_priority_queue.sh) · [计时汇总](../scripts/summarize_runtime.py)

复算与绘图命令如下。VASP 仅一次进程，四个连续块反映运行内波动。三势的十二块来自每势三个进程。各进程启动时刻不同，邻核负载、频率与日志开销仍可能影响结果。无 GPU，速度比仅用于该平台短程任务。

```bash
export PYTHONPATH=/tmp/umlip-torch-stack MPLBACKEND=Agg
python3 -m scripts.summarize_runtime results /tmp/runtime-check.csv
python3 -m scripts.plot_runtime /tmp/runtime-check.csv /tmp/runtime-check.svg --matched
```
