# LGPS 800 K CHGNet 延长实验

## 种子 1729

[全程质控](../results/chg800_extension_qc/qi_zig2_800K_chgnet_1729/production_qc.json)通过，均温 798.68 K，框架相干度中位数 0.461。保留前 100 ps 的失败记录。整组判定见文末。下表 D 的单位为 10⁻⁵ cm²/s。

|[生产段](../results/recheck/chg800-long/review1729.csv)|10–25 ps 固定窗 D|按时长 10%–25% 主窗 D|主窗指数|三块指数|
|---|---:|---:|---:|---|
|CPU 前 100 ps|9.655|9.655|1.081|1.021、0.946、0.772|
|CUDA 后 100 ps|8.629|8.629|1.006|0.873、0.999、0.949|
|合并 200 ps|8.814|7.980|0.942|0.998、0.856、0.964|

首段末块指数低于 0.8。合并后三块均通过，固定窗比主窗高 10.4%。[续算边界前后各 5 ps](../results/recheck/chg800-long/boundary1729.csv)均温 803.2、796.8 K，相干度 0.448、0.493。设备和时间同步变化，无法分离二者的影响。

[20 个时段](../results/recheck/chg800-long/windows1729.csv)中仅模拟时间 180–190 ps 的相干度中位数低于 0.35，降至 0.210，随后两段恢复至 0.430 和 0.487。[逐 10 fs 记录](../results/recheck/chg800-long/shell1729.csv)仅在 103.65 ps 有一个 Ge 的近邻集合改变一帧，发生在低有序度时段之前。

以下两项分别相对同一全程结果计算。它们仅检验敏感性，不能叠加或用于筛选主结果。

|处理|固定窗 D|20–50 ps 主窗 D|主窗相对变化|
|---|---:|---:|---:|
|[去掉跨 110 ps 续算边界的位移对](../results/recheck/chg800-long/cross1729.csv)|9.142|7.631|−4.37%|
|[去掉接触或跨越 180–190 ps 的位移对](../results/recheck/chg800-long/interval1729.csv)|9.093|8.533|+6.93%|

后一项为观察到结构告警后的补充分析。保留区间分别计算 MSD，按每个延迟的有效起点数加权，未拼接断点。20、50 ps 各剩 15000、12000 个时间起点，起点间存在重叠。去掉告警时段后估计反而升高，因此不能用该段单独解释全程的高扩散估计。

## 重建

从工作区根目录执行，需已完成对应种子全程质控。输出使用新目录。

```bash
source activate-umlip.sh analysis
export OPENBLAS_NUM_THREADS=1
out=$(mktemp -d results/recheck/chg800-review.XXXXXXXX)
seed=1729
python -m scripts.extension_review --model chgnet --temperature 800 "$seed" > "$out/review$seed.csv"
python -m scripts.chg800_detail "$seed" "$out"
python -m scripts.interval_sensitivity "$seed" "$out"
```

## 种子 2718

[全程质控](../results/chg800_extension_qc/qi_zig2_800K_chgnet_2718/production_qc.json)通过。均温 800.88 K，框架相干度中位数 0.469。下表 D 的单位为 10⁻⁵ cm²/s。

|[生产段](../results/recheck/chg800-long/review2718.csv)|10–25 ps 固定窗 D|按时长 10%–25% 主窗 D|主窗指数|三块指数|
|---|---:|---:|---:|---|
|CPU 前 100 ps|7.407|7.407|0.933|0.942、0.908、0.988|
|CUDA 后 100 ps|8.071|8.071|0.937|1.051、0.774、0.985|
|合并 200 ps|7.967|6.897|0.879|0.917、0.996、0.928|

后段第二块指数低于 0.8，合并后分块通过。[续算前后各 5 ps](../results/recheck/chg800-long/boundary2718.csv)均温 791.6、826.1 K。[不计跨界位移对](../results/recheck/chg800-long/cross2718.csv)，主窗 D 下降 8.98%，固定窗 D 下降 2.86%。

[二十段中仅 90–100 ps](../results/recheck/chg800-long/windows2718.csv)相干度中位数低于 0.35，测得 0.339。[10 fs 检查](../results/recheck/chg800-long/shell2718.csv)显示 Ge 20 在 93.99–94.09 ps 短暂换邻并恢复。[去除接触或跨越该段的位移对](../results/recheck/chg800-long/interval2718.csv)后，主窗 D 下降 9.83%，固定窗 D 上升 3.92%。两种窗口的变化方向不同，继续采用协议主窗。复算时将上方 seed 改为 2718。

## 种子 3141 与整组判定

[3141](../results/recheck/chg800-long/review3141.csv) 前后均为 CUDA。两段及合并的分块均通过，主窗指数为 1.028，候选 D 为 8.794×10⁻⁵ cm²/s。全程相干度中位数 0.457，但 [10 fs 换邻记录](../results/recheck/chg800-long/shell3141.csv)显示 Ge 20 在 120.93–121.51 ps 改变近邻集合，跨度 0.58 ps，50 fs 检查为 0.55 ps，均越过 0.5 ps 门槛。随后恢复。

[分段检查](../results/recheck/chg800-long/windows3141.csv)还发现 90–100 ps 相干度中位数降至 0.252。换邻所在的 120–130 ps 框架 2 ps MSD 为 0.671 Å²，相邻两段分别为 0.649、0.639 Å²。[三种子局部结构](../results/recheck/chg800-long/local/local.csv)按 1 ps 采样，Ge–S、P–S 第一峰均为 2.225、2.075 Å，3141 的 Ge 四硫近邻保留率为 99.75%。没有充分证据判定相变。仍按预设门槛保留结构风险，不将 3141 的 D 计入组均值。[去掉两个告警时段](../results/recheck/chg800-long/interval3141.csv)和[去掉跨 110 ps 边界的位移对](../results/recheck/chg800-long/cross3141.csv)分别令主窗 D 改变 +1.39%、+0.98%，不据此撤销告警。

三条均完成一次延长，最终采用 1729 和 2718。原 100 ps 采用 2718 和 3141。采样时长与入选成员同时改变，组均值变化无法单独归因于时长。分析环境执行 `python -m scripts.chg800_local 新目录` 重建局部结构。
