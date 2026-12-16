# LGPS 700 K MACE 1729 迁移续算

源机新增块未能确认。保留原 pilot 目录，核对归档哈希和[末块重放](../results/recheck/replay.csv)后，从 105500 步的独立副本接续 4500 步。初速度种子 1729 只计一次，若另取得源机结果，应隔离比较，禁止拼接或当作新重复。

在切换点两侧各 4.5 ps 内，[CPU 和 GPU 区间](../results/recheck/mace700-tail/boundary.csv)平均温度为 713.3 和 709.2 K，框架相干度为 0.650 和 0.628，无持续换邻。全程主窗扩散指数 1.016，17 个锂离子沿至少一个晶格方向的位移跨度达一个周期。三个不重叠块的候选 D 依次为 3.583、3.615、2.299（10⁻⁵ cm²/s），末块低于中位数 35.8%，超过协议容差。切换发生在第三块内部，无法单独归因于设备。

[逐项检查](../results/recheck/mace700-tail/evidence/diagnostics.json) · [局部配位](../results/recheck/mace700-tail/evidence/local.csv)

1729 不纳入成组结果。其余两条原 100 ps 结果暂保留，按协议需要整组延长复核。

## 延长至 200 ps 的单种子判定

[完整质控](../results/mace700_extension_qc/qi_zig2_700K_mace_1729/production_qc.json)显示均温 700.06 K，框架相干度 0.662，未见持续换邻，20 段中 15 段达到长程位移要求。三个分块指数为 0.946、0.894、1.032。[逐段复算](../results/recheck/mace700-long/segments1729.csv)显示第一半分块未通过，第二半通过。200 ps 主窗 20–50 ps 的 D 为 3.591×10⁻⁵ cm²/s，固定窗 10–25 ps 为 3.558×10⁻⁵ cm²/s。[直接求和](../results/recheck/mace700-long/direct1729.csv)对八个延迟处的总 MSD 和方向分量复核，最大绝对差 1.28×10⁻¹³ Å²。按协议该种子延长后通过，等其余两条同长度结果齐备后再评估整组。

![切分与时长诊断](../results/recheck/mace700-long/boundary1729.svg)

[分块最大偏差](../results/recheck/mace700-long/duration1729.csv)随生产时长从 100 到 200 ps 每隔 25 ps 分别为 35.8%、34.4%、17.0%、32.6%、22.9%。通过状态发生反转，不能将全长通过视作任意时间区间均稳定。

[边界诊断](../results/recheck/mace700-long/boundaries1729.csv)按生产时间计，菱形为 95.5 ps 的设备切换，方形为 100 ps 的延长起点，圆点为 60–140 ps 内间隔 5 ps 的其余 16 个对照位置。只排除严格跨过切分点的位移，按各段每个延迟可用的时间原点数加权。只排除设备切换、只排除延长边界、同时排除两处时，主窗 D 分别改变 +11.82%、+10.69%、+11.55%。单个对照切分的范围为 −17.86% 至 +15.32%。未发现设备切分比其他切分更极端，无法据此排除设备差异。不同切分共享轨迹，不能作独立统计推断。

在分析环境重建图和诊断数据可执行以下命令。

```bash
w=results/recheck/mace700-long
python -m scripts.extension_review --model mace --temperature 700 1729 > "$w/segments1729.csv"
python -m scripts.migration_boundary > "$w/boundaries1729.csv"
python -m scripts.duration_blocks results/recheck/batch48/qc results/mace700_extension_qc/qi_zig2_700K_mace_1729/production_qc.json > "$w/duration1729.csv"
python -m scripts.plot_migration_boundary
```

## 2718 的完整延长轨迹

[前后半段与全程](../results/recheck/mace700-long/segments2718.csv)均无持续换邻，框架相干度为 0.658、0.669、0.663。后半段第二块指数为 0.752，单独检查未通过。全程三块指数为 0.945、0.931、0.870，最大分块偏差为 23.0%，全程通过。主窗 D 为 3.027×10⁻⁵ cm²/s，固定窗为 2.971×10⁻⁵ cm²/s。[时长诊断](../results/recheck/mace700-long/duration2718.csv)中 150 ps 曾出现分块偏差 36.2%，100、125、175、200 ps 均通过。

该种子的设备切换点与延长起点重合。[去除跨过生产期第 100 ps 的位移对](../results/recheck/mace700-long/cross_2718.csv)后，主窗估计改变 −12.8%，固定窗改变 +2.46%。与 1729 的主窗变化方向相反，不能从两条轨迹推断系统性设备偏差。运行 `python -m scripts.crossing_review --temperature 700 2718` 可重建该表。

## 第 53 批整组判读

[3141](../results/recheck/mace700-long/segments3141.csv) 在两段均使用 CUDA，后半段第一块指数 0.676 未通过。合并 200 ps 后三块指数 0.895、0.862、0.923，框架相干度 0.663，未检测到持续换邻。主窗 D 为 3.165×10⁻⁵ cm²/s。[去掉跨界位移对](../results/recheck/mace700-long/cross_3141.csv)后主窗增加 14.71%。即使没有切换设备，切分位置也会影响估计。[150 ps 截断](../results/recheck/mace700-long/duration3141.csv)时分块偏差曾达到 51.6%，全程为 11.3%。按预设全程条件通过。

三条轨迹均在 200 ps 通过，按每个种子仅计一次的原则替代 100 ps 基线。三条轨迹都至少有一个半段未通过分块检查，保留此限制。
