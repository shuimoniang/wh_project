# 第 8.3 节验收记录（进行中）

**2026-12-16 本轮结束，按要求暂停。** 主实验 90/90 条，另有 Qi Zig_2 650 K 补充实验 9/9 条。主实验纳入已有七组延长后，27 条通过逐种子检查，形成 8 组成组对照。补充实验 5 条通过，新增 2 组。未通过的轨迹和原始证据保留。 见[本轮总结及候选拟合](../report/summary.md)。三温相态与机制可比性、跨材料有效重复、两轮复核及交接仍待完成。以下阶段记录按原时间保留。

**第 90 批**　[90 条主轨迹](../results/stage90/README.md)已全部满长，三十个条件各有三个不同种子。纳入七组延长后，27 条逐种子通过，八个条件达到成组比较门槛，其中六个条件有三个合格种子。[五温同初态对照](../results/recheck/post89/fivetemps/motion.csv)覆盖第二材料全部 45 条基线轨迹。650 K 九条另列。本轮按工作区交接记录不追加延长，不启动最终两轮复核。下文为历史进度。

**第 89 批**　[主实验判定](../results/recheck/combined89/current/tables/diffusion_results.csv)已有 89 条满长，498 K MACE 3141 正在计算。573 K MACE 三条仅 2718 通过，已准备全组延长。八项成组误差与第 88 批一致。[补充组](zig650.md)已判读三条，尚未纳入配对拟合。两轮最终复核未完成。

**第 88 批数据入口**　[中文阶段总结](summary.md)与[七份数据表](../results/stage88/README.md)收录 88 条满长和两条待启动记录。旧批次仅用于追溯。活化能表区分单模型结果和配对缺口，未通过轨迹的发布值留空。

**第 88 批拟合复核**　[27 条合格轨迹](../results/recheck/direct88/seeds.csv)的 60,027 个主窗 MSD 点已从原始坐标直接求和，并重新拟合 D、验证[八组成组误差](../results/recheck/direct88/groups.csv)。在分析环境执行 `OPENBLAS_NUM_THREADS=1 python -m scripts.direct_window_audit results/recheck/combined88/current 新目录`。75 项测试通过。该专项检查不替代最终两轮独立复核。

**第 88 批**　主实验 88/90，剩余 β 相 498、573 K 的 MACE 3141。498 K 两个已完成种子均未通过分块和长程位移检查。基线 22 条通过，七组延长纳入后 27 条通过。八项误差与第 87 批一致。复算用 `python -m scripts.rebuild_snapshot 88 新目录`，再用 `python -m scripts.seed_coverage results/recheck/combined88/current/tables 新目录` 检查入选种子与误差表。70 项测试通过，两轮独立复核待完成。

**第 87 批**　主实验 87/90。CHGNet 与 M3GNet 各 30 条均已跑满，剩余三条属于 MACE。β 相 CHGNet 全部 15 条均有结构告警。573 K MACE 2718 通过单种子检查。七组延长纳入后共 27 条逐种子合格，八项成组误差与第 85 批第二版一致。650 K 补充组已完成 MACE 1729，单列在 report/zig650.md。复算使用 `python -m scripts.rebuild_snapshot 87 新目录`。独立复核未完成。

**第 85 批第二版**　主轨迹 85/90。498 K MACE 1729 分块和长程位移未通过。548 K MACE 三条延长至 200 ps，仅 1729 合格，暂不计算成组误差。七组延长已重建，八项误差不变。650 K 补充实验已启动。使用 `python -m scripts.rebuild_snapshot 85 新目录 --revision 2` 重建，下一批 advance_batch 需带 `--prior-revision 2`。67 项测试通过，独立复核待完成。

**第 84 批**　84/90 条满长。β 相 573 K 新增 CHGNet 3141 结构告警和 MACE 1729 分块不一致。548 K MACE 2718 延长后仍未通过分块检查，待 3141 完成后统一判读。基线和六组延长均已重建，八项误差与第 82 批逐字节一致，66 项测试通过。可运行 `python -m scripts.rebuild_snapshot 84 新目录` 复算。两轮独立复核仍待完成。

**第 82 批**　82/90 条满长。M3GNet 两材料共 30 条全部完成，28 条数值通过，全部有结构告警。六组延长和基线均已重建，八项误差未变。64 项测试通过。分析环境执行 `python -m scripts.rebuild_snapshot 82 新目录` 后运行 `python -m scripts.m3_full_matrix results/recheck/batch82 新目录`。需要五温各三种子的分段表，缺失时用 `python -m scripts.beta_windows --temperature 温度 --model m3gnet 1729 2718 3141` 分别重建 498、548、573、598、648 K。

**第 81 批**　81/90 条满长。LGPS 第六组延长已纳入，500 K MACE 三个种子均仅有一段满足长程位移检查。β 548、598、648 K 各九条同初态对照已重建。八项误差未变化，跨势配对 Ea 仍缺。650 K 补温等待空闲卡，接续时限见 docs/STATUS.md。分析环境复算命令如下。

```bash
out=results/recheck/reproduce81
python -m scripts.rebuild_snapshot 81 "$out"
python -m scripts.lgps_matrix 81 "$out"
python -m scripts.beta_chgnet_order results/recheck/batch81 "$out/beta_chgnet.csv"
for t in 548 598 648; do python -m scripts.beta_triplets results/recheck/batch81 "$t" "$out"; done
```

**第 77 批**　77/90 条满长。β 498 K M3GNet 3141 已从 107500 步连续恢复，三种子均有结构告警。β 598 K 九条齐备，CHGNet、M3GNet 各三条均保留结构风险，仅 MACE 两条可用于同温比较。[LGPS 500 K MACE](mace500-long.md) 1729 和 2718 延长后均未通过长程位移检查，3141 仍在运行。63 项测试通过，第 74、76、77 批的五组延长与基线已重建。双轮独立复核未完成。分析环境运行以下命令。

```bash
out=results/recheck/reproduce77
python -m scripts.rebuild_snapshot 77 "$out"
python -m scripts.beta_triplets results/recheck/batch77 598 "$out"
python -m scripts.beta_chgnet_order results/recheck/batch77 "$out/beta_chgnet.csv"
```

**第 73 批**　73/90 条满长，其中 LGPS 45/45，β-Li₃PS₄ 28/45。LGPS 原始 100 ps 通过 18 条，五组延长后通过 22 条。M3GNet 的 15 条均有结构风险，包含两条同时有数值告警。另两势共同合格温点仍只有 700、800 K。β 598 K M3GNet 三种子全有结构告警。62 项测试通过，复核未完成。分析环境用 `python -m scripts.rebuild_snapshot 73 新目录` 和 `python -m scripts.lgps_matrix 73 新目录` 重建两套结果表及逐种子对照。500 K MACE 正在延长，须整组判读后再更新。

**第 71 批**　71/90 条满长。新增 LGPS 900 K M3GNet 2718、β 498 K CHGNet 1729、598 K CHGNet 2718、648 K M3GNet 3141 均有结构风险。五组延长与基线重建匹配，八项误差表与第 67 批逐字节一致。按下列命令重建五温汇总与第二个配对种子。第 67 批的温度拟合与方向分析仍适用。

```bash
out=results/recheck/reproduce71
python -m scripts.rebuild_snapshot 71 "$out"
python -m scripts.beta_chgnet_order results/recheck/batch71 "$out/beta_chgnet.csv"
python -m scripts.beta_matched_motion results/recheck/batch71 "$out" --seed 2718
python -m scripts.m3_temperature_order results/recheck/batch71 "$out"
```

**第 67 批**　67/90 条满长，五组延长各三条，按原种子计数。新增 [600](m3600.md)、[700](m3700.md)、[800 K](m3800.md) 三条 M3GNet 结构告警。[CHGNet 800 K](chg800-long.md) 采用 1729、2718，3141 因持续换邻暂缓。成组 D 为 7.419×10⁻⁵ cm²/s，偏差 +262.1%。700 与 800 K 为两个共同 200 ps 温点，配对 Ea 仍缺。CHGNet 单模型五温 Ea 为 0.1110 eV。60 项测试通过。双轮独立复核仍待执行。

在分析环境用以下命令重建。输出文件夹需为新路径。

```bash
out=results/recheck/reproduce67
python -m scripts.rebuild_snapshot 67 "$out"
python -m scripts.m3_temperature_order results/recheck/batch67 "$out"
python -m scripts.matched_direction 67 "$out/direction"
python -m scripts.error_envelope "$out/current/tables" "$out/error_envelope.csv"
python -m scripts.chg_temperature_review "$out"
python -m scripts.chg_temperature_bounds "$out"
python -m scripts.chg_duration_fit 67 --output "$out"
```

**第 64 批**　64/90 条达到目标。新增 [β 548 K](beta548.md) 的 CHGNet 2718 与 M3GNet 3141、[β 573 K](beta573.md) 的 CHGNet 1729 均有结构风险。八项成组误差不变。[800 K CHGNet 2718](chg800-long.md) 延长后全程通过，仍待 3141。运行 `python -m scripts.rebuild_snapshot 64 新目录` 可复算基线和四组已采用的延长结果。

**第 61 批**　61/90 条满长，23 条基线轨迹需结构复查。新增 [β 548 K CHGNet 1729](beta548.md) 结构告警。四组延长与基线表重建匹配，八项误差和双种子范围均未变。60 项测试通过。分析环境执行 `python -m scripts.rebuild_snapshot 61 新目录` 重建。650 K 补温独立采集，见 docs/STATUS.md。

**800 K 延长进展**　[CHGNet 1729](chg800-long.md) 已通过 200 ps 全程检查，保留一个低有序度时段的记录。2718、3141 待完成。暂不合并到第 60 批成组表，延长不增加主轨迹数。59 项自动测试通过。

**第 60 批更新**　60/90 条满长，基线 21 条逐种子通过，22 条需结构复查。[LGPS 500 K](m3500.md)的三个 M3GNet 种子与 [β 598 K](beta598-models.md)的两个 M3GNet 种子均有结构风险。八项同温误差不变，配对 Ea 暂缺。四组延长与基线表均已独立重建比对，58 项自动测试通过。分析环境运行 `python -m scripts.lgps500_replicates results/recheck/batch60 新建空目录` 可重建 500 K 九轨迹结构对照。[双种子与参考端点敏感性](../results/recheck/rebuild60/error_envelope.csv)覆盖八组共 20 种组合。用 `python -m scripts.error_envelope results/recheck/combined60/current/tables 新文件.csv` 重建。两轮独立复核待开展。按下方第 58 批重建命令将 58 替换为 60，保留同初态分析的 batch56。

**第 58 批更新**　主轨迹 58/90，另有四组延长结果。八项同温误差，跨模型配对 Ea 仍缺。LGPS 的 M3GNet 九条全部有结构风险。[β 598 K 同初态对照](beta598-models.md)显示两势存在骨架失序，[β 548 K](beta548.md)三个 MACE 种子需延长。C3、C5、C6、P1、P2、P4 仍未完成。53 项自动测试通过，两轮独立复核仍待执行。

分析环境下执行以下命令，输出目录需为新路径。

```bash
out=results/recheck/reproduce58
python -m scripts.rebuild_snapshot 58 "$out"
python -m scripts.beta_reference_audit "$out/current" > "$out/beta_audit.csv"
python -m scripts.m3_temperature_order results/recheck/batch58 "$out"
python -m scripts.beta_matched_motion results/recheck/batch56 "$out"
python -m scripts.beta598_geometry "$out"
```

**第 54 批更新**　主轨迹 54/90。[900 K M3GNet](m3900.md) 完成，结构风险，归档前段与 CUDA 续算合计一个种子。[五温八条轨迹](../results/recheck/m3900/m3_order.csv)全部出现结构告警。八项成组误差不变。分析环境中运行 `python -m scripts.rebuild_snapshot 54 新目录` 后执行 `python -m scripts.m3_temperature_order results/recheck/batch54 新目录` 可重建。


**第 53 批更新**　主轨迹 53/90，基线 22 条逐种子通过。四组延长分支按种子替换。[当前八项误差](../results/recheck/combined53/current/tables/benchmark_errors.csv)含 [β 598 K](beta598.md) 的首项成组对照。LGPS [700 K MACE](mace700-long.md) 与 CHGNet 已统一到 200 ps，各三条通过。[500 K M3GNet](m3500.md) 有结构告警。两种材料的活化能共同温区仍不足。用分析环境执行 `python -m scripts.rebuild_snapshot 53 新目录`，再运行 `python -m scripts.beta_reference_audit 新目录/current`、`python -m scripts.matched_direction 53 新目录/direction` 和 `python -m scripts.lgps_low_order 新目录 results/recheck/batch52`。


**第 51 批更新**　主轨迹 51/90，100 ps 基线逐种子通过 21 条。[548 K MACE 2718](beta548.md) 分块与长程位移均未通过，[648 K CHGNet 2718](beta648-chgnet.md) 重现结构告警。[五温参考和晶胞复算](../results/recheck/rebuild51/beta_audit.csv)未发现不一致，β 暂无成组误差。LGPS MACE 700 K 已有两条延长通过，第三条在算，[七项成组误差](../results/recheck/combined51/current/tables/benchmark_errors.csv)暂不变。分析环境下用 `python -m scripts.rebuild_snapshot 51 新目录` 复算两套表，再执行 `python -m scripts.beta_reference_audit 新目录/current` 核对第二材料。


**第 49 批更新**　[CHGNet 500 K](lgps500.md) 三条通过，几何平均 D 为 3.495×10⁻⁵ cm²/s。[五温结果](../results/recheck/combined49/chg_duration.csv)为 0.1152 eV，仍限于单模型。主轨迹 49/90，基线逐种子通过 21 条。共同温点仍只有两个。[七项误差](../results/recheck/combined49/current/tables/benchmark_errors.csv)和基线表已重建核对。分析环境中可用 `python -m scripts.rebuild_snapshot 49 新目录` 后接 `python -m scripts.chg_duration_fit 49 --output 新目录` 复算。


**第 48 批更新**　[598 K 的 2718](beta598.md) 通过，1729 保持未通过。主轨迹完成 48/90，100 ps 基线逐种子通过 20 条。[当前七项误差](../results/recheck/combined48/current/tables/benchmark_errors.csv)与前批一致，共同温点仍仅两个。已用 `python -m scripts.rebuild_snapshot 48 新目录` 核对两套结果表。原矩阵外的 Zig_2 650 K 已预登记，不能将其与 CrySF 的轨迹合并。


**第 47 批更新**　主轨迹 47/90，100 ps 基线逐种子通过 19 条。[MACE 800 K](mace800.md) 延长后三条通过，[CHGNet 900 K](chg900.md) 第三个种子通过并保留高温警示。[MACE 500 K](lgps500.md) 三条均未通过输运检查，已排队延长。三个延长组共九条均按原种子替换，[七项成组误差](../results/recheck/combined47/current/tables/benchmark_errors.csv)仅含两个共同温点。用分析环境运行 `python -m scripts.rebuild_snapshot 47 新目录` 可复算两套结果表，已实测一致。正式共同温区活化能仍为空。


**第 45 批更新**　[548 K 首条 MACE 轨迹](beta548.md)按原判据通过，起点敏感，等待重复。主轨迹完成 45/90，[基线](../results/recheck/batch45/tables/diffusion_results.csv)逐种子通过 18 条。[延长组合](../results/recheck/combined45/current/tables/benchmark_errors.csv)仍有七项误差，共同温点不足，验收等级不变。


**2026-12-16 02:54 更新**　MACE 600 K 的两个原先入选种子在延长至 200 ps 后均未通过分块检验。[1729](../results/recheck/batch34/mace600-1729.csv) 的分块偏差超限，[2718](../results/recheck/mace600-2718.csv) 的第二块指数为 0.789，20–50 ps 主窗指数为 0.794，均低于 0.8。2718 的 10–25 ps 固定窗指数为 0.947，但不能以固定窗替换预设主窗。[第三条 3141](mace600.md) 延长后通过，只有一个有效重复。此前共同三温的 D、Ea 和误差仅保留为历史采样情景，暂缓据此排名。当前 C3、C5、C6 回到 PARTIAL，需另有满足重复和结构要求的共同温点。保留 C4 对原始轨迹、计算方法和不确定性的核验。

完整验收状态由 [验收矩阵](../docs/acceptance_matrix.csv) 逐项记录。本页追溯证据和剩余工作。首批正式轨迹仍在计算，完整验收尚未完成。

| 项目 | 状态 | 证据及待核实条件 |
|---|---|---|
| C1 真实构型 | PASS | 650 K CrySF 原始 AIMD 首帧已核对组成、原子排序、晶胞和 PBC。三种势用该构型。Dryad 700 K 入口仍受限，Qi Zig_2 另作 B 级对照。 |
| C2 零样本三势 | PASS | 原始 MACE-MP-0 medium、CHGNet 0.3.0、M3GNet MP-2021.2.8-EFS 已用同结构完成 MD 和原始 AIMD 短窗评价。MACE Rust/XLA 与原后端使用同一文件并验证 E/F/应力一致性。 |
| C3 多温度 MD | PARTIAL | 以下为历史情景，600 K 延长未通过。 [三温证据](core_three_temperatures.md)。两势各温点至少两个独立合格重复，第三势双种子结构风险经短程对照复现。P2 仍缺三重复。 |
| C4 MSD 与 D | PASS | [逐种子 MSD 与范围](summary.md#从原始轨迹复算-msd)，14 条正常扩散主窗、90 项直接求和对照、单位及周期边界测试通过。缺少 Dryad 700 K 原始 AIMD 直接比较，保留 [访问记录](transfer_review.md) 与 650 K 独立对照。 |
| C5 激活能 | PARTIAL | 以下为历史情景，600 K 延长未通过。 [共同三温拟合](core_three_temperatures.md)给出两势及同构型 B 级参考的 Ea、斜率标准误与种子范围。CHGNet 700 K 统一延长，模型排序对种子敏感。 |
| C6 AIMD 精度 | PARTIAL | 以下为历史情景，600 K 延长未通过。 [复算](../results/recheck/chg700-long/error_check.csv)通过。Qi Zig_2 B 级参考 600、700、800 K，两势六项 D 相对误差、两项 Ea 误差见[总结](summary.md)。仅 CHGNet 700 K 使用 200 ps。 |
| C7 加速 | PASS | 同核同步长 700 K 短程 NVT，VASP 4 块、每势 12 块。[边界与复算](../docs/timing_protocol.md) |
| P1 跨材料 | PARTIAL | β-Li₃PS₄ 有六套构型、15 个文献 D 和三势短试跑，尚缺跨温度正式评估。 |
| P2 重复 | PARTIAL | M3GNet 的独立种子和半步长检查已归档，其他正式重复正在按资源执行。完整标准保留为每个可执行条件 3 个独立种子。 |
| P3 机制 | PASS | 650 K 匹配轨迹已有 P/Ge–S 近邻、RDF、骨架 MSD 和相干强度分析。M3GNet 的原始骨架有序度下降与较低的 AIMD 位点归属率均在独立种子中出现。 |
| P4 复现与交付 | PARTIAL | 代码、构型、来源和早期结果已归档，四模块交接已建立。正式结果的两轮复核须在结果齐备后完成。 |

尚未宣布课程核心或原计划通过。第一轮最终复核与独立第二轮核验均待正式结果，且在此分别记录，不以现有单元测试充当整体验收。

### 迁移后 22:50 CST 复核

C3、C4、C5、C6 仍为 PARTIAL。MACE 700 K 3141 满长，已有 26 条满长及自动 QC，四项双种子 D 误差。[更新表](../results/recheck/mace700/tables/benchmark_errors.csv) 和 [MACE 描述性拟合](../results/recheck/mace700/descriptive_only.csv) 仍缺第二个模型同三温结果。M3GNet 的四组步长检查均触发结构风险。P1、P2、P4 仍待完成。其余项沿用先前证据。

23:13 CST。27 条满长且已 QC。CHGNet 800 K 新增第二条合格种子，现有 600 和 800 K 两个共同温度。[五项 D 误差](../results/recheck/chg800/tables/benchmark_errors.csv)。共同三温及第二材料评价未完成，状态不变。

2026-12-16 第 32 条满长轨迹。P1 新增 β 648 K 同种子三势对照，只有 MACE 一条通过，P2 新增 CHGNet 600 K 三条通过。两项仍 PARTIAL。[当前表](../results/recheck/batch32/tables/diffusion_results.csv)

2026-12-16 第二阶段增补。见 report/chg700-long.md 和 results/recheck/chg700-long/snapshot/tables。仅 CHGNet 700 K 改用 200 ps 后，共同 600/700/800 K 的 Ea 为 CHGNet 0.1011、MACE 0.1904、Qi 0.1900 eV。保留 batch34 等长基线、2718 前半异常及种子敏感性，暂不升级整体验收。

2026-12-16 01:54 CST。C3 与 C5 的第三势排除证据见[两个独立种子的骨架对照](../results/recheck/sulfur_registry34.csv)与[三温半步长诊断](../results/recheck/halfstep-core.csv)。两种数值设置均触发告警。保留设备与步长混杂、同构型直接 AIMD 骨架序列缺失的限制。
