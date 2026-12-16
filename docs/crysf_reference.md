# 650 K LGPS 原始 AIMD 对照

来自 Cortés Páez、Rincon Bonilla 和 Akhmatskaya 发表的 VASP AIMD。论文 Methods 记录 50 原子晶胞、PBE、520 eV、650 K Nosé–Hoover NVT、1.5 fs 积分步。官方示例 notebook 记录 15 fs 帧间隔。用于 650 K 新增原始轨迹对照。Dryad 700 K 与 Qi Zig_2 为独立样本，保留它们各自的条件和证据局限。[原论文](https://doi.org/10.1038/s41524-025-01861-6) · [CrySF 官方示例](https://gitlab.bcamath.org/hacortes/crysf/-/tree/6031f4ae6f40b34bed382e43d2d79babc15653e2/examples/exampleVASP)

## 连续段与数据完整性

原始 XDATCAR 有 13,979 帧，先记录 210–6660 步（646 帧），帧计数重置为 10 后记录至 133330 步（13,333 帧）。无法由已发表元数据证明两段连贯，选取独立且符合文中约 200 ps 的第二段。段长按首末坐标差为 199.98 ps。晶胞是 8.806095×8.806095×12.702451 Å³，Li₂₀Ge₂P₄S₂₄，三方向周期性；首帧作为三势 650 K 对照的共同起点。原始坐标按 PBC 最小镜像展开后对骨架质心校正。

| 文件 | SHA-256 |
|---|---|
| 原始 XDATCAR | `a13745678bc071a3ecfc25e9127f33182db468ddf32a562dbb9e4ad084f782ea` |
| 连续段 XDATCAR | `06e99d4454aa2a8641982f6de20bc2bfad9232f62f3ec78416283f814384b7e8` |
| 首帧 extxyz | `b2915a6ce04cbfd4654a4db2f66904a150f6db1e3e5567c95bf47d72a999b4c2` |

## 原始 AIMD 分析

全长轨迹的 20.01–49.995 ps 延迟窗，三维示踪 D 为 1.4743×10⁻⁵ cm²/s，MSD 局部对数斜率 1.007。邻窗得到 1.3956×10⁻⁵ 与 1.5757×10⁻⁵ cm²/s。同主窗的 (D_c) 为 3.3538×10⁻⁵、(D_{⊥ c}) 为 5.3452×10⁻⁶ cm²/s，方向比约 6.27。

按三段互不重叠的约 66.7 ps 轨迹，使用相同的 10–20 ps 延迟窗，三段 D 分别为 2.164×10⁻⁵、8.968×10⁻⁶、1.522×10⁻⁵ cm²/s。局部对数斜率分别为 1.190、0.748、0.940。第二段低于预先诊断阈值，分段幅度超出 ±30%，故参考有明确的时间块离散度。全段拟合为点估计，不应赋予狭窄置信区间，也不能将重叠时间起点当作独立重复。

在相同三块和相同延迟内，沿 c 对横向的维数归一化斜率比分别为 6.81、4.04 和 4.63。三块均显示沿 c 运动更快。第一块的 c 向局部对数斜率为 1.227，第二块两个方向均低于 0.8，只有第三块两个方向都在 0.8–1.2 内。因此长段方向趋势可复核，分块比值的范围用于描述时间敏感性。[方向块数据](../results/reference/crysf_lgps_650K/directional_diffusion_blocks.csv)

```bash
python3 scripts/extract_xdatcar_segment.py data/reference/crysf_lgps_650K/XDATCAR.original \
  /tmp/crysf-650K-XDATCAR --segment 1 --expected-step-gap 10
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.analyze_transport \
  data/reference/crysf_lgps_650K/XDATCAR /tmp/crysf-650K-msd --frame-dt-fs 15 --coordinates wrapped
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.check_diffusion_blocks \
  data/reference/crysf_lgps_650K/XDATCAR /tmp/crysf-650K-blocks.csv --frame-dt-fs 15 \
  --coordinates wrapped --lag-low-ps 10 --lag-high-ps 20
```

归档结果在 `results/reference/crysf_lgps_650K/`。与三势同晶胞对照时，截取共同采样时长，拟合相同的物理延迟窗，同时保存全参考长度结果。

## 同构型短窗对照

三势均从同一帧初始化，并和 AIMD 各取 3.99 ps，共同间隔 30 fs。1.20 ps 延迟处的 Li MSD（Å²）为 AIMD 1.517、MACE-MP-0 2.813、CHGNet 3.677、M3GNet 8.502。骨架 MSD 分别为 0.204、0.247、0.500、1.122 Å²。此窗口用于横向比较早期位移。更长时间结果及正常扩散判据见本节后文。[三势同窗图](../results/pilot/figures/crysf_lgps_650K_three_models_matched_3p99ps.svg)

同一短窗也比较了逐离子位移模长。各势舍弃前 2 ps 后与 AIMD 共用 30 fs 采样间隔，所有位移校正骨架质量加权质心。每条轨迹有 20 个 Li、94 个重叠时间起点。末列对每条轨迹分别剔除 MSD 最高的 5 个 Li，再平均其余 15 个 Li 的 MSD。

| 650 K 轨迹 | 1.20 ps 位移中位数（Å） | 位移至少 3 Å 的比例 | 剔除最高 5 个 Li 后的 MSD（Å²） |
|---|---:|---:|---:|
| AIMD | 0.804 | 2.1% | 0.881 |
| MACE-MP-0 | 1.006 | 9.1% | 1.924 |
| CHGNet | 1.362 | 12.7% | 2.894 |
| M3GNet 1729 | 2.200 | 32.7% | 5.785 |
| M3GNet 2718 | 2.132 | 32.7% | 5.816 |

M3GNet 的两种初速度均提高了位移分布中位数。剔除各自 MSD 最高的四分之一 Li 后，其 MSD 仍约为同样剔除规则下 AIMD 的 6.6 倍。短窗中过大的位移覆盖多个离子。此处 3 Å 仅作位移分布的固定阈值，跃迁仍按下文的位点驻留判据识别。重叠起点用于描述分布，相关性限制其推断范围。[位移分布图](../results/pilot/figures/crysf_lgps_650K_displacement_distribution.svg) · [可复核数据](../results/pilot/crysf_lgps_650K_displacements/summary.csv)

```bash
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.match_aimd \
  data/reference/crysf_lgps_650K/XDATCAR results/pilot/crysf_lgps_650K_m3gnet_2718 \
  /tmp/crysf-m3gnet-2718-displacements --aimd-frame-fs 15 --aimd-temperature-k 650 \
  --model-skip-fs 2000 --duration-fs 3990 --lag-low-ps 0.6 --lag-high-ps 1.25 \
  --displacement-lag-fs 1200
```

延长到同样的 4.98 ps 窗口后，1.5 ps 延迟处 CHGNet 的 Li MSD 为 4.312 Å²、骨架 MSD 为 0.461 Å²。相同延迟的 AIMD 为 2.135 和 0.231 Å²，M3GNet 为 10.432 和 1.400 Å²。相对差异在此延迟仍存在，属于单种子短时证据。

M3GNet 和 AIMD 的初始元素次序、周期边界、晶胞和坐标经过逐项校验（允许整数晶格平移），对齐到共同的 30 fs 帧间隔。AIMD 从该连续段首帧取样，M3GNet 舍弃 2 ps。截取同长 9.99 ps 后，在相同 1.02–2.49 ps 延迟窗，AIMD 和 M3GNet 的 Li MSD 斜率分别为 0.732 和 7.327 Å²/ps。AIMD 的 log–log 斜率仅 0.575，短窗超出正常扩散判据。1.5 ps 延迟处 Li MSD 分别为 2.02 和 10.17 Å²，骨架质心校正后的骨架 MSD 分别为 0.208 和 2.137 Å²。[同窗 MSD 图](../results/pilot/figures/crysf_lgps_650K_m3gnet_matched_9p99ps.svg)

CHGNet 采用同一 9.99 ps 对照窗，1.5 ps 延迟处 Li MSD 为 5.177 Å²，骨架 MSD 为 0.506 Å²，两项均介于 AIMD 和 M3GNet 之间。1.02–2.49 ps 延迟内，CHGNet 总 Li MSD 线性斜率为 2.794 Å²/ps，沿 c 方向的局部对数斜率为 0.574。该方向未达到正常扩散判据。CHGNet 的 1000 个 10 fs 帧均保留初始 P/Ge 四个最近 S 身份。以 0.3 ps 间隔取 34 帧，AIMD 和 CHGNet 的 Ge–S RDF 主峰均为 2.225 Å，Li–S 主峰分别为 2.425 和 2.375 Å，差异等于一个分箱。CHGNet 的 0.8 Å 位点归属率为 37.3%，同长度 AIMD 窗为 46.6%。图中两势共用同一参考轨迹段，经逐列检查确认参考 MSD 一致。[三条同窗曲线](../results/pilot/figures/crysf_lgps_650K_chgnet_m3gnet_matched_9p99ps.svg) · [CHGNet 结构数据](../results/pilot/crysf_lgps_650K_chgnet_1729_matched_9p99ps/)

将观察窗延长至 19.98 ps，M3GNet 在 10.02 ps 后取样，AIMD 仍取连续段开头。2.01–4.98 ps 延迟窗内，AIMD 与 M3GNet 的 Li MSD 线性斜率分别为 0.747 与 5.419 Å²/ps。对应的 c 轴与横向候选斜率经维数归一化后的比值为 3.04 与 0.84。AIMD 的三维局部对数斜率为 0.793，低于 0.8 阈值，且 M3GNet 后段存在骨架失序。该同窗比较反映位移与方向差异，D 与方向系数仍以长时质控为准。[19.98 ps 同窗 MSD](../results/pilot/figures/crysf_lgps_650K_m3gnet_matched_19p98ps.svg)

为检查首个 AIMD 窗口的选择是否左右比较，将全段拆成九个互不重叠的 19.98 ps 窗，帧间隔统一为 30 fs，并舍弃不足整窗的尾部。沿用 2.01–4.98 ps 延迟，各 AIMD 窗的总 Li MSD 斜率为 0.213–1.676 Å²/ps，方向斜率比为 2.21–10.42。M3GNet 种子 1729 同样时长的对应值为 5.419 Å²/ps 和 0.84，在这两个指标上均落在所观测 AIMD 范围之外。仅三个 AIMD 窗的三维局部对数斜率处于 0.8–1.2，且这九窗均来自同一条轨迹。观察范围用于比较短窗位移，无法给出独立重复的置信区间。两个 M3GNet 种子的 10–20 ps 各拆三块，0.5–1.0 ps 延迟内得到的方向斜率比均不超过 0.99，两个种子都未通过块诊断。[九窗方向图](../results/pilot/figures/crysf_lgps_650K_directional_windows.svg) · [逐窗数据](../results/pilot/crysf_lgps_650K_m3gnet_1729_reference_windows/reference_windows.csv)

```bash
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.match_aimd \
  data/reference/crysf_lgps_650K/XDATCAR results/pilot/crysf_lgps_650K_m3gnet_1729 \
  /tmp/crysf-m3gnet-reference-windows --aimd-frame-fs 15 --aimd-temperature-k 650 \
  --model-skip-fs 10020 --duration-fs 19980 --lag-low-ps 2 --lag-high-ps 5 --reference-windows
PYTHONPATH=/tmp/umlip-torch-stack MPLBACKEND=Agg python3 -m scripts.plot_reference_windows \
  /tmp/crysf-m3gnet-reference-windows /tmp/crysf-m3gnet-reference-windows.svg --model 'M3GNet 1729'
```

以同一首帧的最近四个 S 为几何壳，AIMD 的 667 个短窗帧中 P 和 Ge 的四邻身份均保留。M3GNet 的已采样段中，Ge 的近邻变化从总时间 6.52 ps 持续至 11.99 ps 区段末，P 的变化从 9.83 ps 持续至区段末。两条轨迹的 Li–S 和 Ge–S RDF 主峰位置在 0.05 Å 分箱下相近。近邻身份保持率揭示了仅比较峰位容易遗漏的差别。两段各 4.5 ps 的窗口对照显示，在持续 Ge 换位前（2–6.5 ps）和换位后（10–14.5 ps），M3GNet 在 1.5 ps 延迟的 Li MSD 分别为 10.52 和 9.76 Å²，同一 AIMD 对照短窗为 1.84 Å²。较大 Li 位移已出现在持续换位之前，输运偏差和骨架变化的因果关系仍需独立轨迹。

对相同初始构型，取首帧非 Li 骨架强度最大的八个独立整数倒格矢（各指标绝对值 ≤4，合并 ±hkl）。记录不含原子散射因子的相干强度和，并归一化到各自首帧。两条轨迹均每 0.3 ps 采样，从初始构型至 9.9 ps，在末三分之一时段中位强度分别为 **0.858（AIMD）和 0.177（M3GNet）**。该量对整体平移不敏感，表明原初骨架有序度在这个 M3GNet 种子中下降。它不能判定转变后晶相。Zig_2 的另一构型也观察到以下探索性差异：M3GNet 首 15 ps 的相干强度在最后三分之一的中位数为 0.215（700 K）和 0.077（900 K）。这些种子各自的原始曲线和倒格矢在 `results/pilot/*order*/`。

延长与独立种子检查。650 K CrySF 构型中，M3GNet 去掉前 10 ps 后，相干强度中位数为 0.118（种子 1729，20 ps 观察）与 0.142（种子 2718，10 ps 观察）。900 K Zig_2 用同一个种子减半积分步长，截取 0.5 fs 轨迹第 10–15 ps 后中位数为 0.076，1 fs 轨迹第 10–30 ps 中位数为 0.082。骨架失序证据已在独立初速度或半步长测试中出现，结果仍依赖具体温度与构型，候选 D 不能当作稳定初始晶相的扩散。

```bash
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.match_aimd \
  data/reference/crysf_lgps_650K/XDATCAR results/pilot/crysf_lgps_650K_m3gnet_1729 \
  /tmp/crysf-m3gnet-9p99ps --aimd-frame-fs 15 --aimd-temperature-k 650 \
  --model-skip-fs 2000 --duration-fs 9990 --lag-low-ps 1 --lag-high-ps 2.5
```

采用 `data/reference/crysf_lgps_650K/first_frame.extxyz` 作为运行入口，执行 `python3 -m scripts.run_pilot` 并指定 `--temperature 650 --seed 1729`。MACE 和 CHGNet 分别使用 CPU 0 和 6，先跑 6000 步。M3GNet 使用 CPU 4，跑 30000 步。模型检查点、安装和环境见 [短测复现](smoke_reproduction.md) 与 [续跑说明](pilot_reproduction.md)。本配置保持共同晶胞与初始坐标，速度使用同一 Maxwell–Boltzmann 种子重新初始化。

## Li 位点与持续跃迁

采用 CrySF 作者从 AIMD 密度得到的 24 个 Li 位点，保留原始笛卡尔坐标与标签。本地 `SitesMap.dat` 的 SHA-256 为 `dbf0ef98752ccdbe7ac5e58688644dd2234650db389fd6af2cd0da6203579823`。轨迹统一采样到 30 fs，经骨架质心校正后分配到周期最近位点。默认捕获半径为 0.8 Å，跃迁前后各需至少 150 fs 的可观察驻留，两次驻留间的未归属时间最多 300 fs。事件表保留晶格像偏移，以区分跨边界到达同编号位点的事件。[作者位点文件](https://gitlab.bcamath.org/hacortes/crysf/-/blob/6031f4ae6f40b34bed382e43d2d79babc15653e2/examples/exampleVASP/SitesMap.dat)

| 650 K 轨迹 | 分析时长（ps） | Li 坐标位点归属率 | 持续跃迁数 | 以 c 轴位移为主的次数 |
|---|---:|---:|---:|---:|
| AIMD | 3.99 | 46.0% | 1 | 1 |
| MACE-MP-0 | 3.99 | 44.2% | 0 | 0 |
| CHGNet | 3.99 | 39.8% | 0 | 0 |
| M3GNet | 3.99 | 19.6% | 1 | 0 |
| AIMD | 9.99 | 46.6% | 2 | 2 |
| M3GNet 1729，舍弃前 10 ps | 9.99 | 6.9% | 0 | 0 |
| M3GNet 2718，舍弃前 10 ps | 9.99 | 15.7% | 0 | 0 |
| AIMD | 199.98 | 48.8% | 12 | 9 |

捕获半径与最短驻留时间改为 0.7 Å／180 fs 或 1.0 Å／120 fs 后，M3GNet 的位点归属率仍低，且两个后段种子均低于 AIMD。全段 AIMD 的计数在三组阈值下分别为 2、12 和 142，其中 c 轴为主的次数为 2、9 和 90。事件计数依赖阈值。位点图取自 AIMD 本身，归属率衡量与该参考位点的相容程度。两个 M3GNet 后段种子同时表现出较低的参考位点归属率和骨架有序度，尚无法识别改变后的晶相及其跃迁网络。[归属率与灵敏度图](../results/pilot/figures/crysf_lgps_650K_site_coverage.svg) · [逐轨迹结果](../results/pilot/site_hops_650K/)

```bash
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.site_hops \
  data/reference/crysf_lgps_650K/XDATCAR data/reference/crysf_lgps_650K/SitesMap.dat \
  /tmp/crysf-site-full --map-structure data/reference/crysf_lgps_650K/first_frame.extxyz \
  --frame-fs 15 --coordinates wrapped --duration-fs 199980
```

### 650 K 双势 19.98 ps 同窗复查

复用上文 M3GNet 的 --reference-windows 参数，对 CHGNet 的 30 ps 轨迹取最后 19.98 ps。两个输出的 reference_windows.csv 经 cmp 完全一致。保持 30 fs 间隔，三个延迟窗均不超过观察长度的三分之一。短窗统计仅用于灵敏度分析。

```bash
export PYTHONPATH=/tmp/umlip-torch-stack MPLBACKEND=Agg
out=results/pilot/crysf_lgps_650K_chgnet_1729_reference_windows
python3 -m scripts.match_aimd data/reference/crysf_lgps_650K/XDATCAR results/pilot/crysf_lgps_650K_chgnet_1729 "$out" --aimd-frame-fs 15 --aimd-temperature-k 650 --model-skip-fs 10020 --duration-fs 19980 --lag-low-ps 2 --lag-high-ps 5 --reference-windows
python3 -m scripts.plot_matched_msd "$out" results/pilot/figures/paired_19p98ps.svg --model CHGNet --extra-model M3GNet results/pilot/crysf_lgps_650K_m3gnet_1729_reference_windows
python3 -m scripts.matched_lag_review
```

从头复算时使用空输出目录，已保存两套 matched_msd.csv 时可直接运行末行。
