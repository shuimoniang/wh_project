# LGPS Qi Zig_2 扩散系数融合初筛

**2026-12-20 更新**　[四种子复验与失效分析](REPLICATION.md) · [结果图](replication.png) · [数据](replication.csv)。2718 的优势在新增种子上没有稳定复现。

[900 K 双种子结果与质控](EXPERIMENTS.md#2718-独立复验与结论) · [扩散系数比较图](transport.png) · [数值表](transport.csv)

[最新实测与诊断](EXPERIMENTS.md) · [总览图](overview.png)
[探索记录与下一轮实验路线（2026-12-19）](ROADMAP.md) 包含已验证结论、离线选帧、集成 MD 验收、机时估计和停止条件。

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
