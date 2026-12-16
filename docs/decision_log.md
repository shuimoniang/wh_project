# 决策记录

- 2026-12-14，复用官方 ASE calculators、ASE 积分和已有 MSD 库。SSE 的 LiIonML-master 只有数据库处理及 ML Notebook，Camgur 的参照为 NMR。优先使用当前环境的原版 M3GNet 并保留与 MatGL 的版本区别。
- 2026-12-14，路线 A 定义为 Dryad LGPS 700 K，路线 B 定义为 Qi Zig_2。后者已有可重建有序坐标和六个图点。两者各自计时、拟合及评价。
- 2026-12-14，优先争取相同 CPU 上的真实短 BO NVT 计时。Intel oneAPI 路径可解析现有 VASP 的动态链接库。使用许可、MPI 执行、赝势选择和实际 DFT 收敛仍须核查。

### 2026-12-15 20:31 快照的资源复核
运行 `python3 -m scripts.remaining_cost results/experiment_manifest.csv` 生成 results/remaining_cost.csv。按材料与模型分别使用平衡后生产块每步耗时中位数，乘未完成步数，合计 820.38 核时。8 核理想均分为 102.55 小时，未含重跑、延长和调度开销。β-Li3PS4 MACE 仅 28 块，估计约 421 核时，温度外推是主要不确定性。申请现有 8 核最多追加 120 小时，授权前维持原截止时间。

2026-12-15 GPU。CHGNet 默认按全机显存重选卡导致 invalid device ordinal，加载和计算器均禁用 check_cuda_mem。M3GNet 首次计算才建变量，移至求值后检查设备。默认 TF32 的 50 原子首帧能差绝对值 0.000100098 eV/atom 超标，关闭 TF32 后 0.000001221，力 RMSE 5.73e-7 eV/Å。固定关闭，保留两组结果和失败日志。未更改验收阈值。详见 results/gpu_probe 和 results/recheck。

2026-12-16 00:51 CST。按 GOAL §0.2 用 GPU 数乘物理占用小时核算，同卡重叠区间计一次。MACE、CHGNet 最长 8+9 卡时，同卡 700 K 延长与半步长只在原队列占用范围内重叠。β 续算实际 5310 s，前期独立试跑与计时 146 s。新增 MACE 600/800 K 两组各三种子 100 ps 延长限 4.75h，即使原两主队列提前结束，额外同卡进程也在原预留截止时间以内。总物理上限 23.266 h，另余 0.734 h 覆盖短时检查、启动与结束偏差。拒绝按延长结果选择性替换。
