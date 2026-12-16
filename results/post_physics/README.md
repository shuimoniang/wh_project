## 九图后处理与复现

在迁移工作区的根目录执行以下命令，激活脚本会进入 project-work。使用已有 CPU 分析环境及原始文件，输出仅覆盖本次派生图表和 CSV。不要删除 results/pilot、batch90、combined90、zig650 或轨迹目录。

```bash
source activate-umlip.sh analysis
export CUDA_VISIBLE_DEVICES='' OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg
python -m scripts.post_physics
python3 -m scripts.export_summary
python3 -m scripts.check_post_physics
```

[分析脚本](../../scripts/post_physics.py)直接读取 [99 条轨迹索引](index.csv)所列质控记录及其同目录的 msd.csv，索引本身由 stage90 和 zig650/current/tables 的 diffusion_results.csv 生成。基线诊断取 [paired.csv](paired.csv) 的 baseline_qc。D 取两目录的 benchmark_errors.csv，脚本按入选种子复算几何均值与范围。参考和计时来自 stage90 的 reference_manifest、published_diffusion、runtime 三张表。短窗原始输入、匹配表目录及平衡段见 [windows.csv](windows.csv)，所有路径相对 project-work。CrySF_order 的 330 帧覆盖半开区间 [0,9.90) ps，首末帧相差 9.87 ps。

|图|完成内容与数据|边界|
|---|---|---|
|1|[三对 RDF](rdf.csv)|CrySF 650 K，134 帧，β 无匹配原始 AIMD|
|2|[分元素 MSD](elements.csv)|β 不含 Ge，单种子示例|
|3|[等窗 MSD](matched.csv) 和 [独立差异](audit.csv)|9.99 ps 无匹配 MACE|
|4|[成组误差](accuracy.csv) 和 [排除表](excluded.csv)|诊断 D 不作排名，单位 cm²/s|
|5|[温度点](temperature.csv)|跨温机制未证实，不做正式拟合|
|6|[速度与风险](speed.csv)|CPU 同机短测，GPU 单列|
|7|[第一峰和分箱](peaks.csv)|固定截止的配位数依赖几何定义|
|8|[同种子配对](paired.csv)|完整 99 条，图示 6 个温点，不推断因果|
|9|[试算](trial.csv)、[时序 RDF](heat.csv)、[相干度](order.csv)|仅首段匹配对照，含初态瞬变|

各图文件为 fig1.svg 至 fig9.svg。中文图注及分析见 [总结](../../report/summary.md)。本轮没有必须新增的模拟。缺少的温区、原始参考与种子不作插值或外推。
