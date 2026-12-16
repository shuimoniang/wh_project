# MACE 600 K 整组延长复核

LGPS Zig_2，三条 100 ps 主轨迹全部延长至 200 ps 生产期，沿原检查点继续。三条轨迹均无持续换邻，框架相干度中位数为 0.697–0.704。每条均有 20 个 Li 的位移跨度在至少一个晶格方向达到一个周期。

|种子|原 100 ps|200 ps 主窗指数|三个分块指数|200 ps 判定|
|---|---|---:|---|---|
|1729|通过|0.888|0.954、0.804、1.007|末块 D 比中位数高 35.5%，超过 30%|
|2718|通过|0.794|0.955、0.789、0.959|主窗和第二块指数低于 0.8|
|3141|分块未通过|0.991|0.894、1.036、0.932|通过|

3141 的主窗 20–50 ps 估计为 2.196×10⁻⁵ cm²/s，固定 10–25 ps 为 2.161×10⁻⁵ cm²/s，固定窗排除跨续算边界位移对为 2.034×10⁻⁵ cm²/s。全部候选值的最大最小比为 1.151，种子间离散度满足门槛，仍需逐条满足分块检验。只有 3141 可列单种子结果。不能把原来 100 ps 通过的两条与延长后通过的一条拼成三个有效重复。按协议不再次延长。

[三种子分段数据](../results/recheck/combined38/segments.csv) · [逐种子决策](../results/recheck/combined38/decisions.csv) · [原始 100 ps 基线](../results/recheck/batch38/tables/diffusion_results.csv)

从项目分析环境按以下顺序复算。out 指向未使用的输出目录，脚本验证父轨迹、完整种子组、步数和独立复核依据。

```bash
w=results/recheck/combined38
x=results/recheck/chg700-long
python -m scripts.extension_review --model mace --temperature 600 1729 2718 3141
python -m scripts.extension_snapshot results/recheck/batch38 "$x/extension.csv" results/extension_qc "$x/decisions.csv" "$out/chg700"
python -m scripts.extension_snapshot "$out/chg700" "$w/mace600.csv" results/mace_extension_qc "$w/decisions.csv" "$out/current"
s="$out/current"
ref=results/reference/arrhenius/published_diffusion.csv
python -m scripts.summarize_diffusion "$s/inventory.csv" "$s/qc" "$s/reviews.csv" "$ref" "$s/tables"
python -m scripts.plot_production_transport "$s/tables" "$ref" "$s"
```
