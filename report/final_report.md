# 固态电解质锂离子扩散的通用势基准（研究记录，进行中）

## 摘要

本项目比较原始预训练 MACE-MP-0 medium、CHGNet 的 0.3.0 权重（软件包 0.3.8）与 M3GNet MP-2021.2.8-EFS 对 LGPS 和 β-Li₃PS₄ 锂示踪扩散的表现。已完成三势的 650 K 同构型原始 AIMD 短窗评价。M3GNet 的 Li 位移和骨架运动均比 AIMD 大，其骨架有序度降低在两个独立初速度种子中出现。正式多温度轨迹正在计算，当前结果主要支持研究方法与结构适用性判断。

## 材料、模型与资料来源

- LGPS 的轨迹级参考来自 CrySF 650 K、50 原子 VASP PBE NVT 轨迹。依据保存帧编号在重置处拆分后，连续生产段有 13,333 帧，跨度 199.98 ps。使用同一首帧和晶胞开展三势 MD；模型初速度从各自种子的 Maxwell–Boltzmann 分布生成。[论文](https://doi.org/10.1038/s41524-025-01861-6) · [提取与校验](../docs/crysf_reference.md)
- 多温度 LGPS 采用 Qi Zig_2 的公开弛豫构型和图中 AIMD (D(T))（B 级），独立于 CrySF 数据。β-Li₃PS₄ 依据 Homma 占位及 Žguns–Yildiz 提供的温度依赖参考晶胞重建 128 原子模型。沿用文献零应变示踪扩散记录。原始平衡坐标以及 Dryad 700 K 轨迹尚缺。[参考登记](../data/reference_manifest.csv) · [Zig_2](https://doi.org/10.3390/ma17081810) · [β-Li₃PS₄](https://doi.org/10.1103/PRXEnergy.1.023003)
- 三势直接载入公开权重。MACE 是等变多体消息传递模型，CHGNet 包含训练于磁矩信息的电荷相关节点表示，M3GNet 使用显式三体图相互作用。训练集与训练重叠风险见研究综述。MACE 的 Rust/XLA 加速使用同一官方权重，已在本项目的 50 和 128 原子结构上核对能量、力和应力。[模型与代码核查](../docs/research_review.md) · [权重与环境](../docs/smoke_reproduction.md)

三套代表性输入晶胞的投影采用相同旋转方向，各面板独立缩放。图直接读取本次 MD 输入坐标，图中虚线为周期晶胞轮廓。[晶胞投影](../results/reference/benchmark_input_cells.svg) · [ASE 绘图脚本](../scripts/plot_benchmark_structures.py)

```mermaid
flowchart LR
    A[650 K CrySF 原始轨迹] --> B[同构型和同长度 MSD、骨架与 Li 位点]
    C[CrySF 首帧] --> D[三个预训练势与 ASE NVT]
    D --> B
    E[Zig_2 与 β-Li₃PS₄ 确定占位晶胞] --> F[固定晶胞生产与独立种子]
    F --> G[正常扩散、时间块与结构审核]
    G --> H[通过审核的模型 D 和 Ea]
    I[各构型文献 AIMD 温度点] --> J[共同温区精度对照]
    H --> J
    K[同晶胞短程 VASP BO NVT] --> L[每步和每物理 ps 的计时]
    D --> L
```

## 扩散与参考比较

650 K CrySF 原始 AIMD 全段，在 20.01–49.995 ps 延迟窗的示踪 D 点估计为 1.4743×10⁻⁵ cm²/s。沿 (c) 轴的方向 D 约为垂直方向的 6.27 倍。三段非重叠时间块的斜率和 D 有显著变化，参考不确定性须随比较报告。

在九个互不重叠的 19.98 ps AIMD 窗中，M3GNet 后段同长度窗的总 Li MSD 斜率仍高于观测到的所有参考窗。参考窗的 c 向对横向的维数归一化斜率比为 2.21–10.42，M3GNet 为 0.84。两种差异均对 AIMD 起始窗的选择稳健，短窗统计和骨架失序使长时同相 D 仍需验证。[逐窗方向比较](../results/pilot/figures/crysf_lgps_650K_directional_windows.svg)

同构型、等长 3.99 ps 的短窗内，1.20 ps 延迟处 AIMD、MACE、CHGNet、M3GNet 的 Li MSD 分别为 1.517、2.813、3.677、8.502 Å²。对应骨架 MSD 为 0.204、0.247、0.500、1.122 Å²。AIMD 短窗的局部对数斜率偏离正常扩散范围，故现阶段采用全段 AIMD 点估计与同窗 MSD 诊断，并等待各势长时扩散检验。[三势同窗图](../results/pilot/figures/crysf_lgps_650K_three_models_matched_3p99ps.svg)

同窗逐离子分布显示，AIMD 的位移中位数为 0.804 Å，M3GNet 两个种子为 2.200 和 2.132 Å。分别剔除各轨迹中 MSD 最高的五个 Li 后，M3GNet 其余 15 个 Li 的平均 MSD 仍约为 AIMD 的 6.6 倍。短窗差异覆盖多个离子，对剔除大位移离子的处理稳健。[逐离子分布](../results/pilot/figures/crysf_lgps_650K_displacement_distribution.svg)

文献数字化与重算的参考 Ea 为 Zig_2 0.1695 ± 0.0088 eV（500–900 K）、β-Li₃PS₄ 0.4932 ± 0.0187 eV（498–648 K），误差为拟合斜率标准误。模型 Ea 要使用各模型均通过验证的共同温度点；生产质控和独立种子尚待结果。[参考曲线](../results/reference/arrhenius/published_arrhenius.svg) · [当前生产表](../results/production_tables/diffusion_results.csv)

β-Li₃PS₄ 文献的零应变 AIMD 轨迹长度为 420–1260 ps，示踪 D 由 Green–Kubo 积分得到。本研究的生产轨迹目标为 100 ps，采用骨架校正 Einstein MSD。参考图保留重复极值与原文分块误差的外包络，比较时同时报告估计方法与采样长度。约 500 K 的参考中，8d 位点驻留时间接近 80 ps，低温长时扩散对采样尤其敏感。[参考数据与方法核查](../docs/research_review.md#进一步核查)

## 结构与效率

650 K 的长窗对照中，M3GNet 的 P/Ge–S 近邻身份可改变，而短窗部分 RDF 主峰位置相近。归一化骨架相干强度在两个独立 M3GNet 轨迹的后段中位数约为 0.12–0.14。这为高位移包含结构改变的解释提供依据。650 K 试跑也显示较高 Li MSD 在持续 Ge 近邻换位之前已经出现，二者的因果机制仍待确认。[结构分析](../docs/crysf_reference.md)

在 650 K 同构型 3.99 ps 中，以 0.8 Å 将 Li 坐标匹配至公开 AIMD 位点，AIMD、MACE、CHGNet、M3GNet 的归属率分别为 46.0%、44.2%、39.8% 和 19.6%。M3GNet 两个种子在各自舍弃前 10 ps 后降至 6.9% 和 15.7%，对半径扰动的结论一致。AIMD 全段持续跃迁数随半径与驻留阈值改变而大幅波动，当前样本支持参考位点相容性和方向性诊断。[位点与跃迁分析](../docs/crysf_reference.md#li-位点与持续跃迁) · [归属率图](../results/pilot/figures/crysf_lgps_650K_site_coverage.svg)

β-Li₃PS₄ 648 K 的单种子 1 ps 试跑中，三势均保持初始 P–S 四邻。MACE、CHGNet 和 M3GNet 在 0.5–1 ps 的 PS₄ 转角中位数分别为 10.0°、14.3°、32.9°，硫子晶格相干强度中位数分别为 0.620、0.356、0.085。M3GNet 同时有较大的四面体内角扰动。长时相稳定性以及这些短时结构运动与锂输运的关系均待检验。[β 相逐帧结构诊断](../docs/pilot_reproduction.md)

Zig_2 700 K 的 10–30 ps 段中，两个 M3GNet 种子的 PS₄ 中位转角为 117.1° 和 59.5°，对应 CHGNet 为 44.5°、MACE 为 10.6°。同温下 M3GNet 较大的角度变化在两个种子中出现，幅度随种子变化。600 K 的 M3GNet 中，较大的定向运动也出现在四邻身份保持的窗口。这些结果将局部结构动态与壳层身份保持分开量化，锂扩散与四面体转动之间的因果联系仍需独立验证。[时间序列](../results/pilot/figures/qi_zig2_700K_tetrahedral_motion.svg) · [计数与角度](../docs/gate_log.md)

已实测相同 50 原子 Zig_2 晶胞的单核 VASP BO NVT，30 个离子步的 SCF 均收敛，末 20 步中位耗时为 9.695 s/步（2 fs 步长，4847.7 s/ps）。模型运行另存 ASE NVT 分块实测时间并换算到每物理 ps。相同原子数和 CPU 分配下的条件化比值，以及预热、I/O 边界与并发的差别见计时表。MACE 后端加速静态求值基准单列。[计时](../docs/timing_protocol.md) · [实测数据](../results/runtime.csv) · [每步与每 ps 速度图](../results/performance/zig2_700K_runtime.svg)

## 当前结论的适用范围

现阶段有证据支持 650 K 同构型早期位移和骨架稳定性差异。正式稳定相 D(T)、模型 Ea、误差与可推广性结论需要等多温度独立重复、块诊断和匹配参考一起复核。有限 50 原子晶胞、时窗差别、非等价占位、训练重叠不明以及本地 CPU 预算均限制推论。逐条验收和人工复现任务分别维护于 [验收记录](final_acceptance.md) 与 [四人交接](team_handoff.md)。
