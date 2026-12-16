# LGPS 700 K CHGNet 延长组

三个独立种子各沿原轨迹延长 100 ps，合计每条生产 200 ps。每条只计一次。原 100 ps 组保留。见[分段结果](../results/recheck/chg700-long/segments.csv)。

三个种子的合并框架相干度为 0.525、0.527、0.516，均无持久换邻，20 个锂离子均至少沿一个晶格方向跨越一个周期。合并分块均通过。20–50 ps 主窗 D 依次为 6.634、6.121、8.652，固定 10–25 ps 窗为 6.846、6.215、8.128，固定窗排除跨续算边界配对为 7.076、6.122、8.099，单位 10⁻⁵ cm²/s。可接受合并组用于延长情景分析。2718 前半分块不一致，后半固定窗 D 比前半高 44%，保留时间敏感性警告。前后半对应 CPU 和 CUDA，硬件与时间次序混杂，无法归因于设备。

从项目目录重建至新目录，用环境变量 out 指定尚不存在的目标路径。

```bash
w=results/recheck/chg700-long
python -m scripts.extension_snapshot results/recheck/batch34 "$w/extension.csv" results/extension_qc "$w/decisions.csv" "$out"
python -m scripts.summarize_diffusion "$out/inventory.csv" "$out/qc" "$out/reviews.csv" results/reference/arrhenius/published_diffusion.csv "$out/tables"
python -m scripts.plot_production_transport "$out/tables" results/reference/arrhenius/published_diffusion.csv "$out"
```

## 窗口敏感性

保持 600、800 K 的入选轨迹不变。对 700 K 三条 200 ps 轨迹改变拟合窗口及时间原点，均用几何平均值拟合。每种设定另遍历 3×3×2 组单种子选择。

|700 K 估计方式|D（10⁻⁵ cm²/s）|最大/最小|Ea（eV）|种子组合范围（eV）|
|---|---:|---:|---:|---:|
|20–50 ps|7.0562|1.414|0.101063|0.06013–0.15751|
|10–25 ps|7.0195|1.308|0.100961|0.06043–0.15629|
|10–25 ps，去除跨续算边界的位移对|7.0528|1.323|0.101054|0.06013–0.15622|

700 K 位于拟合温区中部，对拟合斜率影响较小。三种估计的 D 差异不足 0.6%，Ea 最大变化约 0.00010 eV。该检验只涉及 700 K 的取样方式，未消除不同温度的轨迹时长差异。

在分析环境中执行 `python -m scripts.chg700_sensitivity` 重建[结果表](../results/recheck/chg700-long/window_sensitivity.csv)。

## 初始动量和同种子对照

从[清单](../results/recheck/chg700-long/snapshot/inventory.csv)的首帧按随机种子重建初始动量，核对结构、动量和温度标签。三个模型各三个温点均有至少两个不同的满长种子。相同种子跨模型和温度的初始动量除以温度平方根后相同。不同种子的三个向量线性独立。跨模型配对时应考虑共享的初始条件。

在延长情景下，MACE 三温都合格的种子仅 2718，CHGNet 为 2718 和 3141。只取 2718，600、700、800 K 的 CHGNet 与 MACE 扩散系数之比分别为 1.79、1.75、1.77，绝对值差异仍在。Ea 分别为 0.1109 和 0.1143 eV，差值仅 0.0034 eV。单种子对照揭示样本组成的影响，无法取代成组估计。CHGNet 3141 的三温 Ea 为 0.1068 eV。

再固定 600 和 800 K 成组结果，分别用 CHGNet 700 K 前、后 100 ps 和合并 200 ps 作诊断。几何平均 D 为 6.400、7.671、7.056（10⁻⁵ cm²/s），Ea 为 0.0992、0.1027、0.1011 eV。后半段 D 高约 20%。前半段未通过分块和种子检验，后半段与前半段连续，均不单独纳入正式比较。

[初态核对](../results/recheck/chg700-long/initial.csv) · [种子及时长对照](../results/recheck/chg700-long/seed_duration.csv)

```bash
w=results/recheck/chg700-long
python -m scripts.audit_initial_states "$w/snapshot/inventory.csv" > "$w/initial.csv"
python -m scripts.paired_seed_review
```
