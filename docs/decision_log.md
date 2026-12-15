# 决策记录

- 2026-12-14，复用官方 ASE calculators、ASE 积分和已有 MSD 库。SSE 的 LiIonML-master 只有数据库处理及 ML Notebook，Camgur 的参照为 NMR。优先使用当前环境的原版 M3GNet 并保留与 MatGL 的版本区别。
- 2026-12-14，路线 A 定义为 Dryad LGPS 700 K，路线 B 定义为 Qi Zig_2。后者已有可重建有序坐标和六个图点。两者各自计时、拟合及评价。
- 2026-12-14，优先争取相同 CPU 上的真实短 BO NVT 计时。Intel oneAPI 路径可解析现有 VASP 的动态链接库。使用许可、MPI 执行、赝势选择和实际 DFT 收敛仍须核查。
