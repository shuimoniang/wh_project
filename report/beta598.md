# β-Li₃PS₄ 598 K 长程位移复核

MACE 种子 1729 的平均温度为 596.73 K，框架相干度中位数 0.583，十个 10 ps 窗均高于 0.35，P–S 第一峰为 2.075 Å，无持续换邻。20 ps 锂 MSD 为 30.30 Å²，低于 648 K 同种子的 54.00 Å²。这是一组单种子观察，不能据此确定转变温度。

![598 K 时段诊断](../results/recheck/beta598/windows_1729.svg)

分块与主窗通过，长程位移检查未通过。每个 10 ps 区间需至少 12 个锂离子的骨架校正净位移达到 5 Å，且达标区间至少两个。预定的十个区间依次有 7、8、8、12、9、10、11、9、8、8 个离子达到该距离，仅一个区间达标。该轨迹不发布 D。

## 分段起点敏感性

对同一条轨迹，从 0 至 9.99 ps 以 0.01 ps 步长移动起点。各起点统一保留九个不重叠的完整 10 ps 区间，避免零偏移多出一段。零偏移时九段仅一段达标。全部 1000 个起点中，847 个有至少两段达标，达标段数中位数为 3，范围为 0–6。648 K 的三个种子各自在全部起点上都有至少七段达标。

起点之间共享大量轨迹，847/1000 是对分段位置敏感性的描述，不能当作独立成功概率。当前结果提示长程位移判定对切分方式敏感，保留原方案并等待其余独立重复。

[逐离子结果](../results/recheck/beta598/1729/diagnostics.json) · [起点扫描](../results/recheck/beta598/offsets.csv)

在项目分析环境执行以下命令可复算。

```bash
python -m scripts.beta_windows --temperature 598 1729
python -m scripts.displacement_offsets results/beta_lower_qc/beta_li3ps4_598K_mace_1729/production_qc.json results/recheck/batch42/qc/beta_li3ps4_648K_mace_*/production_qc.json
```

## 第 48 批第二个种子

种子 2718 的平均温度为 597.65 K。框架相干度中位数 0.578，十个 10 ps 时段均未触发结构告警，P–S 峰 2.075 Å，无持续换邻。20 ps 锂 MSD 为 32.96 Å²，前五个贡献最大的锂离子合计占 20.0%。局部转角与锂运动的秩相关中位数为 −0.022。三个分块指数为 0.962、0.872、0.987，按全程协议通过。单种子 D 为 2.452×10⁻⁵ cm²/s。

![两个种子的分窗对照](../results/recheck/beta598/windows_1729_2718.svg)

|种子|十段中净位移至少 5 Å 的锂离子数|达标段数|平移后达标起点数|
|---|---|---:|---:|
|1729|7、8、8、12、9、10、11、9、8、8|1|847/1000|
|2718|8、17、16、11、6、11、6、17、12、13|5|1000/1000|

两条轨迹都保持框架有序，但前者的长程运动对时间切分更敏感。后者的九段扫描每个起点至少有两段达标，达标段数中位数为 4。只有一个种子满足预设全部判据，不能据此给出成组误差。

[全程质控](../results/beta_lower_qc/beta_li3ps4_598K_mace_2718/production_qc.json) · [离子统计](../results/recheck/queue47/evidence/beta_li3ps4_598K_mace_2718/diagnostics.json) · [起点扫描](../results/recheck/queue47/evidence/beta_li3ps4_598K_mace_2718/offsets.csv) · [局部转角](../results/recheck/queue47/evidence/beta_li3ps4_598K_mace_2718/local_motion.csv)

## 第 53 批第三个种子及首组成组对照

[3141 的诊断](../results/recheck/queue47/evidence/beta_li3ps4_598K_mace_3141/diagnostics.json)显示均温 597.73 K，框架相干度 0.568，未见持续换邻，逐皮秒采样的近邻完全保留。三个分块指数为 0.844、0.895、0.906。十段中九段达到长程位移门槛，[起点扫描](../results/recheck/queue47/evidence/beta_li3ps4_598K_mace_3141/offsets.csv)中最少四段达标。D 为 2.961×10⁻⁵ cm²/s，结构与输运通过。

![598 K 三个种子分窗结果](../results/recheck/beta598/windows_1729_2718_3141.svg)

三个候选系数的极差比为 1.262，低于 1.5。1729 仍因长程位移不足剔除，成组比较只纳入 2718 和 3141。参考使用表 S3 零应变 420、618、1192、516 ps 四条 Green–Kubo 示踪数据。两条模型结果均来自 100 ps 的 MSD 斜率，时长与估计方法不同。仅此一温不能拟合活化能。
