# 2026-12-15 迁移后复核

[隔离目录](../results/recheck/) 保留重建清单、数值 QC、seed.csv、channel_diagnostics.csv、beta_sublattice.csv、local.csv、reviews.csv 及 reviewed/。原始快照不变。这里只做阶段复核。

## 900 K Zig_2 CHGNet 1729

平均 898.34 K，三段对数斜率 0.9195、1.1191、0.9932。20 个 Li 均至少跨一个晶格周期，17 个至少跨两个，10 ps 位移达到 5 Å 的平均比例 71.5%。方向分解与总 D 相符。相干保持 0.3835，接近 0.35 警戒线，20 ps 骨架 MSD 2.94 Å²。未见持续换邻，100 帧 P、Ge 初始四邻保留率均 100%，P 转角中位数 49.25°。按既定判据仅列单种子 D 1.1561×10⁻⁴ cm²/s。后续种子须复查骨架运动。无双种子误差或 Ea。

## β 相 M3GNet

六条均触发相干保持警报，暂缓全部稳定相 D。548 K 两个完整生产段按 1729、2718 排列，相干保持 0.04825、0.04847，20 ps 的 P 中心 MSD 为 4.19、5.85 Å²，S 总 MSD 为 12.55、14.26 Å²。16 个 P 中跨度至少 5 Å 的分别有 4、7 个。P 四邻均保留，旋转角中位数为 141.1°、127.2°。与 90 ps 截断分析分列，不据此认定相变。

## 参考核验

[Dryad v5](https://datadryad.org/dataset/doi:10.5061/dryad.j3tx95xc3) 页面和文件清单可读。467731、467733 API 返回 401，公开链接均为 403。DataCite 对 PRXEnergy.1.023003 和 ma17081810 的查询均未返回记录，不能据此排除其他档案。[Qi 附件](https://mdpi-res.com/d_attachment/materials/materials-17-01810/article_deploy/materials-17-01810-s001.zip) 与归档 SHA-256 相同。[Žguns–Yildiz 附件](https://journals.aps.org/prxenergy/supplemental/10.1103/PRXEnergy.1.023003/SM.pdf) Table S3 的 15 条零应变记录逐列核对温度、时长、三轴、示踪 D 和相对误差均一致。两套多温参考保留 B 级。

在 project-work 使用分析环境复算，先按交接第 4 节生成 results/recheck/qc 和 inventory.csv。保留已有 reviews.csv。

```bash
w=results/recheck
pdftotext -layout "$w/supp.response" "$w/supp.txt"
python -m scripts.recheck_transfer
python -m scripts.audit_seed_qc "$w/qc" > "$w/seed.csv"
python -m scripts.summarize_diffusion "$w/inventory.csv" "$w/qc" "$w/reviews.csv" results/reference/arrhenius/published_diffusion.csv "$w/rebuilt-$(date +%s)"
```

## GPU 启动与种子核验

以 results/recheck/first-audit.csv 为冻结清单，90 个计划条目中的 30 条已有检查点，包括迁移的 28 条和 GPU 新启动的 2 条。逐条从输入结构、温度、随机种子重建 Maxwell–Boltzmann 动量，使用相同的 ASE Stationary 去除平移并保持温度，再与归档首帧比较。元素顺序、晶胞、PBC、坐标及动量均通过，动量最大绝对误差为 0（ASE 内部单位）。不同模型同种子为配对初始化，不跨模型计独立重复。每条末块另核查动量、温度、三链恒温器、位置与哈希。检查点审计只检查末块恢复条件，不证明长程稳定。

使用分析环境，在 project-work 执行以下命令。每次创建新的清单，归档旧结果。汇总前再核查一次，只有通过人工或有记录的科学复核后才更新 reviews.csv。异步收集器仅生成自动 QC。

```bash
set -e
w=results/recheck
s=$(mktemp -d "$w/audit-XXXXXX")
python -m scripts.validate_campaign configs/campaign_gpu.json "$w/qc" > "$s/provenance.csv"
python -m scripts.experiment_inventory configs/campaign_gpu.json results "$s/inventory.csv"
python -m scripts.audit_initial_states "$s/inventory.csv" > "$s/initial-states.csv"
python -m scripts.audit_resume "$s/inventory.csv" > "$s/checkpoints.csv"
python -m scripts.seed_sensitivity "$w/qc" "$s/sensitivity"
python -m scripts.summarize_diffusion "$s/inventory.csv" "$w/qc" "$w/reviews.csv" results/reference/arrhenius/published_diffusion.csv "$s/tables"
```

## 固定 10–25 ps 延迟窗的时长敏感性

[全部 25 条完整轨迹](../results/recheck/sensitivity/individual.csv) 的 100 ps 候选 D 从坐标复算，与原自动 QC 的相对偏差均在 1e-8 内。逐条件保留所有正候选值，包括分块异常。11 个有重复的条件中，[两组](../results/recheck/sensitivity/groups.csv) 的最大与最小 D 之比跨越 1.5。MACE 600 K 两种子从 90 ps 的 1.674 降至 100 ps 的 1.488。CHGNet 700 K 三种子从 1.353 升至 1.595。相同的时长变化可以使判定向两个方向移动。90 ps 是同一轨迹的前缀，不能作为独立重复或用于替换 100 ps 结果。两条件按协议列入全组延长，保留原 100 ps 判定。即使比值一直低于阈值，也仍需分块和结构复核。

## 跨设备重放和 700 K 延长

[16 条 CPU 生产轨迹的验证](../results/recheck/replay.csv) 包含 7 条 MACE 和 9 条 CHGNet。按协议逐一重算末块起点和终点，并从起点恢复 10 步。32 个构型上最大每原子绝对能差为 3.34×10⁻⁶ eV，最大力分量 RMSE 与最大分量差分别为 4.80×10⁻⁵ 和 3.94×10⁻⁴ eV/Å。重放 10 步后最大坐标差 3.56×10⁻⁶ Å、动量差 8.87×10⁻⁵（ASE 单位）、温差 8.18×10⁻⁴ K。全部满足事先登记的短程排错界限。此处不推断长期轨迹逐帧一致，也不覆盖 M3GNet。

CHGNet 700 K 的三条完整 CPU 前缀分别对照归档 SHA-256 后复制至 results/extensions。每个分支的 lineage.json 指明设备边界。独立目录下第 110001 步起才是新增 CUDA 计算。1729 的第一个新保存帧与 CPU 末帧相隔 10 fs，最大原子位移 0.244 Å，温度从 670.7 K 到 727.4 K，元素和晶胞一致。检查点通过，长期稳定性仍待验证。保留原始 100 ps 的失败判定。此分支是同种子延长，不能与原表相加计数。三个种子达到 210000 步后用独立 results/extension_qc 复核 200 ps、前后各 100 ps 和固定窗，列出跨边界的敏感性。不能按结果选择性替代。

在仅可见已分配单卡的 torch 环境复核已有 10 步片段，输出路径需未使用。

```bash
python -m scripts.check_device_replay results/recheck/first-audit.csv results/recheck/replay-repeat.csv
```

## 新节点逐帧读回

[首轮冻结检查](../results/recheck/gpu-frames-1.csv) 覆盖 GPU 写入的 5550 帧，不含初始帧。逐帧确认周期性、晶胞、原子顺序、位置、动量、有限 E/F、温度与日志一致；每块检查三链状态。最大 10 fs 位移 0.4863 Å，远低于最短晶格矢量一半 4.3275 Å。用 50 fs 采样检查骨架。MACE 700 K 种子 3141 的前 20 ps 生产段相干保持中位数 0.675，CHGNet 800 K 种子 3141 的前 9.5 ps 为 0.391，CHGNet 700 K 种子 1729 延长后的前 6 ps 为 0.550。三段温度均值相对目标偏差绝对值均小于 1.3%，未见持续换邻。各段长度不同，严禁用于正式扩散比较。分析环境用 `python -m scripts.audit_gpu_frames > results/recheck/gpu-frames-$(date +%s).csv` 对每条已过平衡的轨迹复查，脚本逐条固定读取时的末块。

## M3GNet 步长与设备对照的边界

原始第零帧写入时尚未触发计算器，只有位置和动量。对齐晶胞、元素、坐标和动量后，在迁移后的两个设备上调用原版 TensorFlow 权重重算静态 E/F，保留 results/recheck/initial-*.npz。四组中每原子能差 ≤1.91×10⁻⁶ eV，力分量 RMSE ≤7.00×10⁻⁷ eV/Å、最大差 ≤3.52×10⁻⁶ eV/Å。这是新环境兼容性检查，不能当作源机初始化时实测的 E/F。复算用 tf 环境分别调用 `python -m scripts.halfstep_static cpu` 和 `python -m scripts.halfstep_static cuda`，后者仅在单卡授权环境运行；脚本排他创建输出，在干净副本中复现。分析环境运行 `python -m scripts.halfstep_review`。

900 K 种子 1729 的两个源机 CPU 试跑可在同平台比较。10–15 ps 窗内，1 fs 与 0.5 fs 的平均温度为 917.84 与 885.98 K，骨架相干保持中位数为 0.0773 与 0.0799，最长持续近邻变化为 5.0 与 4.6 ps。1 ps 延迟的骨架 MSD 为 2.94 与 3.02 Å²。半步长下仍有结构风险。该对照只覆盖一个温度和一组初始速度，不等于长期相变鉴定。

## 700 K MACE 新增正式结果（22:50 CST）

[证据目录](../results/recheck/mace700/) 中 3141 为 CUDA default，2718 为 CPU fastatomstruct。模型文件相同，平台与种子效应无法分离。新轨迹 11000 个保存步的 E/F、位置、速度和温度日志通过逐帧核对。最大 10 fs 位移 0.466 Å。生产平均温度 697.33 K。两条轨迹按 2718、3141 顺序列出，相干保持中位数 0.658、0.661，持续换邻均为 0，抽查的 100 个时刻均保持 P、Ge 的四邻。20 个 Li 中各有 18 个跨度达到至少一个晶格周期，十段内 5 Å 位移的平均比例为 30.5%、28.5%。主窗对数斜率 0.957、0.862，分块和邻窗通过。方向比 1.55、1.22。100 ps 双种子 D 比值 1.175，截断 90 ps 后为 1.139。放行这两个种子的总 D。1729 源机未满长条目不计。

### 648 K 续算边界

[两侧各 2 ps](../results/recheck/boundary-1.csv) 的 MACE 温度均值为 640.33、643.98 K，势能均值为 −4.27514、−4.27435 eV/atom。切换到 CUDA 后首次 10 fs 保存间隔的最大位移 0.452 Å，低于前段最大 0.469 Å。骨架相干保持中位数 0.347、0.352，持续换邻均为零。两侧均靠近 0.35，不根据短窗口推断结构稳定或切换引起相变。相同脚本对 CHGNet 700 K 延长种子 1729 读出两侧 708.21、710.02 K，保持 0.519、0.554。重建用分析环境 `python -m scripts.audit_boundary`。

## 800 K CHGNet 新增正式结果（23:13 CST）

[复核目录](../results/recheck/chg800/) 中 3141 的 11000 帧 E/F、温度记录、动量和坐标连续性通过。最大 10 fs 位移 0.533 Å，平均 799.53 K。主窗对数斜率 1.035，邻窗及分块通过。100 ps 与前 90 ps 固定窗候选 D 分别为 9.081 和 9.120 ×10⁻⁵ cm²/s。相干保持中位数 0.442，无持续换邻，100 帧的 P、Ge 四邻均保留。20 个 Li 均跨至少一个晶格周期，18 个跨度达两个周期，十段的 5 Å 位移平均比例为 62.5%，方向比 1.124。按原协议放行 3141。全部三种子候选值之比 1.303，含末块对数斜率 0.772 的 1729。该种子继续保留为分块不一致，仅 2718 与 3141 进入双种子误差表。需按协议追踪全组延长。此前报告中首批 800 K CHGNet 两种子四邻均保留的表述需修正，2718 的 Ge 采样保留率为 99.5%，持续变化最长 0.05 ps。

## 700 K CHGNet 第一个 200 ps 生产段

[分段结果](../results/recheck/ext1729/segments.csv) 对应种子 1729。前后各 100 ps 生产段的平均温度为 699.77、698.57 K，相干保持 0.531、0.519，无持续换邻。三块、两个半段各自三块的总 MSD 检验均通过。固定 10–25 ps 延迟窗的候选 D 为 6.532、7.620 ×10⁻⁵ cm²/s。全段同窗为 6.846×10⁻⁵，分别计算两半的 MSD 后按各延迟时间起点数合并，剔除跨边界位移对后为 7.076×10⁻⁵（+3.35%）。两半时间不同，不能将 16.7% 的候选 D 差异单独归于设备。预定 200 ps 比例主窗为 20–50 ps，候选值 6.634×10⁻⁵，对数斜率 0.976。其余种子未全部延长，保留原条件暂缓状态。分析命令为 `python -m scripts.extension_review 1729`，另两条延长达到目标并有独立 QC 后可在末尾补 2718 3141。

## 第 32 条满长轨迹后的复核

[核查目录](../results/recheck/batch32/) 中 seed.csv、channel.csv、local.csv、beta.csv 和 sites.csv 分别给出分块与离散、晶格跨度、局部四面体、骨架分解和三组固定晶位阈值结果。合并 β 续算时，先逐文件验证前缀和设备映射，再对照当前清单；原 CPU 前缀未重复计数。

- Zig_2 的 CHGNet 600 K 种子 3141 平均 599.58 K，20 个 Li 全部跨度达到一个晶格周期，P、Ge 初始四邻在 100 次采样中均保留。相干保持 0.577，三种子候选值最大最小比 1.266。全部通过。
- MACE 种子 3141 在 600 K 第二块对数斜率 0.777、D 偏离中位数 −38.9%，800 K 第一块斜率 0.766、第三块偏离 +30.9%。两者均通过结构检查，分块不合格。保留其候选值用于种子离散度检查，均不进入几何均值。
- β 相 648 K MACE 1729 平均 647.92 K，43/48 个 Li 跨度达到一周期，10 ps 长位移平均比例 42.1%，分块通过，未见持续换邻。相干保持 0.391，接近阈值。初始 P 四邻保留，0.8 Å 下晶位归属率 12.47%，三组捕获设置均显示 8d 每点平均归属高于 4b 与 4c。固定晶位的持续事件数敏感，不能用作稳健跳频。结合连续坐标分析仅列单种子 D，待重复验证。CHGNet 1729 虽通过数值检查，但相干保持 0.0665，持续换邻达 3.65 ps，低有序度在原 CPU 末段也出现，暂缓发布稳定相 D。

## 900 K 瞬时近邻与分块

MACE 1729 的 100 ps 生产段平均温度 904.45 K，相干保持 0.602。按 10 fs 保存帧追溯，在模拟时刻 82.70–83.63 ps，零基索引 20 的 Ge 最近四个 S 偏离初始集合，随后恢复。期间有两组不同的四邻，最常见集合仅占 51.1%；第四与第五近邻距离差中位数 0.493 Å。50 fs 采样得到 0.90 ps，同样越过 0.5 ps 阈值，但最常见的替代邻居不同。索引 21 的 Ge 也有 0.38 ps 的可逆变化。CHGNet 同种子最长仅 0.07 ps，50 fs 抽样把它记录为单帧。持续偏离初始四邻不意味着同一个新邻居稳定存在，更不能判定不可逆相变。MACE 的三块候选 D 为 9.007、4.055、5.351 ×10⁻⁵ cm²/s，第二块对数斜率 0.791。该条同时保留结构与分块警报，不发布 D。

[逐事件数据](../results/recheck/hot900/shell.csv) 由分析环境 `python -m scripts.shell_events results/gpu_runs/qi_zig2_900K_mace_1729 results/production/qi_zig2_900K_chgnet_1729` 生成。窗口诊断脚本 scripts.review_hot_windows 只读已经提交的 10 ps 整段，临近窗口共享端点。

### 900 K 第二条 CHGNet（第 34 条满长轨迹）

[证据](../results/recheck/batch34/) 中种子 2718 的温度均值 900.27 K，分块与邻窗通过。10 fs 下无初始四邻集合变化。100 次局部取样的 P、Ge 初始四邻均保持，P 转角中位数 31.9°。20 个 Li 均有至少一个轴向跨度达到两个周期，10 ps 长位移平均比例 74.5%，方向比 0.993。主协议生产段相干中位数 0.364，接近警戒线，20 ps 骨架 MSD 3.11 Å²。按预先锁定全段判据与结构复查结果列出该种子 D。两种子离散比 1.186。分窗敏感性表 hot.csv 显示，单独取十段 10 ps 窗，1729 与 2718 分别有 2 和 5 段的中位数低于 0.35。因此该高温结果应随结构提示同时列出，不将单窗口视为独立重复或据此延伸同机制拟合。MACE 1729 保留双重警报。

### 600 K MACE 延长首条

[1729 分段复核](../results/recheck/batch34/mace600-1729.csv) 显示，两个 100 ps 固定窗候选 D 分别为 1.629 与 2.620 ×10⁻⁵ cm²/s。200 ps 的三块候选值为 2.110、1.861、2.859 ×10⁻⁵ cm²/s，第三块偏离中位数 +35.5%，未通过。结构保持中位数 0.699，无持续换邻。低温采样不足仍是限制；原 100 ps 结果及此次延长失败分列，不将延长当作独立重复。
