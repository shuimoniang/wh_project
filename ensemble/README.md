# LGPS 锂扩散预测 · 异构机器学习势集成

**2026-12-20 四种子复验完成。** 900 K 下，固定权重集成在一组初始条件下胜过全部单势，另一组出现明显高估。与 MatterSim 同时通过质控的两组各胜一次，当前证据不足以支持稳定改善。

[完整报告与失效分析](REPLICATION.md) · [逐轨迹数据](replication.csv) · [配对比较](replication_pairs.csv) · [复核说明与文件清单](ARCHIVE.md)

![LGPS 扩散系数，圆点为合格结果，叉号为未通过结果](replication.png)

|种子|集成|MatterSim|DPA-SSE|MACE-MPA|
|---|---:|---:|---:|---:|
|1729|3.208†|3.668|3.947|4.402|
|2718|**3.096**|3.785|3.648|4.467|
|3141|3.881†|4.097†|3.758†|3.473|
|1618|5.655|**3.761**|4.415†|4.078|

单位为 10⁻⁵ cm²/s，参考值为 2.702。† 表示分块质控未通过，仅供诊断。加粗标注集成与 MatterSim 都合格时更接近参考的结果。每条轨迹平衡 10 ps，生产 100 ps，主拟合窗 10–25 ps。

在项目根目录运行 `python3 ensemble/verify_archive.py`，用 NumPy 从归档曲线核验全部拟合。无需 GPU、模型权重或原始轨迹。

## 历史实验与方法

[首轮双种子实验](EXPERIMENTS.md) · [DFT 受力验证](FORCE.md) · [探索路线](ROADMAP.md) · [早期总览图](overview.png)

以下为项目早期对最终扩散系数直接融合的实验。当前四种子复验采用逐步融合能量与力的方法。

## 早期扩散系数融合初筛

从项目根目录执行 `python3 ensemble/audit.py` 可复算。加 --refresh 会用本地 github-latest/results/post_physics 的 index.csv、QC JSON、accuracy.csv 和 round2/results/post_physics/accuracy.csv 覆盖快照。旧批仅取 released_per_seed 且无结构风险的记录，新批为当时通过筛选的单种子结果。参考值沿用各表的 AIMD 比较值，包含数字化读图误差。

同批同温同种子取交集，先算 log10(D/参考值)，温度内平均，再对各温度等权计算绝对误差均值。equal 为等权几何平均。校准对每个留出温度减去其他温度的平均有符号误差。该校准需要目标材料标签，常数偏移不能改善同一拟合区间的 Arrhenius 斜率。

旧批 5 温 9 对均为 CHGNet > MACE > 参考，MACE / 等权误差 0.3536 / 0.5113 dex，留温校准后 0.0639 / 0.0693。600 和 900 K 各仅一对。新批仅 900 K 一组，MatterSim / 等权 0.1328 / 0.1698。筛选幸存样本不能代表全部轨迹，未控制轨迹长度差异。仅检验输出融合，未检验受力融合或跨材料泛化。

## CPU 留温实验

在 ensemble 内用 Python 3.10+ 运行 python3 study.py。snapshot.csv 与 excluded.csv 为固定配套快照，更新时须同步重建。bias.csv 为各模型全部合格温度上的 Pearson 相关与表观激活能（各温度等权，至少三温），排除数据仅作符号统计。folds.csv 是逐折有符号误差，scores.csv 为绝对误差均值及配对种子重采样结果。

五个温度每次完整留出一个。训练四温上的 log10(D/参考) 用零、常数或 a+b×1000/T 校正。optimal 用训练校正残差最小二乘求凸权重。reference only 仅拟合四温参考 log10 D 对 1000/T 的直线。每温内配对有放回抽样，重新拟合 2000 次，区间仅描述种子敏感性，两个单种子温度固定。参考值视为固定，未包含读图误差或跨材料不确定性。

温度校正 MACE 0.04308 dex，单用参考点 0.04361，等权 0.04486，学习权重 0.06450。当前不支持投入集成 MD。不能从表观激活能直接推断微观势垒。

## 公开标签

local 仅保存在本机。以下命令重建下载和提取，源站数据可能更新。

```bash
mkdir -p local
curl -fL 'https://datasets-server.huggingface.co/rows?dataset=colabfit%2FLiGePS_SSE_PBE&config=default&split=train&offset=0&length=100' -o local/rows.json
curl -fL https://raw.githubusercontent.com/nfragapane/lips-25/main/data/lips-25/test.extxyz -o local/test.extxyz
python3 labels.py
```

LGPS 取前 100 条 DFT-PBE 构型，仅供静态核验，非连续轨迹。LiPS-25 测试集标为 AIMD_li3ps4 的 18 帧实际为 Li48P16S63，不可当成理想 β 相。两者均非 Qi 轨迹配套力标签。

受力实验、冻结权重验证和误差筛查见 [FORCE.md](FORCE.md)。
