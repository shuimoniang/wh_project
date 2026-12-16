# LGPS 500 K MACE 延长实验

## 种子 1729

[原 100 ps](lgps500.md)与 CUDA 续算的后 100 ps 均未通过分块。合并后的[全程诊断](../results/mace500_extension_qc/qi_zig2_500K_mace_1729/production_qc.json)仍有分块和长程位移两项失败。均温 499.25 K，框架相干度中位数 0.735，无持续换邻。

[三段指数](../results/recheck/mace500-long/review1729.csv)为 0.755、0.905、1.069。20–50 ps 主窗指数 1.044，候选 D 为 1.448×10⁻⁵ cm²/s。固定 10–25 ps 窗候选 D 为 1.388×10⁻⁵ cm²/s。排除跨越续算边界的位移对后，[主窗 D 改变 +6.19%](../results/recheck/mace500-long/cross_1729.csv)。全程拟合看起来接近线性，仍不能替代分块和长程检查。该条不发布 D。

## 分段起点敏感性

每 10 ps 至少 25% 的 Li 在扣除骨架漂移后净位移达到 5 Å，且至少两段达标，才通过该项。原 20 段中仅 1 段达标。起点从 0 到 9.99 ps 每次移动 0.01 ps，统一保留 19 个完整时段。只有 [249/1000 组](../results/recheck/mace500-long/offsets1729.csv)达到两段门槛。前后半段各保留 9 段，分别为 1/1000、205/1000。平移结果彼此相关，不作为独立重复，也不代替原判定。

对照[此前五组 15 条延长轨迹](../results/recheck/post73/offsets.csv)，每条全程 1000 个起点均满足两段门槛，但 600 K MACE 3141 后半段仅 500 个起点达标。长程位移检查通过仍不等同于分块、结构或种子一致性通过。

从工作区根目录复算，第二条命令组固定采用第 73 批的 15 个已有延长种子。

```bash
source activate-umlip.sh analysis
export OPENBLAS_NUM_THREADS=1
python -m scripts.extension_review --model mace --temperature 500 1729
python -m scripts.extension_offsets results/mace500_extension_qc/qi_zig2_500K_mace_1729/production_qc.json
awk -F, '$1=="current" && $6==200{gsub(/\r/,"",$12);print $12}' results/recheck/rebuild73/lgps_matrix.csv | xargs python -m scripts.extension_offsets
```

## 种子 2718

[全程质控](../results/mace500_extension_qc/qi_zig2_500K_mace_2718/production_qc.json)均温 499.71 K，相干度中位数 0.735，无持续换邻。合并后[三个分块指数](../results/recheck/mace500-long/review2718.csv)为 0.842、0.934、0.883。主窗指数 0.893，固定窗指数 0.797。两个半段分块各自未通过，合并后通过。[排除跨续算边界位移对](../results/recheck/mace500-long/cross_2718.csv)后，主窗候选 D 从 1.092×10⁻⁵ 降至 0.875×10⁻⁵ cm²/s，变化 −19.87%。

原 20 段仅有第一半程的一段满足长程位移门槛。[平移网格](../results/recheck/mace500-long/offsets2718.csv)时前后半段分别有 13 和 53 个起点达到两段要求，全程也仅 129/1000 组达到要求。不能发布该条 D。复算时将上文命令中的 1729 改为 2718。

两个种子均已完成协议允许的一次延长并未通过。即使第三个种子通过，500 K 也不满足双种子成组标准。

## 种子 3141 与整组结论

[全程检查](../results/mace500_extension_qc/qi_zig2_500K_mace_3141/production_qc.json)均温 500.02 K，框架相干度中位数 0.733，无持续换邻。[分块指数](../results/recheck/mace500-long/review3141.csv)为 0.859、0.940、0.817，主窗指数 0.841。[排除跨边界位移对](../results/recheck/mace500-long/cross_3141.csv)后主窗候选 D 改变 −1.83%。原 20 段仅 1 段达到长程位移门槛。平移后，[764/1000 组](../results/recheck/mace500-long/offsets3141.csv)达到两段门槛。正式判定仍用原预设起点，不选择对结果有利的分段。

|种子|200 ps 分块|达标时段 / 20|平移后达标组 / 1000|判定|
|---|---|---:|---:|---|
|1729|未通过|1|249|分块与长程位移不足|
|2718|通过|1|129|长程位移不足|
|3141|通过|1|764|长程位移不足|

三个种子完成一次统一延长，不再延长。这里的结论是长程位移证据不足，不能推出锂离子不扩散，也不能报告与参考之间的定量误差。
