# LGPS Qi Zig_2 扩散系数融合初筛

从项目根目录执行 `python3 ensemble/audit.py` 可复算。加 --refresh 会用本地 github-latest/results/post_physics 的 index.csv、QC JSON、accuracy.csv 和 round2/results/post_physics/accuracy.csv 覆盖快照。旧批仅取 released_per_seed 且无结构风险的记录，新批为当时通过筛选的单种子结果。参考值沿用各表的 AIMD 比较值，包含数字化读图误差。

同批同温同种子取交集，先算 log10(D/参考值)，温度内平均，再对各温度等权计算绝对误差均值。equal 为等权几何平均。校准对每个留出温度减去其他温度的平均有符号误差。该校准需要目标材料标签，常数偏移不能改善同一拟合区间的 Arrhenius 斜率。

旧批 5 温 9 对均为 CHGNet > MACE > 参考，MACE / 等权误差 0.3536 / 0.5113 dex，留温校准后 0.0639 / 0.0693。600 和 900 K 各仅一对。新批仅 900 K 一组，MatterSim / 等权 0.1328 / 0.1698。筛选幸存样本不能代表全部轨迹，未控制轨迹长度差异。仅检验输出融合，未检验受力融合或跨材料泛化。
