# β-Li₃PS₄ 598 K 同种子三势比较

[CHGNet](../results/recheck/queue47/evidence/beta_li3ps4_598K_chgnet_1729/diagnostics.json) 和 [M3GNet](../results/recheck/queue47/evidence/beta_li3ps4_598K_m3gnet_1729/diagnostics.json) 的种子 1729 均通过输运数值检查。框架相干度中位数分别为 0.070 和 0.049，各自十个时段均低于 0.35。P–S 第一峰均为 2.075 Å，无持续换邻，但相对初始构型的四面体转角中位数分别为 123.5° 和 130.5°。这两条轨迹均保留为结构风险，不发布 D。

[CHGNet 分段记录](../results/recheck/beta598/chgnet_windows_1729.csv)和[M3GNet 分段记录](../results/recheck/beta598/m3gnet_windows_1729.csv)均按 10 ps 时段检查。相同种子的 [MACE](beta598.md) 无结构告警，但长程位移不足。因此 1729 仅用于结构诊断，不能按其候选扩散系数给三势排名。

## 骨架与离子运动

[同种子核对](../results/recheck/beta598/matched_motion.csv)在每个温度分别核验三势的初始晶胞、元素、位置与动量相同。对 100 ps 生产段按 1 ps 间隔取 91 个时间原点，计算 10 ps 净位移并减去非锂原子质量加权平均位移。与使用全部 10 fs 时间原点的主分析会有小幅差异。图中使用对数纵轴，包含未通过的轨迹。

![同温同种子三种元素位移](../results/recheck/beta598/matched_motion.svg)

## 几何对照

[每 1 ps 一帧重建硫子晶格](../results/recheck/beta598/geometry598.csv)，核对各个 P 的四个 S 身份。使用初始硫子晶格最强的八个倒格矢归一化，报告 100 帧的中位数。此处仅统计硫，不能将其与整个骨架的告警阈值直接比较。

|模型|观测|只移动 P 中心|只改变相对 P 的键向量|保留中心和刚体转动|
|---|---:|---:|---:|---:|
|MACE|0.643|0.816|0.739|0.672|
|CHGNet|0.086|0.089|0.074|0.084|
|M3GNet|0.057|0.090|0.069|0.056|

只移动 P 中心时保留初始 P–S 向量，只改变键向量时固定初始 P 中心。刚体重建则用当前中心和最佳拟合转动作用于初始四面体。去掉四面体内部形变后，CHGNet 和 M3GNet 的低有序度仍存在。单独改变中心位置或键向量也均能产生较低的相干度，因此无法把失序单独归因于转动。三个几何对照不能相加，也无法确定锂迁移与骨架运动的因果顺序。

## 第 60 批 M3GNet 重复

[2718 全程诊断](../results/recheck/queue47/evidence/beta_li3ps4_598K_m3gnet_2718/diagnostics.json)显示输运数值检查通过，框架相干度中位数仅 0.045，P–S 第一峰 2.075 Å，近邻集合保留率 100%。与 1729 合计[二十个 10 ps 时段](../results/recheck/beta598/m3gnet_windows_1729_2718.csv)的相干度中位数均低于 0.35，范围约 0.041–0.058。两条均保留结构告警，不参与 D 误差与活化能计算。分析环境用 `python -m scripts.beta_windows --temperature 598 --model m3gnet 1729 2718` 生成该表和图。

## CHGNet 2718

[全程检查](../results/recheck/queue47/evidence/beta_li3ps4_598K_chgnet_2718/diagnostics.json)数值通过，但相干度中位数 0.069。[两条的 20 个时段](../results/recheck/beta598/chgnet_windows_1729_2718.csv)全部有结构告警。逐皮秒平均近邻保留率 98.94%，却有一个 P 中心在末段持续变化。[10 fs 近邻记录](../results/recheck/post67/598-shell.csv)中索引 45 的 P 自 101.55 ps 至 110 ps 持续偏离初始四硫集合，其间出现 17 种集合。8.45 ps 是偏离初态的跨度，不能视为同一新配位的寿命。保留风险，不发布 D。用 `python -m scripts.shell_events results/gpu_runs/beta_li3ps4_598K_chgnet_2718` 重建。

## M3GNet 第三个种子 3141

[3141 全程检查](../results/recheck/queue47/evidence/beta_li3ps4_598K_m3gnet_3141/diagnostics.json)数值通过，框架相干度中位数 0.048，逐皮秒四硫近邻保留率 100%，P–S 第一峰 2.075 Å。三个种子[合计 30 个 10 ps 时段](../results/recheck/beta598/m3gnet_windows_1729_2718_3141.csv)均低于 0.35。三条轨迹均保留结构告警，不参与 D 和 Ea 成组比较。分段图表由 `python -m scripts.beta_windows --temperature 598 --model m3gnet 1729 2718 3141` 生成。

## CHGNet 第三个种子 3141

[全程检查](../results/recheck/queue47/evidence/beta_li3ps4_598K_chgnet_3141/diagnostics.json)数值通过，框架相干度中位数 0.073，P–S 第一峰 2.075 Å。三个种子[共 30 个时段](../results/recheck/beta598/chgnet_windows_1729_2718_3141.csv)均触发结构告警，不发布 D。
