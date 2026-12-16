# 第 88 批数据表

本目录以 results/recheck/combined88/current 为准。覆盖 90 条计划主轨迹，包括 88 条已完成记录和两条待启动记录。七组延长沿用原种子。650 K 补充实验另见 [补温记录](../../report/zig650.md)。所有表内路径均相对 project-work。

|文件|含义|
|---|---|
|[experiment_manifest.csv](experiment_manifest.csv)|计划、运行目录、步数、模型与结构。state 是检查点状态，analysis_status 是分析判定。|
|[diffusion_results.csv](diffusion_results.csv)|每个种子的 MSD 来源、拟合窗、斜率指数、分块范围与结构判定。D_cm2_s 空白表示未采用。分块范围只用于诊断，不是置信区间。|
|[benchmark_errors.csv](benchmark_errors.csv)|八项同构型同温度 D 对照。列出合格种子、几何平均、种子范围和参考区间。relative_error 是带符号比例。|
|[activation_energy.csv](activation_energy.csv)|单模型和两两配对的可用温区。少于三个共同温点留空。只有 CHGNet 的 LGPS 五温单模型描述性拟合有值，不用于两势排名。斜率标准误不涵盖温区选择或参考读图误差。|
|[runtime.csv](runtime.csv)|四组同 CPU 计时和六组 GPU 排程短测。仅同 CPU 对照计算加速比。|
|[reference_manifest.csv](reference_manifest.csv)|参考来源和访问状态。包含未取得原始轨迹的文献线索。|
|[published_diffusion.csv](published_diffusion.csv)|文献扩散系数及区间定义。包含主实验之外的温点。|

在工作区根目录复算七份表并对照 [校验清单](SHA256SUMS)。新目录须与已有归档分开。

```bash
source activate-umlip.sh analysis
target=$(mktemp -d)
python -m scripts.stage_tables results/recheck/combined88/current "$target/tables"
cmp results/stage88/SHA256SUMS "$target/tables/SHA256SUMS"
(cd "$target/tables" && sha256sum -c SHA256SUMS)
```
