# 四种子复验归档与复核

[报告](REPLICATION.md) · [总览](README.md) · [实验图](replication.png)

本轮新增 10 条长轨迹，结合首轮的 6 条，覆盖四种模型和四个种子。每条模拟 110 ps，前 10 ps 不进入拟合，累计有效观测时长为 1.6 ns（含未通过质控的轨迹）。共有 16 条记录，11 条合格，5 条分块不一致。每条轨迹最多贡献一个主窗估计。不同拟合窗、重叠时间起点、同一轨迹内的不同离子都不能当作新的独立重复。

## 文件导航

|问题|文件|读取要点|
|---|---|---|
|哪些结果可以比较？|[主表](replication.csv)、[配对表](replication_pairs.csv)|正式比较只用 eligible=True。gain_dex 为单势绝对对数误差减集成绝对对数误差，正值表示集成更准。diagnostic_gain 含失败记录。|
|为什么没通过？|[48 个时间块](replication_blocks.csv)、[各次运行记录](evidence/)|逐块检查斜率和相对中位数的偏离。完整质控和结构风险见 production_qc.json。|
|结论依赖窗口和种子吗？|[均值与离散度](diagnostic_means.csv)、[敏感性](diagnostic_pairs.csv)|含未通过记录，仅作诊断。new 为 3141 和 1618，earlier 为 1729 和 2718。|
|运动差异发生在哪里？|[方向、时间、逐离子分解](motion.csv)、[代码](motion.py)|D、grid、local5、cross、common、internal 单位均为 cm²/s。grid = local5 + cross，D = common + internal。c 和 ab 行为对三维 D 的贡献。|
|换材料还能用吗？|[逐帧受力](transfer_frames.csv)、[汇总](transfer.csv)、[校准](calibration.csv)|44 帧 LiPS-25 样本，误差单位 meV/Å，分开报告晶体与缺硫构型。只检验静态受力。|
|如何复核原始拟合？|[均方位移曲线](evidence/msd.npz)、[核验脚本](verify_archive.py)|直接复算 48 个三维扩散拟合、32 个主窗方向拟合、主窗对数斜率及偏差。|

## 无需 GPU 的复核

在本目录运行，建议 Python 3.10+。第一条只需 NumPy，后续汇总需要 Matplotlib，少标签校准使用 ASE。后续命令会重建同名表格和图，建议在干净副本执行。

```bash
python3 verify_archive.py
python3 replication.py
python3 sensitivity.py
python3 calibration.py
```

- [msd.npz](evidence/msd.npz) 内的 columns 为字段名，另外 16 个数组以“模型_种子”命名，例如 mix_2718。每个数组 10001 行、8 列，依次包含延迟（ps）、时间起点数、Li 总 MSD、沿 c 与垂直 c 的 MSD、实验室坐标系 Li MSD、骨架 MSD、骨架漂移平方。位移平方单位为 Å²。
- 主表 D5_20、D、D15_30 分别取 5–20、10–25、15–30 ps 的线性斜率，乘以 10⁻⁴ 再除以 6，得到 cm²/s。Dc 与 Dab 分别除以 2 和 4。参考为文献读图值，bias_pct 为有符号百分比偏差。分块采用独立的 5–10 ps 拟合窗。
- [evidence](evidence/) 下按种子和模型存放 run.json、transport.json、production_qc.json。首轮 mix_1729 直接存于 [1729](evidence/1729/)，其余为“种子/模型”。模型代号 mix、matter、dp、mpa 依次代表固定集成、MatterSim、DPA-SSE、MACE-MPA。集成能量和力使用相同的固定权重，MPA 约 34.89%，DPA 约 65.11%。
- 曲线核验独立复算扩散斜率，并使用归档 JSON 中的分块及结构记录核对质控。全长平均 MSD 无法还原各时间段和单个离子的原始运动。原始坐标、检查点、模型权重和本地依赖目录未上传。运行带 --archive、--build 的脚本、逐离子分析或重新模拟需要本地数据，见[实验报告](REPLICATION.md)。
