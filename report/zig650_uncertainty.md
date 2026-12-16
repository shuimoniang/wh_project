# LGPS 补温后的活化能不确定性

**2026-12-16 本轮结束，按要求暂停。** 主实验 90/90 条，另有 Qi Zig_2 650 K 补充实验 9/9 条。主实验纳入已有七组延长后，27 条通过逐种子检查，形成 8 组成组对照。补充实验 5 条通过，新增 2 组。未通过的轨迹和原始证据保留。 见[本轮总结及候选拟合](../report/summary.md)。三温相态与机制可比性、跨材料有效重复、两轮复核及交接仍待完成。以下阶段记录按原时间保留。

## 参考温区

在 [85 条主轨迹和七组延长结果](../results/recheck/combined85v2/current/tables/benchmark_errors.csv)中，[剔除补温点的对照](../results/recheck/live85/without650.csv)显示 CHGNet 与 MACE 仅 700 和 800 K 同时满足每势至少两个合格种子的要求。任何涉及 M3GNet 的组合都没有合格共同温点。

若两势在 Qi Zig_2 650 K 都合格，且相态与扩散机制相容，则可尝试比较 650、700、800 K 三温的活化能。仅对这三个温点的文献示踪 D 做未加权 ln D 对 1/T 回归，得到[参考值](../results/recheck/zig650/matched.csv) 0.1476 eV，斜率换算标准误 0.0203 eV。三点拟合截距和斜率后只剩一个残差自由度。各温点读图误差在 ±2 像素内独立变化时，参考活化能范围为 0.1157–0.1794 eV。该范围反映读图灵敏度，不能作为统计置信区间。这里没有使用 CrySF 的另一种 650 K 构型。

## 模型误差的计算

对每势每温点取合格种子的几何平均，计算中心拟合。同时逐温各取一个合格种子并穷举组合。用模型组合活化能下限减去参考读图上限、模型组合上限减去参考读图下限，得到有符号误差的保守范围。若横跨零，该敏感性分析无法确定偏差方向。三个共同温点仍不足以检验温区外行为。

补充组全部九条完成并经审查后，在分析环境执行下列命令。只在同一构型内对照，保留无拟合的组合。若主表后续更新，调整主表路径并使用新的输出文件名。

```bash
python -m scripts.zig650_compare results/recheck/combined85v2/current/tables results/recheck/live85/paired650.csv --supplement results/recheck/zig650/current/tables
```

## 首条轨迹的方向与结构检查

[650 K MACE 1729](../results/recheck/forecast60/zig650/evidence/qi_zig2_650K_mace_1729/diagnostics.json) 的平均温度为 655.53 K。框架相干度中位数 0.681，未发现持续换邻。[逐皮秒采样](../results/recheck/forecast60/zig650/evidence/qi_zig2_650K_mace_1729/local.csv)的 Ge、P 四硫近邻保留率均为 100%。三块指数为 1.024、0.900、1.010。90 ps 截断和 100 ps 全段的主窗候选 D 分别为 2.944、2.967 ×10⁻⁵ cm²/s。[预设十段中五段达标](../results/recheck/forecast60/zig650/evidence/qi_zig2_650K_mace_1729/offsets.csv)，1000 种偏移均至少两段达标。该种子单独通过，仍需同组其他种子。

[相同种子六温等时长检查](../results/recheck/live85/mace1729.csv)采用 100 ps 生产段和骨架参考系。650 K 时沿 c 轴和垂直 c 轴的候选 D 分别为 4.613、2.144 ×10⁻⁵ cm²/s，比值 2.15。20 个锂离子中，沿 a、b、c 轴坐标跨度达到一个晶胞的分别有 10、15、11 个，至少一个方向达到的共 19 个。坐标跨度统计包括折返，不能等同于净迁移或独立跳跃次数。三个方向均有长程运动迹象。500、700、900 K 同种子的基线分块未通过，900 K 另有结构告警，六温诊断不能直接用于拟合。

```bash
python -m scripts.zig650_channels results/recheck/batch85 mace 1729 results/recheck/live85/mace1729.csv
```

复算请指定新的输出路径，以保留原表。

## 同种子 CHGNet 对照

[CHGNet 1729 的六温方向分解](../results/recheck/paired87/chgnet1729.csv)显示，650 K 沿 c 轴和垂直分量分别为 7.327、5.245 ×10⁻⁵ cm²/s，方向比值为 1.40。20 个 Li 都有至少一个方向的跨度达到一个晶胞，其中 9 个达到两个晶胞。位移充分并不能保证各时段扩散速率一致。该轨迹分块未通过，上述数值只用于诊断，不据此给两势排名。复算时将前述命令中的批次改为 batch87、模型改为 chgnet，并指定新输出文件。
