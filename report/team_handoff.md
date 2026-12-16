# 四模块复核与交接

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


## 第 44 批复现入口

从工作区根目录执行以下命令，需保留原始轨迹和 QC 目录。每次使用新的输出目录。

```bash
source activate-umlip.sh analysis
export OPENBLAS_NUM_THREADS=1
out=$(mktemp -d results/recheck/replay44.XXXXXX)
python -m scripts.rebuild_snapshot 44 "$out/rebuilt" &&
python -m scripts.common_duration "$out/rebuilt/current" > "$out/ratios.csv" &&
cmp "$out/ratios.csv" results/recheck/rebuild44/ratios.csv
```

1. 结构与参考负责人核对 Zig_2 构型、温点与 B 级读图误差。
2. 模拟负责人核对 44 条基线记录及 CHGNet 700 K、MACE 600 K 两组延长分支的父轨迹。
3. 输运负责人检查 9 条原始轨迹的等时长拟合和 10 个组合，保留未通过的前段判定。
4. 汇总负责人检查七行误差、空的成组活化能表及重绘图。种子表比较仅统一 QC 路径。

本次自动重建已匹配两套结果表。重建复用冻结的 QC 与审核判定，未代替独立复核。

**2026-12-16 02:54 更新**　MACE 600 K 的两个原先入选种子在延长至 200 ps 后均未通过分块检验。[1729](../results/recheck/batch34/mace600-1729.csv) 的分块偏差超限，[2718](../results/recheck/mace600-2718.csv) 的第二块指数为 0.789，20–50 ps 主窗指数为 0.794，均低于 0.8。2718 的 10–25 ps 固定窗指数为 0.947，但不能以固定窗替换预设主窗。[第三条 3141](mace600.md) 延长后通过，只有一个有效重复。此前共同三温的 D、Ea 和误差仅保留为历史采样情景，暂缓据此排名。当前 C3、C5、C6 回到 PARTIAL，需另有满足重复和结构要求的共同温点。保留 C4 对原始轨迹、计算方法和不确定性的核验。

自动化研究产物由 Codex 生成。以下是四位成员须独立检查的内容。成员复核、签字与个人贡献由小组据实记录。课程 AI 使用与署名规则待小组确认。

| 模块 | 当前证据 | 成员需实际复核 | 答辩问题 |
|---|---|---|---|
| A · 模型与运行 | [权重与短测](../docs/smoke_reproduction.md)、[正式运行](../docs/production_reproduction.md)、[计时](../docs/timing_protocol.md) | 对照权重 SHA-256、版本和精度，检查三种 calculator 的原子排序。任选一条经批准的小任务验证续跑和随机种子，核对后端差别及计时边界。 | 为什么单步比和每 ps 比不同？MACE 更换的是哪一层，如何验证物理一致性？ |
| B · 轨迹与统计 | [分析脚本](../scripts/analyze_transport.py)、[正式 QC](../scripts/qualify_production.py)、[汇总](../scripts/summarize_diffusion.py) | 从归档轨迹复算一条 MSD，验证 3D 与方向系数的分母、单位及共同时间窗。审阅时间块与独立种子两层证据并复建表。 | 为什么近似线性的一个窗口不足以发布 D？为什么相互重叠的起点不能当独立样本？ |
| C · 材料与物理参数 | [构型与参考清单](../data/reference_manifest.csv)、[生产协议](../docs/protocol.md)、[矩阵](../configs/campaign.json) | 用 ASE 查组成、晶胞、PBC 和真实占位。核查 β-Li₃PS₄ 初始结构的温区与相稳定性，检查 NVE 步长、热浴及失序诊断。 | β-Li₃PS₄ 的确定占位来自哪里？如何区分近邻身份变化、相变和数值积分问题？ |
| D · AIMD 与机制 | [650 K 原始参考](../docs/crysf_reference.md)、[参考 Arrhenius](../results/reference/arrhenius/activation_energy.csv) | 核对发表的相、PBE、NVT、积分步与采样间隔。从原始编号复核重启分段并复算 MSD。对照径向峰位、近邻保持和方向差异，确认每一个机制判断的证据界限。 | 650 K CrySF、700 K Dryad 和 Qi Zig_2 为什么分别登记？为什么短窗中的高位移可能伴随骨架失序？ |

研究目录下可先运行以下无生产算力消耗的复核。真实生产轨迹须达到计划步数后才运行生产 QC。

```bash
export PYTHONPATH=/tmp/umlip-torch-stack OPENBLAS_NUM_THREADS=1
python3 -m unittest discover -s tests -v
python3 -m scripts.experiment_inventory configs/campaign.json results /tmp/team-inventory.csv
python3 -m scripts.reference_arrhenius data /tmp/team-reference
python3 -m scripts.analyze_transport data/reference/crysf_lgps_650K/XDATCAR \
  /tmp/team-aimd-msd --frame-dt-fs 15 --coordinates wrapped
```

各成员交回运行命令、输入版本、实际输出与偏差检查。全组再核对是否满足 [第 8.3 节验收](final_acceptance.md)。

2026-12-16 第二阶段增补。见 report/chg700-long.md 和 results/recheck/chg700-long/snapshot/tables。仅 CHGNet 700 K 改用 200 ps 后，共同 600/700/800 K 的 Ea 为 CHGNet 0.1011、MACE 0.1904、Qi 0.1900 eV。保留 batch34 等长基线、2718 前半异常及种子敏感性，暂不升级整体验收。

2026-12-16 02:03 补充。复核 Ea 时需同时呈现 report/chg700-long.md 的同种子和时长对照。只有 2718 同时通过六个模型温度条件，其 MACE 与 CHGNet 的 Ea 差仅 0.0034 eV。保留分块失败和未齐的种子，勿把成组斜率优势推广为稳定排名。

β 多温队列在 configs/campaign_beta_models.json 合并登记。已排队与已完成分开统计，按 results/beta648_qc、results/beta_lower_qc、results/beta_follow_qc 分别查找新增结果。保留 batch38 已审核条目。每个新增条件检查全部种子的分块、长位移和结构，使用 report/beta648.md 的位点与框架对照。只有满足重复门槛的同相条件可加入对照表。

第 44 批分块敏感性使用以下固定八条轨迹，复算时检查 100 和 200 ps 两端与原 QC 判定一致。

```bash
python -m scripts.duration_blocks results/recheck/batch44/qc \
  results/extension_qc/qi_zig2_700K_chgnet_{1729,2718,3141}/production_qc.json \
  results/mace_extension_qc/qi_zig2_600K_mace_{1729,2718,3141}/production_qc.json \
  results/mace_extension_qc/qi_zig2_800K_mace_{1729,2718}/production_qc.json > "$out/duration.csv"
cmp "$out/duration.csv" results/recheck/rebuild44/duration.csv
```

β-Li₃PS₄ 局部运动复算使用第 44 批的全部 11 条 β 轨迹，包含结构告警样本。

```bash
python -m scripts.beta_local_motion results/recheck/batch44/qc/beta*/production_qc.json > "$out/local_motion.csv"
cmp "$out/local_motion.csv" results/recheck/rebuild44/local_motion.csv
python -m scripts.plot_beta_local "$out/local_motion.csv"
```

### 第 47 批方向性复算

从工作区根目录执行。程序依据成组误差表与逐种子表核对共同温点，检查前段来源和方向分量，图中叉号提示至少一个方向的指数超限。

```bash
source activate-umlip.sh analysis
out=$(mktemp -d results/recheck/direction47.XXXXXX)
OPENBLAS_NUM_THREADS=1 python -m scripts.matched_direction 47 "$out/check"
cmp "$out/check/direction.csv" results/recheck/rebuild47/direction/direction.csv
cmp "$out/check/direct.csv" results/recheck/rebuild47/direction/direct.csv
```
