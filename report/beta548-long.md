# β-Li₃PS₄ 548 K MACE 延长实验

## 种子 1729

[200 ps 全程检查](../results/beta548_extension_qc/beta_li3ps4_548K_mace_1729/production_qc.json)通过，均温 549.51 K，框架相干度中位数 0.627，未发现持续换邻。下表 D 为候选值，单位 10⁻⁵ cm²/s。前后均为 CUDA，延长部分与原段属于同一个种子。

|[生产段](../results/recheck/beta548-long/review1729.csv)|固定窗 10–25 ps 的 D|按时长比例主窗 D|主窗指数|三块指数|
|---|---:|---:|---:|---|
|前 100 ps|2.373|2.373|1.024|0.819、0.900、0.907|
|后 100 ps|1.818|1.818|0.841|0.894、0.756、0.915|
|全程 200 ps|2.066|2.132|0.988|0.857、0.863、0.839|

后半段第二块指数低于 0.8。全程三个分块均通过。[排除跨越续算边界的位移对](../results/recheck/beta548-long/cross_1729.csv)后，20–50 ps 主窗候选 D 下降 1.78%，固定窗上升 1.45%。

[长程位移检查](../results/recheck/beta548-long/offsets1729.csv)在预设网格上前后各 2/10 段、全程 4/20 段达到门槛。以 10 fs 平移起点并各保留 9 段时，前后分别有 398、651 个起点达标，全程保留 19 段时有 885 个起点达标。每次均检查 1000 个相关起点，时段数不同，不能将三者当作相同样本量下的通过率。原 100 ps 三种子候选值的极差比曾超过 1.5，须等整组延长完成后重新判定。

分析环境按种子重建。跨界脚本写入对应种子的 cross 文件。

```bash
seed=1729
python -m scripts.extension_review --model mace --temperature 548 "$seed"
python -m scripts.extension_offsets "results/beta548_extension_qc/beta_li3ps4_548K_mace_$seed/production_qc.json"
python -m scripts.crossing_review --temperature 548 "$seed"
```

## 种子 2718

[全程检查](../results/beta548_extension_qc/beta_li3ps4_548K_mace_2718/production_qc.json)均温 548.20 K，框架相干度中位数 0.635，未发现持续换邻。[前后两段](../results/recheck/beta548-long/review2718.csv)固定窗 D 分别为 2.106、1.785，合并后固定窗 1.890，主窗 1.875，单位均为 10⁻⁵ cm²/s。[排除跨越续算边界的位移对](../results/recheck/beta548-long/cross_2718.csv)后，主窗 D 增加 2.26%。[预设网格](../results/recheck/beta548-long/offsets2718.csv)有 2/20 个窗口达到长程位移要求，1000 种起点偏移仅 405 种达到两次。三块指数为 0.794、0.870、0.935，分块仍未通过。保留失败记录，不采用该种子 D，按协议不再延长。

## 种子 3141 与全组判断

[全程检查](../results/beta548_extension_qc/beta_li3ps4_548K_mace_3141/production_qc.json)均温 547.75 K，框架相干度中位数 0.611，未发现持续换邻。[前后两段](../results/recheck/beta548-long/review3141.csv)固定窗 D 为 1.510、2.402，合并后固定窗 1.849，主窗 1.685，单位均为 10⁻⁵ cm²/s。[排除跨边界位移对](../results/recheck/beta548-long/cross_3141.csv)后主窗 D 增加 7.29%。[预设网格](../results/recheck/beta548-long/offsets3141.csv)长程位移达标 2/20 段，平移起点后 864/1000 种情况达到两次。全程三块指数为 0.828、0.786、0.872，第二块未通过，暂不采用。

三个种子的主窗候选值最大与最小之比从 100 ps 时约 1.57 降到 200 ps 时约 1.27。延长缓解了种子间离散，但 2718 和 3141 各有一个块的指数低于 0.8。只有 1729 通过，未达到至少两个独立合格种子的要求，不报告组均值及其相对参考误差。全组不再延长。

## 从原始轨迹直接复算

对三个种子各取八个滞后时间，按框架质心修正后的位移逐项求和。[24 个检查点](../results/recheck/beta548-long/direct.csv)的总 MSD、沿 c 轴与垂直分量均与 FFT 结果一致，最大绝对差 7.11×10⁻¹⁴ Å²。相邻帧最大分数坐标变化 0.0314。另以 20–50 ps 主窗重算三个候选 D，均通过单位与数值核对。分块不一致仍然存在。复算时对 results/beta548_extension_qc 下每份 production_qc.json 调用 scripts.direct_msd_check.verify。
