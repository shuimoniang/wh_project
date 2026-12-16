# β-Li₃PS₄ 在 548 K 的首条 MACE 轨迹

种子 1729 完成 10 ps 平衡和 100 ps 生产。平均温度 549.68 K，框架相干度中位数 0.622，十个生产窗均高于 0.35。P–S 第一峰为 2.075 Å，未检出持续换邻，1 ps 采样的硫壳层保留率为 100%。[离子与结构诊断](../results/recheck/beta548/1729/diagnostics.json)显示 20 ps 的锂 MSD 均值 28.09 Å²，中位数 24.86 Å²，贡献最高的五个离子占 23.1%。[分窗局部运动](../results/recheck/beta548/local_1729.csv)的转角与邻近锂位移秩相关中位数为 −0.016。

![十个时段的框架与锂运动](../results/recheck/beta548/windows_1729.svg)

[质控记录](../results/beta_lower_qc/beta_li3ps4_548K_mace_1729/production_qc.json)中三个分块的总 MSD 指数为 0.819、0.900、0.907，总扩散系数均在分块中位数的 30% 范围内。首块沿 c 轴的指数仅 0.700，不对方向分量作收敛判断。结构与总输运按预定判据通过，单种子 D 为 2.373×10⁻⁵ cm²/s。

预定十段中恰有两段达到长程位移门槛。[将起点平移并统一取九段](../results/recheck/beta548/offsets_1729.csv)时，1000 个高度相关的起点中仅 398 个能达到两段，达标段数中位数为 1。相同种子的 [598 K](beta598.md) 在预定分段未通过，平移后却有 847 个起点达到两段。保留两者原判定，不能据此断言低温下扩散更强。等待独立种子后再比较温度趋势。

## 第 50 批第二个 MACE 种子

[2718 的结构与位移诊断](../results/recheck/queue47/evidence/beta_li3ps4_548K_mace_2718/diagnostics.json)给出框架相干度 0.634，平均温度 549.01 K，逐皮秒检查的 P–S 近邻保持率为 100%，无持续换邻。20 ps 锂 MSD 为 23.98 Å²。两个种子在十个区间内均未触发结构告警。

![548 K 两条轨迹的结构与短时运动](../results/recheck/beta548/windows_1729_2718.svg)

[分块检查](../results/beta_lower_qc/beta_li3ps4_548K_mace_2718/production_qc.json)中三个总 MSD 指数为 0.805、0.810、0.884，均在容差内。首块 D 低于三块中位数 31.58%，超过预设 30%。各时段达到 5 Å 的锂离子数依次为 4、3、4、7、7、12、9、9、4、5，只有一段达到 12 个离子。[移动起点扫描](../results/recheck/queue47/evidence/beta_li3ps4_548K_mace_2718/offsets.csv)中有 140/1000 个起点达标。保留两项未通过记录，2718 不发布 D。等待第三种子完成后评估整组延长。

零应变参考取表 S3 三条 600、780、626 ps AIMD 的 Green–Kubo 示踪系数，分别为 0.0342、0.0258、0.0263 Å²/ps，算术平均为 2.877×10⁻⁶ cm²/s。模型采用 100 ps 生产段的 MSD 斜率，方法和时长均不同。晶胞边长核对为 13.086、16.769、12.660 Å。只有一个合格种子，暂不计算成组误差。

## 第 58 批整组复核

[3141 的逐离子和结构检查](../results/recheck/queue47/evidence/beta_li3ps4_548K_mace_3141/diagnostics.json)显示框架相干度 0.629，平均温度 546.50 K，十段均无结构告警。第三块指数 0.79783 低于 0.8，长程位移仅一段达标。[平移起点](../results/recheck/queue47/evidence/beta_li3ps4_548K_mace_3141/offsets.csv)后，1000 个起点无一达到两段。保留两项未通过判据。

![三条轨迹的分窗对照](../results/recheck/beta548/windows_1729_2718_3141.svg)

按全部正候选值检查种子离散程度。1729、2718、3141 的候选值分别为 2.373、2.106、1.510 × 10⁻⁵ cm²/s，极差比 1.572 超过 1.5。1729 仍通过轨迹内部检查，但其发布状态现为待延长。旧批次记录保留。三个种子的结构均通过，按预设规则将整个条件的生产期统一延长一次至 200 ps。

## 第 61 批 CHGNet 1729

[全程诊断](../results/recheck/queue47/evidence/beta_li3ps4_548K_chgnet_1729/diagnostics.json)显示输运数值检查通过，框架相干度中位数仅 0.064。P、S 子晶格相干度分别为 0.450、0.076。逐皮秒采样的 PS₄ 近邻集合保留率为 100%，P–S 第一峰在 2.075 Å。[十个 10 ps 时段](../results/recheck/beta548/chgnet_windows_1729.csv)的相干度中位数为 0.050–0.092，全部低于 0.35。按结构风险保留，不发布 D，也不将该种子与其他温度合并估算 Ea。分析命令为 `python -m scripts.beta_windows --temperature 548 --model chgnet 1729`。

## 第 64 批新增重复

[CHGNet 2718](../results/recheck/queue47/evidence/beta_li3ps4_548K_chgnet_2718/diagnostics.json)全程框架相干度中位数 0.080，与 1729 的 0.064 均低于 0.35。[两条的二十个时段](../results/recheck/beta548/chgnet_windows_1729_2718.csv)全部告警。[M3GNet 3141](../results/recheck/queue47/evidence/beta_li3ps4_548K_m3gnet_3141/diagnostics.json)全程中位数 0.047，[十个时段](../results/recheck/beta548/m3gnet_windows_3141.csv)均告警。两条新增轨迹均通过输运数值检查，P–S 第一峰 2.075 Å，逐皮秒采样近邻保留率 100%，仍不发布 D。两势的种子集合不一致，不能由此直接比较模型间的动力学差异。

[CHGNet 3141](../results/recheck/queue47/evidence/beta_li3ps4_548K_chgnet_3141/diagnostics.json)数值通过，相干度中位数 0.082，仍有结构风险。[三个种子共 30 段](../results/recheck/beta548/chgnet_windows_1729_2718_3141.csv)均低于 0.35。三条均不发布 D。
