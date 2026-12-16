# 当前状态

**2026-12-16 本轮结束，按要求暂停。** 主实验 90/90 条，另有 Qi Zig_2 650 K 补充实验 9/9 条。主实验纳入已有七组延长后，27 条通过逐种子检查，形成 8 组成组对照。补充实验 5 条通过，新增 2 组。未通过的轨迹和原始证据保留。 见[本轮总结及候选拟合](../report/summary.md)。三温相态与机制可比性、跨材料有效重复、两轮复核及交接仍待完成。以下阶段记录按原时间保留。

**2026-12-16 02:12 更新**　MACE 600 K 的两个原先入选种子在延长至 200 ps 后均未通过分块检验。[1729](../results/recheck/batch34/mace600-1729.csv) 的分块偏差超限，[2718](../results/recheck/mace600-2718.csv) 的第二块指数为 0.789，20–50 ps 主窗指数为 0.794，均低于 0.8。2718 的 10–25 ps 固定窗指数为 0.947，但不能以固定窗替换预设主窗。第三条尚在计算，即使通过也只有一个有效重复。此前共同三温的 D、Ea 和误差仅保留为历史采样情景，暂缓据此排名。当前 C3、C5、C6 回到 PARTIAL，需另有满足重复和结构要求的共同温点。保留 C4 对原始轨迹、计算方法和不确定性的核验。

## 当前 /goal 执行优先级（2026-12-16 用户更新，优先于下文旧顺序）

第一阶段先跑通真实数据的完整研究流程并生成中文总结报告。保留正在运行的授权 GPU 任务，优先补齐直接影响报告的缺口。串联结构与参考、三种预训练势、MD、MSD、D、Ea、AIMD 误差、效率与结构机制分析，生成可重建的核心图表和可独立阅读的报告。在报告生成前只做数据完整性、去重和避免误报所需的基本检查。已有可靠成果直接复用。对缺失、未收敛或温区不一致的项目明确标注，不等所有重复与复核结束才出报告。

第二阶段在首版总结报告交付后集中进行重复验证、敏感性分析、补充实验及两轮独立复核，更新总结、验收表与四人交接。保持第 8.3 节 C1–C7、P1–P4 的最终标准。保留原始轨迹和失败证据，不重复完整轨迹，尊重节点、配额、时限和代理限制。下文保留迁移时的详细要求与历史顺序。

 
> 本文件为源机早期记录。2026-12-15 21:10:13 的移交状态请见 [HANDOFF_GPU.md](../HANDOFF_GPU.md) 和 [冻结清单](../results/experiment_manifest.csv)。

## 2026-12-15 20:44 快照

- [矩阵](../results/experiment_manifest.csv) 已提交 2,894,500 / 9,900,000 步，21 条达到 110 ps。LGPS 三温双种子 17/18，MACE 700 K 种子 1729 已完成 101,500 步。初始预算截止 21:00。剩余计划按当前 CPU 速率估计 819.4 核时，未授权扩容。此节点无可见 GPU。
- [首批精度](../results/production_tables/benchmark_errors.csv) 已发布 MACE 600、800 K 和 CHGNet 600 K 双种子对照。CHGNet 700 K 种子分散，800 K 分块异常，M3GNet 骨架风险均保留。共同温区不足，模型 Ea 未发布。
- 同核效率复测完成，验收通过 C1、C2、C7、P3。详见 [研究报告](../report/final_report.md)。[独立数值复查](../results/direct_msd_check.csv) 已完成首批 21 条。未完成最终两轮复核。

## 早期执行记录（由历史快照保留）


2026-12-15 · 已取得 CrySF 的 650 K LGPS 原始 AIMD 三势同构型短窗对照，并锁定 Zig_2 优先批次。600、700、800 K 的 MACE 与 CHGNet 首批正式轨迹已启动，完整验收见 `docs/acceptance_matrix.csv`。

- 已完成 Qi Zig_2 弛豫构型重建、逐坐标复核和六个文献 AIMD 图点登记。数据在 `data/`，证据与复现参数见 `docs/gate_log.md`。
- Dryad 公开元数据可访问，档案下载 API 验证返回 401，网页文件入口返回 403，另有一次 GET 超时。仍需登录下载或找到合法镜像。核验成功前不赋 A 级。
- 三种模型各有 50 步短测轨迹、读回检查及单线程初步计时。VASP 同晶胞 NVT 12 步已结束，12 次 SCF 收敛。末 8 步中位数为 1.9962 s/step，4 MPI rank。初始短测与正在推进的正式批次分别归档。
- 重建了 β-Li₃PS₄ 的六套 128 原子参考晶胞，录入 Table S3 中 15 条零应变 AIMD 示踪扩散记录，保留实际平衡构型缺失的 B 级限制。
- 已验证并分析 650 K CrySF 的 13,333 帧、199.98 ps 连续 VASP AIMD。全段主窗 D 为 1.4743×10⁻⁵ cm²/s，三个时间块波动较大。三种势的同晶胞 650 K 预实验已提交。UPC 另一档案的 LGPS 多温度条目列出 650、900、1150、1400 K，文件后端返回连接失败。CrySF 650 K 对照、UPC 条目和 Qi Zig_2 数值参照分别保留。
- 三个指定权重完成 650 K CrySF 同构型短窗对照及 β-Li₃PS₄ 648 K 的 1 ps 检查。700 K Zig_2 的三势已各取得 30 ps 测试，M3GNet 有两个独立初速种子。三势尚无在该 700 K 短轨迹内同时通过全部扩散与结构判据的结果。
- 650 K M3GNet 的低骨架有序度在两个独立种子中出现。900 K Zig_2 的 1 fs 与 0.5 fs M3GNet 试跑均出现有序度下降，已另启动 600 K 诊断。650 K CHGNet 延长至目标 30 ps。
- 同权重 MACE Rust/XLA 通过静态 E/F/应力一致性检查与 30 ps 动力学试跑。新的正式轨迹按 10 ps 平衡加 100 ps 生产，停止上限为本日 21:00（Asia/Shanghai）。波次与检查点见 `results/experiment_manifest.csv`。此前 700 K 的 Rust 和 torch 轨迹单独保留。
- 六条首批正式轨迹已提交检查点。CHGNet 第二种子及 MACE 第二种子或 700 K 续跑均已按 CPU 前序准备，统一止于预算上限。生产 D 与 Ea 需通过数值和人工科学复核后发布，见 `docs/production_reproduction.md`。当前 `results/production_tables/` 已列出 90 条候选的状态。
- M3GNet 600 K 的 5–10 ps 骨架相干强度中位数约为 0.193，但此段 P–S 和 Ge–S 最近邻身份保持。该批次需进一步检查晶相与原子相对运动。650 K CHGNet 与原始 AIMD 的共同窗已增加至 4.98 ps。
- 单核 VASP 首个 Davidson 迭代曾出现段错误。提高进程栈上限后已完成 30 步，30 次 SCF 均收敛。末 20 步中位数 9.69535 s/step，三势相同核数的阶段性结果见 `docs/timing_protocol.md`。现有 50 原子短测估算完整矩阵约 815 单核小时，待生产代表性试跑复核。
- 复用 CrySF 的 24 个 Li 位点。650 K M3GNet 在三个捕获阈值下的位点归属率均偏低，两个初速度种子的后段证据一致。600 K Zig_2 诊断在 10–20 ps 保留完整的 P/Ge 四邻身份，骨架相干强度中位数为 0.324，表明骨架有序度判据与局部配位判据需同时记录。
- 600 K M3GNet 诊断已完成 30 ps，CPU 7 已接续 600 K MACE 第二种子。M3GNet 的三温度正式重复已排入首批 MACE 完成后释放的 CPU 0、1、3；不影响在其他核已安排的 MACE 或 CHGNet 第二种子。
- CPU 4–7 的执行会话退出后已按完整检查点续跑。两条 CHGNet 正式轨迹均重新提交到第 7000 步，CrySF 650 K CHGNet 到第 13000 步。统一计时复测排在 CPU 5 正式轨迹之后。正式误差表已纳入 AIMD 证据分级、绝对误差与种子敏感性；当前尚无通过生产判据的行。
- CrySF 原始 AIMD 的九个等长短窗及三个长时间块均呈 c 向斜率较高。M3GNet 的 19.98 ps 同窗位移更大且方向斜率比接近 1。CHGNet 的同构型匹配延长到 9.99 ps，Li 和骨架 MSD 均介于 AIMD 与 M3GNet 之间。短窗方向扩散和长时生产仍需单独质控。
- β-Li₃PS₄ 648 K 三势 1 ps 的 P–S 四邻全部保持。M3GNet 的 S 子晶格相干强度低、PS₄ 转角及畸变较大。已为释放的 CPU 排入 β-Li₃PS₄ 首批正式条件、Zig_2 CHGNet 700 K 第三种子与 900 K 首条轨迹，沿用同一截止时间。
- 执行会话再次终止后，八核任务与正式质控已迁入本机用户级临时服务。截止仍为 21:00（Asia/Shanghai）。阶段性同晶胞单核速度图分开报告每步与每物理 ps，并保留区块四分位范围和测量限制。
- 650 K 原始轨迹逐离子对照显示，M3GNet 两个种子的 Li 位移分布整体偏大。按各轨迹剔除位移贡献最高的五个 Li 后，两个种子的其余 Li 平均 MSD 仍约为 AIMD 的 6.6 倍。结果以 1.20 ps 短窗运动为限。

## 2026-12-15 22:03 CST nf5468

迁移后按 [复核记录](../report/transfer_review.md) 和 results/recheck/reviewed/ 继续。25/90 满长均有 QC，9 条可列逐种子值。configs/campaign_gpu.json 映射原有两项及新增 16 项，仅使用 production_candidate 计数。源机 700 K 1729 后续块未确认，不替代。GPU 使用本节点用户授权，保留两张空闲卡，未发现 sbatch/qsub/bsub。磁盘余约 321 GB。
两队列从 22:02–03 运行，根目录 checks/{mace,chgnet}-production.log，results/recheck/*production*.gpu 和 *.start/*.end。GPU 生产首个快照已提交 1500 和 500 步。每 500 步原子提交。严禁并发重启。先核对进程、目录、权限及剩余预算。下列为根目录原启动命令，恢复时 timeout 必须缩短至剩余授权时间，已满长条目从参数删除，保持相同 CPU affinity 和软件环境。先在 project-work 以分析环境运行 python -m scripts.experiment_inventory configs/campaign_gpu.json results results/recheck/current-$(date +%s).csv 生成新快照并核对。

```bash
timeout -k 30s 8h bash gpu-local.sh mace 1 production 700_3141 600_3141 800_3141 900_1729 900_2718 500_1729 500_2718 900_3141 500_3141
timeout -k 30s 9h bash gpu-local.sh chgnet 0 production 800_3141 600_3141 900_2718 500_1729 500_2718 900_3141 500_3141
```

results/recheck/budget.csv 由 python -m scripts.gpu_budget 从 gpu_inventory.csv 及两材料各四块 50 步测量生成。首块含首次求值，去掉后取三块中位，含 10 fs 采样。显存为每模型跨两材料采样峰值。剩余约 53.51 GPU 小时为按未完成步数折算，不能直接接续 CPU。若三条部分轨迹均需隔离替换，另约 1.41 GPU 小时。未计延长、重启及排队。按 24 GPU 小时复核，首批队列上限合计 17，另计诊断。无购买。C3–6、P1、P2、P4 和最终两轮仍待完成。

22:08 CST。两 GPU 队列 MACE 13000、CHGNet 7500 步，自动 QC 收集器日志 results/recheck/collector.log。已核查 30 项初始状态和恢复块，25 项测试通过。25 条完整轨迹的固定窗复算及 11 个重复条件的时长敏感性见 report/transfer_review.md。优先延长 MACE 600 K 和 CHGNet 700 K，每条件三种子各增加 100 ps，按短测新增约 4.83 GPU 小时，前提是可验证连续恢复。不得在 CPU 原目录追加 CUDA 块。无有效共同三温，暂不发布模型 Ea。

22:11 CST。16 个 CPU 检查点在 CUDA 重放通过。700 K CHGNet 三种子延长队列已启动，使用 MACE 所在 GPU，不额外占用空闲卡。两主队列上限 8+9 小时，延长按 4 小时额外保守记账，另计短测。根目录 checks/extend-700.log，首个检查点通过，见 results/recheck/extension-start-gpu.csv。早期 extension-start-audit.csv 的分钟估计混入 CPU 时间，已废弃。独立收集器配置 configs/extension_700.json，日志 results/recheck/extension-collector.log。独立分支的完整复制前缀不重复计入主矩阵。分支尚无 run.json 时，清单 0 表示尚未启动 CUDA 段。恢复前确认原进程已退出、预算仍足、对应 GPU 仍分配给本项目并保留两张空闲卡。根目录按原 4 小时截止时间恢复如下，若已超时须重新核准预算。

```bash
left=$((1797343853+14400-$(date +%s)))
if ((left>0)); then timeout -k 30s "${left}s" bash extend-700.sh >>checks/extend-700.log 2>&1; fi
```

22:13 CST。32 组参考拟合及 β 相权重敏感性见 results/recheck/windows。27 项测试通过。参考 Ea 不计入模型 C5。原始表格与主拟合判据保持不变。

22:16 CST。三条运行中轨迹的 5550 个 CUDA 保存帧已审计，见 report/transfer_review.md。六条 β 相 M3GNet 的固定晶位分析和几何体积分数对照已写入 report/final_report.md，数据在 results/recheck/beta_sites。结构风险未解除。

22:17:12 CST。两个外层会话返回 143，但宿主进程核查确认 timeout PID 1013580、1014706 及 Python PID 1013637、1014726 仍存活，GPU 3、2 上持有显存，4、5 空闲。以宿主进程、锁和新提交块为准，不得因外层会话退出重复启动。

22:19 CST。M3GNet 三项半步长敏感性诊断与 CHGNet 共用 GPU 2，原两张空闲卡保留。外层 timeout 1h，起点 1797344290。日志 ../checks/halfstep.log。确认进程终止及配额后可从根目录执行 left=$((1797344290+3600-$(date +%s))) 并仅在 left>0 时 timeout -k 30s "${left}s" bash halfstep.sh >>checks/halfstep.log 2>&1。按并发任务保守计，主队列 17h、延长 4h、诊断 1h 上限合计 22h，另计短测。半步长不纳入独立重复。归档初帧无 E/F，保留空标签；使用迁移后 CPU 和 CUDA 同坐标重算的 results/recheck/initial-*.npz。复算 900 K 的同 CPU 成对证据及后续完成的 GPU 对照用分析环境 python -m scripts.halfstep_review，先核验电子势输出及初始动量，结果随已提交块数变化。

22:41 CST。全部三条 0.5 fs GPU 诊断达到 30000 步，正常结束，独立记录在 results/gpu_halfstep。results/recheck/halfstep-complete.csv 包含 900 K CPU 对照及三项跨平台对照。四组均保留低有序度。不能重复启动 halfstep.sh。

22:50 CST。MACE 700 K 3141 满长并通过结构、通道和数值复核。26 条满长，新增结果见 results/recheck/mace700/tables。下一次汇总必须用 results/recheck/mace700/reviews.csv 或其后继版本，并用 configs/campaign_gpu.json 重新生成清单。保留原目录作为时间切片。MACE 三温描述性拟合命令 python -m scripts.mace_three_temperature。MACE 600 K 3141 正在计算。700 K 1729 未计入满长，源机结果仍待核实。

22:53 CST。新增空闲卡后，在保留两张空闲卡前提下启动 β 648 K 两条续算，已用独立副本从 MACE 26000 和 CHGNet 47500 分支，后者排队。日志 ../checks/resume-beta.log，限时 7200 s，开始于 1797346331。仅在进程已停且额度允许时，从根目录执行 left=$((1797346331+7200-$(date +%s))) 并在 left>0 时 timeout -k 30s "${left}s" bash resume-beta.sh >> checks/resume-beta.log 2>&1。最坏预留 23 GPU 小时长任务加上 0.379 半步长及短测，保守复核线仍为 24 GPU 小时。

当前唯一完整注册配置为 configs/campaign_mixed.json，在新增 CUDA run.json 前保持父目录计数，之后切换到通过逐文件验证的分支。原 configs/campaign_gpu.json 仅保留此前快照用途。原收集器仅收集纯 GPU 新种子与原始 CPU 满长条目。β 续算使用 configs/beta_resume.json 独立收集器与 results/beta_resume_qc，确认完成和来源后再合并至新 QC 快照。当前 reviews 基线 results/recheck/mace700/reviews.csv。scripts.validate_campaign 检查设备切换链条，scripts.audit_boundary 对比两侧 2 ps。28 项单测通过。

23:13 CST。27 条满长均已自动 QC，五项 D 误差，11 条逐种子值。当前基线为 results/recheck/chg800/reviews.csv、configs/campaign_mixed.json，合并时检查 results/beta_resume_qc。CHGNet 800 K 3141 合格，1729 的失败仍保留。MACE 和 CHGNet 当前均在 600 K 3141，β 相 MACE 648 K 续算和 700 K CHGNet 延长正在运行。

2026-12-16 00:53 CST。32 条满长全部 QC，当前基线 results/recheck/batch32/{inventory.csv,qc,reviews.csv,tables}，configs/campaign_mixed.json。两条 β 648 K 续算完成并独立 QC，已合并。CHGNet 700 K 2718 延长后合并分块通过，20–50 ps 候选 6.121×10⁻⁵，原首段仍分块失败。3141 尚在运行，不合并放行。MACE 延长分支使用 configs/extension_mace.json，质量控制 results/mace_extension_qc，根目录日志 checks/extend-mace.log。仅在确认任务已停、至少三卡空闲且剩余配额充足时，用 left=$((1797353476+17100-$(date +%s))) 并在 left>0 时 timeout -k 30s "${left}s" bash extend-mace.sh >>checks/extend-mace.log 2>&1。尚无额外授权，按 24 物理 GPU 小时复核。

01:15 CST。第 33 条 MACE 900 K 1729 达到 110000 步，数值分块与结构均有警报。10 fs 复核见 report/transfer_review.md。32 项单元测试通过。scripts.extension_review 兼容 600/800 K MACE（--model mace --temperature 600 或 800）；CHGNet 2718 复算与旧文件逐字节相同。新场景须保留 100 ps 表，延长三种子独立审核后方能生成新汇总。

2026-12-16 01:40 CST。首版 report/summary.md 固定 batch34。第二阶段已启动 β 648 K MACE 2718、3141 顺序补算，独占一张此前空闲卡，保留两张。根目录启动命令 timeout 7200 bash beta648.sh mace 0 beta648，日志 checks/beta648.log。全局清单使用 configs/campaign_beta648.json，新增两条的 QC 任务使用 configs/beta648_pair.json 和 results/beta648_qc，结果未计入首版。不得在作业仍存活时重启。

2026-12-16 第二阶段增补。见 report/chg700-long.md 和 results/recheck/chg700-long/snapshot/tables。仅 CHGNet 700 K 改用 200 ps 后，共同 600/700/800 K 的 Ea 为 CHGNet 0.1011、MACE 0.1904、Qi 0.1900 eV。保留 batch34 等长基线、2718 前半异常及种子敏感性，暂不升级整体验收。

2026-12-16 01:54 CST。600 K 半步长诊断已完成，根目录 halfstep600.sh 不要重复执行。results/recheck/halfstep-core.csv 三个温点各有两种设置。results/recheck/sulfur_registry34.csv 从 23 条等长轨迹得到，保留未通过种子。复算命令见 report/summary.md。

2026-12-16 01:55 CST。β-MACE 648 K 之后排入 598 和 548 K，按种子 1729、2718、3141 交替温度。两温均有零应变参考，预计 4.46 GPU 小时、约 0.65 GiB。仅当 648 K 3141 满长且有三张空闲卡时取其中一张，7 小时含等待。日志 ../checks/beta-lower.log。全局清单 configs/campaign_beta3T.json；两温 QC 从 configs/beta_lower.json 收到 results/beta_lower_qc。确认原进程已停且仍在时间范围内，从工作区根目录恢复
```bash
left=$(( $(cat checks/beta-lower.start) + 25200 - $(date +%s) ))
if (( left > 0 )); then timeout -k 30s "${left}s" bash beta-lower.sh >>checks/beta-lower.log 2>&1; fi
source activate-umlip.sh analysis
python -m scripts.collect_production_qc configs/beta_lower.json results results/beta_lower_qc
```

2026-12-16 02:26 CST。核对 timeout 进程与 GPU，0–3 正在运行，4、5 空闲。以最近每 500 步耗时和剩余步数线性估算，不含环境切换与排队，未计作已完成。MACE LGPS 约 37 万步需 2.4 h，剩余限时约 3.6 h。CHGNet LGPS 约 35 万步需 3.5 h，剩余约 4.6 h。MACE 600/800 K 延长约 36 万步需 2.5 h，剩余约 3.2 h。β 648 K 剩约 10.3 万步需 0.7 h，剩余约 1.2 h。随后 β 598/548 K 六条需约 4.5 h，含等待剩余约 6.5 h。工作区 checks 日志持续写入。β 几何分解和方法限制见 report/beta648.md，当前基线 batch36。

2026-12-16 02:28 CST。首版与后续追加记录保存在 report/summary_batch36_history.md，当前报告以 report/summary.md 为准。从项目目录执行 python3 -m scripts.export_summary（系统 Python 的 markdown-it-py 4.0.0）将四张 SVG 内嵌到 report/summary.html。原始表和附录沿用项目相对路径。

2026-12-16 02:54 CST。最新结果目录 results/recheck/combined38/current，batch38 等长清单叠加 CHGNet 700 和 MACE 600 两个完整三种子延长组。后者仅 3141 通过，当前误差表六项，正式配对 Ea 表仅表头。复算见 report/mace600.md。MACE 800 K 1729 延长正在计算。后续应在新主轨迹清单上重新应用既有完整延长组。

2026-12-16 02:55 CST。第二阶段 β 548/598/648 K 补齐三势主矩阵。以 configs/campaign_beta_models.json 为最新全局清单。configs/beta_follow_{0,1}.txt 共 13 项，已与 results/recheck/beta-follow-start.csv 的 90 项对照，恰为该温区 8 条 CHGNet 和 5 条 M3GNet 未启动条目。原有 MACE 队列不变。两组等待本次 nf5468 运行的 MACE 主队列和延长队列各自结束，并仅在至少三张空闲卡时取一张，组间设备锁互斥。每组限时 10 h 含等待，开始 1797360931，预计实际占用 7.19 和 6.66 GPU h。每 500 步存档。完成时写入 results/beta_follow_qc，需另做科学判读。只在同一节点原队列已停、仍有剩余时间时，从工作区根目录按实际中断的组号恢复。两组日志 checks/beta-follow-{0,1}.log。新节点不能复用等待标识。

```bash
group=0
left=$(( $(cat checks/beta-follow.start) + 36000 - $(date +%s) ))
if (( left > 0 )); then timeout -k 30s "${left}s" bash beta-follow.sh "$group" >>"checks/beta-follow-$group.log" 2>&1; fi
```

03:10 CST。β 648 K MACE 3141 满长，结构风险，三条仅一条通过。batch39 为等长清单，combined39/current 计入两个已完成延长组。仍有六项成组对照，没有共同 Ea。β 598 K MACE 1729 已实际写入检查点。后续新增 GPU 任务使用 configs/campaign_beta_models.json。

03:15 CST 全矩阵。最新主配置 configs/campaign_all90.json。新机未提供 SOURCE 挂载，源机是否另有新增块未知。700 K MACE 1729 从 pilot/qi_zig2_700K_mace_1729_rust 第 105500 步重放通过，在 gpu_runs/qi_zig2_700K_mace_1729 独立副本续算。严禁拼接源机后续或重复计数。900 K M3GNet 1729 已核对 pilot 归档 181 文件并通过 GPU 重放，见 results/recheck/replay-m3gnet900.csv，切换点 30000 步，排队时只补 80000 步。

M3GNet 13 条等待 CHGNet 主队列结束，预计 5.63 GPU 小时，任务表 configs/m3_pending.txt，结果 results/m3_pending_qc。β 498、573 K 各三条 MACE、CHGNet 分别等待 M3GNet 队列和 β 548/598 K 队列末项 QC，约 4.46 和 8.43 GPU 小时，清单 configs/remaining_{mace,chgnet}.txt，结果 results/remaining_qc。接续时再选空闲卡，每任务独占单卡并留两张。等待也计入 10 h 和 15 h 外层限时。以下仅用于在当前节点确认对应进程已结束后按原时限恢复。按需要单独执行对应命令。

```bash
left=$(( $(cat checks/m3-pending.start) + 36000 - $(date +%s) ))
if (( left > 0 )); then timeout -k 30s "${left}s" bash m3-pending.sh >>checks/m3-pending.log 2>&1; fi
model=chgnet
left=$(( $(cat checks/beta-remaining.start) + 54000 - $(date +%s) ))
if (( left > 0 )); then timeout -k 30s "${left}s" bash beta-remaining.sh "$model" >>"checks/remaining-$model.log" 2>&1; fi
```

03:18 CST。batch40 计入 700 K MACE 1729 与 900 K M3GNet 的 30000 步归档前缀。前者补齐 4500 步后分块不一致，后者等待 GPU 队列。combined40/current 合并既有两组延长，六项误差不变。新机不再重启 700 K MACE 1729 主轨迹。下一步检查 500 K 第二种子和 800 K 延长组。

03:27 CST。batch41 纳入 LGPS 500 K MACE 2718，数值未通过，combined41/current 的六项误差不变。用 scripts.advance_batch 传入上个 batch 目录、新冻结清单和逐条判读 CSV（格式见 results/recheck/low500/decision41.csv）。已纳入的延长组由上次 combined 目录内 groups.json 继承。新增经判读的三种子延长组可用 --group 参数依次给出相对 results/recheck 的清单、相对项目根的 QC 目录、相对 results/recheck 的判读文件。不要复用已有批次输出。

700 K MACE 三条已建立独立 110000 步副本。1729 为混合设备前缀。根目录 extend-mace700.sh 队列等待，限时含等待 12h，实际计算最多 3h。QC 为 results/mace700_extension_qc。原进程确认终止且仍在限时内方可恢复。完成后再复算。
```bash
left=$(( $(cat checks/extend-mace700.start) + 43200 - $(date +%s) ))
if (( left > 0 )); then timeout -k 45s "${left}s" bash extend-mace700.sh >>checks/extend-mace700.log 2>&1; fi
source activate-umlip.sh analysis
python -m scripts.collect_production_qc configs/extension_mace700.json results results/mace700_extension_qc
python -m scripts.extension_review --model mace --temperature 700 1729 2718 3141
```

03:45 CST。batch42，combined42/current。500 K CHGNet 两个独立重复均通过，成组误差增加至七项。两模型共同温度仍为 700/800 K。results/recheck/combined42/chg_temperature.csv 只用于五温单模型敏感性。MACE 800 K 种子 1729 合并通过，后半段分块不足，详见 report/mace800.md。未将其与 100 ps 种子混算。

03:57 CST。batch43 及 combined43/current 合并 β 598 K MACE 1729，单项长程位移不足，事后扫描不能替代原判定。report/beta598.md 记录 1000 种起点。七项误差与 combined42 一致，五温 CHGNet 敏感性图仍引用 combined42。β 548 K 已写入首批检查点。

### 2026-12-16 04:23 nf5468

CHGNet 800 K 三个种子结构通过，1729 分块超限。按协议统一延至 200 ps。父清单在 results/recheck/chg800-long/provenance.csv，两个 CPU 父段已核对回放记录，3141 为 CUDA。已复制并逐文件核对三个 110000 步前缀。等待 MACE 700 K 最后一条 QC 及至少三张空闲卡，选第三张起可锁定的卡。估计需约 3.3 GPU 小时，实际执行限 5 小时，含等待限 17 小时。仅在确认原进程终止且未完成后从工作区根目录恢复，使用原分支。

```bash
timeout -k 45s 17h bash extend-chg800.sh >>checks/extend-chg800.log 2>&1
source activate-umlip.sh analysis
OPENBLAS_NUM_THREADS=1 python -m scripts.collect_production_qc configs/extension_chg800.json results results/chg800_extension_qc --deadline $(($(date +%s)+63000))
python -m scripts.extension_review --model chgnet --temperature 800 1729 2718 3141
```

### 2026-12-16 05:00 nf5468

LGPS MACE 500 K 的 1729、2718、3141 均通过结构检查，但分块或主窗和长程位移不足。已核对并复制三条 110000 步轨迹至独立分支，见 results/recheck/mace500-long/provenance.csv。等待 CHGNet 800 K 延长 3141 QC 且至少三张空卡，保留前两张。预计约 2.2 GPU 小时，限 3 小时，含等待 21 小时。仅确认旧进程结束且尚有缺口后从工作区根目录恢复。原轨迹不改。

```bash
timeout -k 45s 21h bash extend-mace500.sh >>checks/extend-mace500.log 2>&1
source activate-umlip.sh analysis
OPENBLAS_NUM_THREADS=1 python -m scripts.collect_production_qc configs/extension_mace500.json results results/mace500_extension_qc --deadline $(($(date +%s)+77400))
python -m scripts.extension_review --model mace --temperature 500 1729 2718 3141
```

### 2026-12-16 05:09:55 CST 排程复查

nf5468 的外层 timeout 进程和四条计算进程均在，0、3 空闲。第 47 批后的 [剩余任务表](../results/recheck/queue47/budget.csv)按已提交的块核算 43 条主轨迹和 9 条已排队延长分支，合计约 61.74 GPU 小时。延长分支只计新增步，M3GNet 900 K 1729 扣除归档 30000 步。按材料和模型取正在运行的对应轨迹最近 12 块单步时间中位数，M3GNet 暂用 200 步试跑去掉首块的三块中位数。不含等待、分析或尚未决定的延长。若四卡持续工作且速度不变，约需 15.4 小时，实际受依赖和限时影响。

|队列|剩余 GPU 小时|运行限制与风险|
|---|---:|---|
|LGPS CHGNet|1.27|至 07:03，结束后放行 M3GNet|
|β MACE 548/598|3.47|至 08:55，余量小，末项质控影响后续 CHGNet|
|β follow 0、1|11.17、10.86|均至 12:55，即使立即运行也有缺口|
|M3GNet pending|5.63|至 13:12，受 LGPS 和争卡影响|
|β remaining CHGNet、MACE|14.73、5.86|至 18:13，CHGNet 预计超时，MACE 依赖 M3GNet 末项质控|
|MACE 700、CHGNet 800、MACE 500 延长|2.36、3.94、2.46|各自实际运行限 3、5、3 小时，后两组还需前组末项质控|

沿用上文各队列的截止时间和恢复命令，不以预测代替实际终止状态。若末项未通过或未产生 QC，核对对应进程和日志后处理依赖。新快照与 CPU 证据收集可按下列命令分别执行。后者使用冻结的第 47 批待办表，限时至当日 18:33，持有独占锁。只在原收集进程已退出且剩余时间充足时恢复。检查 evidence.log 中的失败条目，保留失败证据。脚本不自动写审核结论，不占 GPU。

```bash
source activate-umlip.sh analysis
out=$(mktemp -d results/recheck/estimate.XXXXXX)
python -m scripts.queue_budget "$out"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES='' python -u -m scripts.pending_evidence results/recheck/queue47 1797417229 >>results/recheck/queue47/evidence.log 2>&1
```

### 2026-12-16 05:13 CST 额外温点

详见 docs/protocol.md 末节。已核对 Zig_2 650 K 的独立读图来源。原 32 个温度组合逐项保持，额外 26 个含该温点的组合单列。9 条独立任务均从零开始，原矩阵无重叠。启动前清单、输入散列与质控日志在 results/recheck/zig650。GPU 队列从 1797369192 起限 16 小时含等待，检查 checks/zig650.log 和实际进程，CPU 收集另留半小时。此前 61.74 GPU 小时的估算未含本补充。仅同节点确认对应进程退出、有未完成项且未到期才分别恢复。

```bash
start=$(cat checks/zig650.start)
left=$((start + 57600 - $(date +%s)))
if (( left > 0 )); then timeout -k 30s "${left}s" bash zig650.sh >>checks/zig650.log 2>&1; fi
source activate-umlip.sh analysis
OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES='' python -u -m scripts.collect_production_qc configs/zig650.json results results/zig650_qc --deadline "$((start+59400))" >>results/recheck/zig650/collector.log 2>&1
```

### 2026-12-16 08:01 CST 第 58 批

主轨迹达到目标 58/90，四组延长结果独立覆盖。三份重建表 m3_order.csv、matched_motion.csv、geometry598.csv 与原表逐字节一致，输出在 results/recheck/check58。见 report/summary.html 与 report/team_handoff.md。β 548 K MACE 三条原轨迹已校验并隔离复制，等待 LGPS 500 K MACE 延长组末条质控落盘且至少三卡空闲后使用一卡补 300000 步，预计约 2.1 卡时。外层 18 小时含排队，内层 3 小时，质控另留半小时。初始清单 initial.csv 在生成延长分支运行清单前显示未启动，已有父轨迹 110000 步。start.csv 为首次配置缺字段的失败记录。

只在原任务已退出且未完成时从工作区根目录恢复。两个终端共用原始截止时间。

```bash
start=$(cat checks/extend-beta548.start)
left=$((start+64800-$(date +%s)))
if (( left > 0 )); then timeout -k 45s "${left}s" bash extend-beta548.sh >>checks/extend-beta548.log 2>&1; fi
```

```bash
start=$(cat checks/extend-beta548.start)
source activate-umlip.sh analysis
OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES='' python -u -m scripts.collect_production_qc configs/extension_beta548.json results results/beta548_extension_qc --deadline "$((start+66600))" >>results/recheck/beta548-long/collector.log 2>&1
```

三份质控齐备后，在分析环境执行
```bash
OPENBLAS_NUM_THREADS=1 python -m scripts.extension_review --model mace --temperature 548 1729 2718 3141
```

### 08:02:47 CST 剩余工作量

分析环境执行 `python -m scripts.queue_budget 新建空目录 --expanded`。本次 [逐条估计](../results/recheck/check58/budget.csv)用同材料同模型 GPU 轨迹末 12 个已提交块的每步中位耗时。剩余 32 条主轨迹、9 条延长和 9 条补温合计约 42.25 GPU 小时，未含等待、加载、质控。补温不占主矩阵名额。更新后 54 项测试通过。

β follow 0/1 各需约 5.50/5.32 GPU 小时，距离原 12:55 时限约 4.88 小时。两组末项 β 648 K CHGNet 3141、548 K CHGNet 3141 有截断风险。剩余 β CHGNet 组自身需 9.20 GPU 小时，若仍等待超过约 1 小时，也有超过原 18:13 时限的风险。先保留原进程与限时，终止后查实际连续块及进程再决定补算。M3GNet 约 4.22 GPU 小时，距原时限约 5.17 小时。延长 CHGNet 800、MACE 500、β 548 分别约 2.72、1.98、2.05 GPU 小时。650 K 补温另需约 6.75 GPU 小时，取决于空闲卡。现有 queue47 采集器仍只使用原 43 条主任务清单。

08:17 CST。第 59、60 批均已用 rebuild_snapshot 重建匹配。第 60 批误差表与第 58 批逐字节一致。β 573 K CHGNet 1729 已开始，M3GNet 队列仍存活并等待空闲卡，预计结束时间随排队推迟。第 60 批冻结时的 3 条部分完成与 27 条待启动以 inventory60.csv 为准。

### 08:48 CST 补温证据与后续质控

第 60 批后估算清单 results/recheck/forecast60/budget.csv 含 30 条未完主轨迹、8 条延长、9 条补温，合计约 39.2 GPU 小时。650 K 补温清单与 before.csv 的九条一一核对。主矩阵仍由 queue47 进程独立收集。新增补温证据目录 results/recheck/forecast60/zig650/evidence，按运行 ID 收集单轨迹 MSD、初速度、局部结构、通道、位移分段与换邻记录，不自动发布 D。60 项测试通过。仅在采集进程退出且仍有时间时恢复，时限为补温原始启动后 17 小时，含质控及 CPU 分析。命令从工作区根目录执行。

```bash
start=$(cat checks/zig650.start)
source activate-umlip.sh analysis
w=results/recheck/forecast60
OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES='' python -u -m scripts.pending_evidence "$w" "$((start+61200))" --supplemental >>"$w/zig650.log" 2>&1
```

CHGNet 800 K 另两条按 report/chg800-long.md 的命令自动收集到 results/recheck/chg800-long，需判读后再合并。

### 11:03 CST 主队列到期接续

nf5468 上核对三条外层进程 1807671、1807672、1868724。按 results/recheck/post67/budget.csv 的实测块速，11:01 时两条 β follow 与 M3GNet 队列分别还需 2.41、3.26、2.79 GPU 小时，超过剩余墙钟约 0.5、1.4、0.6 小时，尚未计入争卡。三条原时限不变。用户授权本节点留两卡，故为同一矩阵另排一次限时收尾，各自只在原截止后、原 PID 已退出、队列锁可用、末项质控尚未落盘时才从连续块接续。β follow 的绝对停止时间为 16:55:31，M3GNet 为 17:12:54，均包含等待。原任务约束、权重校验、卡锁及留两张规则继续生效。处于准备阶段的临时块不计数。每队列启动时冻结一次完整清单，保持所有原轨迹及失败证据。已核对三条等待日志 checks/*.finish.log。若原进程异常停止，先查原因，只有确认收尾进程也已结束且仍在时限内，才可从根目录按对应队列使用下列命令恢复，不刷新时限。

```bash
bash finish-lanes.sh beta-follow-0 >>checks/beta-follow-0.finish.log 2>&1
bash finish-lanes.sh beta-follow-1 >>checks/beta-follow-1.finish.log 2>&1
bash finish-lanes.sh m3-pending >>checks/m3-pending.finish.log 2>&1
```

### 13:16 CST 接续结果

核对 checks/m3-pending.finish.log 首个提交块为 107500–108000，与旧日志最后一个完整块连续，498 K M3GNet 3141 已完成并收录于第 77 批。checks/beta-follow-0.finish.log 首块为 23500–24000，648 K CHGNet 3141 继续运行。另一队列的 548 K CHGNet 3141 原先尚未启动，首块从零开始。第 77 批剩余预算约 21.43 GPU 小时，其中 650 K 约 6.75 小时，需额外空闲卡。MACE 500 K 的两个已延长种子均未通过长程门槛。500 K 已无法凑齐两个合格种子，等待第三条记录后按协议整组入表。

### 14:29 CST 第 81 批

LGPS 500 K MACE 三个种子均完成 200 ps，均仅 1/20 段达到长程位移门槛。第 81 批加入第六个延长组，八项成组误差不变。β 已完成 36/45 条基线。剩余估计见 results/recheck/rebuild81/budget.csv。

nf5468 的两条低温队列已于 13:17 核对，原外层进程 1871299、1871300，至 18:13:49。MACE 必须等待 β 573 K M3GNet 末项，六条预计约 4.51 GPU 小时，扣除等待不足以完成。已安排一次接续，先等待原 PID 退出及锁释放，完整条目自动跳过，两组均最迟 22:13:49 停。主矩阵证据采集器接续至 22:43:49。仅当对应接续进程已退出且仍在时限内，从工作区根目录恢复。

```bash
bash finish-remaining.sh remaining-mace >>checks/remaining-mace.finish.log 2>&1
bash finish-remaining.sh remaining-chgnet >>checks/remaining-chgnet.finish.log 2>&1
```

650 K 原 16 小时队列 2499637 仍在等待，至 21:13:12。14:28 尚无启动轨迹，剩余约 6.75 小时，实测计算已需 6.75 GPU 小时，另需至少 18 分钟验证空闲卡及模型加载时间。根据现有节点授权另安排一次有界接续，限 10 小时含等待，最迟 12 月 17 日 07:13:12 结束该计算队列，QC 和证据分别至 07:43、08:13。原队列不变。新任务必须在原 PID 已退出、队列锁释放且原时限结束后才读取连续块清单。仍用原 zig650.sh，每条检查五次至少四卡空闲，保留原模型、种子、参考哈希与原判据。只对未完成任务续算。若已退出且仍有剩余时间，可按需单独恢复。

```bash
bash finish-zig650.sh >>checks/zig650.finish.log 2>&1
bash collect-zig650-late.sh qc >>checks/zig650.qc.finish.log 2>&1
bash collect-zig650-late.sh evidence >>checks/zig650.evidence.finish.log 2>&1
```

### 2026-12-16 午后，650 K 剔除对照

在分析环境运行 `python -m scripts.zig650_compare results/recheck/combined82/current/tables results/recheck/post82/without650.csv`。45 条 Qi 主轨迹中 CHGNet/MACE 共同温点仅 700、800 K，其余两对无共同温点。九条补充轨迹完成并经逐条判读、汇总后，使用届时最新主表目录及新输出路径，追加 `--supplement results/recheck/zig650/current/tables`，并列展示剔除和保留 650 K 的结果。任何候选拟合仍需核查相态与机制。66 项 CPU 测试通过。

### 2026-12-16 15:58 CST 第 84 批

results/recheck/post82/decision84.csv 两条均暂缓，报告已重建。β 573 K MACE 1729 分块失败，已准备 configs/extension_beta573.json 和工作区 extend-beta573.sh，尚未启动。待三个种子齐全且结构审核通过后，在分析环境将对应批次 reviews.csv 复制为 results/recheck/beta573-long/parent_reviews.csv，运行 python -m scripts.validate_campaign configs/campaign_all90.json results/remaining_qc > results/recheck/beta573-long/provenance.csv。核实三条来源后从工作区运行 timeout -k 30s 4h bash extend-beta573.sh，独立收集 QC 到 results/beta573_extension_qc。548 K 3141 延长仍在运行。

### 2026-12-16 16:34 CST 断线后核对及第 85 批第二版

断线后核对 GPU、进程、队列与设备锁，未重复启动。results/recheck/post84/disconnect/ 留有当时的轨迹进度。85 条主轨迹对应 85 个不同目录，均已有 QC 和判读。548 K 三个种子全部延长结束，自动生成的 extension.csv 与另行重建的 verified.csv 一致。650 K 首条已启动。第 84 批报告保存在 report/summary_batch84.html。第 85 批原版六组延长保留，第二版七组，结果在 results/recheck/combined85v2/current。下一批务必使用 python -m scripts.advance_batch results/recheck/batch85 新清单 新判读 --prior-revision 2 继承七组。498 K 与 573 K 延长均待三种子齐全且结构通过后启动，按前述 573 K 方式分别执行。

### 2026-12-16 17:26 CST 第 87 批

results/recheck/post85/inventory87.csv 与 decision87.csv 经 advance_batch --prior-revision 2 纳入七组延长，rebuild87 已比对两套结果。主队列 CHGNet 完成，MACE 498 K 2718 计算中，后续 573 K 3141、498 K 3141。补充组 MACE 1729 判读为 pass/pass，见 results/recheck/zig650/decisions.csv。追加判读时保留该行。548 K 延长直接复算见 results/recheck/beta548-long/direct.csv。第 85 批网页已另存 report/summary_batch85.html。

### 2026-12-16 17:55 CST 第 88 批

results/recheck/post87/inventory88.csv 和 decision88.csv 纳入 498 K MACE 2718，88 条满长。第 88 批七组延长重建一致，results/recheck/rebuild88/coverage.csv 核对全部条件的入选种子。剩余 MACE 两条估计共 1.50 GPU 小时，650 K 余 5.37 GPU 小时，均未计等卡。17:55 只有一张卡空闲，MACE 等待，650 K CHGNet 已运行。已核实原 MACE 队列 PID 1871300 与接续 PID 4118367 同时存活，接续进程等待截止与锁释放。保留两张空闲卡的启动条件不变。

### 2026-12-16 18:25 CST 复算与队列接续

第 88 批已校验 88 份来源清单，见 results/recheck/post88/provenance.csv。scripts.released_msd 直接核对全部 27 条入选轨迹，188 个滞后时间检查点和 27 个主窗斜率通过。18:13 原队列退出后 MACE 限时接续至 22:13:49，CHGNet 主队列已完成。补充组 CHGNet 1729 完成，结构通过、分块失败，已追加到 results/recheck/zig650/decisions.csv。18:24 空卡两张，MACE 接续和 650 K 队列均在等待。650 K 后续需要单独评估 CHGNet 三种子延长，不能并入主 90 条。

### 2026-12-16 18:25 CST 同种子敏感性与补温延长准备

分析环境下创建空目录后执行 `python -m scripts.matched_initial_fit results/recheck/combined87/current 新目录` 可重建 results/recheck/paired87/{initial,matched}.csv。15 条初始动量均已复算，五温同种子 CHGNet 表观 Ea 为 0.1186 eV。650 K 两种势的方向检查见 report/zig650_uncertainty.md。72 项测试通过。

650 K CHGNet 1729 分块不一致。已备 configs/extension_chg650.json 和工作区根目录 extend-chg650.sh，未启动。三个 CHGNet 种子全满长并通过结构判读后，按下节 zig650_parents --freeze 命令保留父轨迹证据。validate_campaign 针对主矩阵固定要求 90 条，不能用于九条补充组。约需 3 GPU 小时，不计空卡等待。遵守补温队列连续五次四张空闲卡要求，限时执行。先核对是否已有同名任务，保留已有文件。

延长结果仅合入补充组，保留原 100 ps 表和主矩阵。18:25 节点仅两张空闲 GPU，主任务和补温任务均在等待。主接续进程 4118367 至 22:13，补温进程 2499637 至 21:13，已另排补温接续。

### 2026-12-16 18:26 CST 补充组延长前的来源核验

分析环境运行 `python -m scripts.zig650_parents`，已核实 CHGNet 1729，2718 和 3141 尚缺。尚未启动延长。三条均完成且结构判读通过后，核对 results/recheck/zig650/decisions.csv 并执行以下命令。补充组使用独立 QC 目录。启动前仍需核对节点、既有进程、配额与限时。

```bash
# 工作区根目录
( source activate-umlip.sh analysis && python -m scripts.zig650_parents --freeze ) &&
timeout -k 30s 6h bash extend-chg650.sh
# 三个延长段均完成后
source activate-umlip.sh analysis
export OPENBLAS_NUM_THREADS=1
w=results/recheck/chg650-long
python -m scripts.collect_production_qc configs/extension_chg650.json results results/chg650_extension_qc
python -m scripts.experiment_inventory configs/extension_chg650.json results "$w/extension.csv"
python -m scripts.extension_review --model chgnet --temperature 650 1729 2718 3141 > "$w/halves.csv"
python -m scripts.extension_offsets results/chg650_extension_qc/qi_zig2_650K_chgnet_*/production_qc.json > "$w/offsets.csv"
python -m scripts.crossing_review --model chgnet --temperature 650 1729 2718 3141
```

新入口已用 CHGNet 800 K 1729 的 200 ps 真实轨迹核对，results/recheck/post88/chg800-check.csv 与原 cross1729.csv 逐字节一致。该验证仅检验续算边界分析代码，不计入 650 K 实验。

### 2026-12-16 18:35 CST 补充组独立快照

分析环境下执行 `python -m scripts.zig650_snapshot results/recheck/zig650/reviewed2` 已核对两条满长记录，保存独立清单、判读、来源与 QC。重新执行时指定新目录。九条齐全并全部判读后才生成 tables，正式基线可用 results/recheck/zig650/baseline。78 项测试通过。第 88 批主实验全拟合窗直接求和结果见 results/recheck/direct88。

650 K 的延长组必须继续与主矩阵分开。全组判读后，依次执行以下命令，保持 baseline 与 current 可分别比较。下列第 88 批路径对应当前 LGPS 主结果，若主分析有变动则选择相应审定版本。

```bash
source activate-umlip.sh analysis
export OPENBLAS_NUM_THREADS=1
z=results/recheck/zig650
w=results/recheck/chg650-long
python -m scripts.zig650_snapshot "$z/baseline"
python -m scripts.zig650_compare results/recheck/combined88/current/tables "$z/baseline_compare.csv" --supplement "$z/baseline/tables"
# 仅在三个延长种子均完成并有独立 decisions.csv 后执行
python -m scripts.extension_snapshot "$z/baseline" "$w/extension.csv" results/chg650_extension_qc "$w/decisions.csv" "$z/current"
python -m scripts.summarize_diffusion "$z/current/inventory.csv" "$z/current/qc" "$z/current/reviews.csv" results/reference/arrhenius/published_diffusion.csv "$z/current/tables"
python -m scripts.zig650_compare results/recheck/combined88/current/tables "$z/current_compare.csv" --supplement "$z/current/tables"
```

### 2026-12-16 18:41 CST 第 88 批复现检查

从工作区根目录执行 source activate-umlip.sh analysis 后运行 bash scripts/replay_report.sh 88。独立目录 results/recheck/replay-88-0nqWi1mv 中的基线、七组延长、六份历史表、四份当前复算表及八张图均通过比对。SVG 忽略时间和生成的标识符，嵌入图像和几何数据参与比较。79 项测试通过。本次只覆盖阶段报告的核心图表，未覆盖所有交付项，不计作最终两轮独立复核。

### 2026-12-16 18:45 CST 软件来源与计时核对

bash project-work/migration/verify_model_assets.sh 从工作区根目录核验六份权重文件及三个安装包的许可文件。纠正 docs/sources.csv 和 docs/reuse_matrix.md 中 M3GNet 0.2.4 的旧许可标注，CHGNet 以随包全文为准。未修改归档许可或权重。scripts.hardware_runtime 重建四组单核匹配计时及六组 GPU 排程短测，结果在 results/recheck/post88/timing/hardware.csv。复现入口已增加两份计时表比对，results/recheck/replay-88-uC8DBRth 实测通过。80 项测试通过。阶段性检查不替代最终两轮独立复核。

### 2026-12-16 18:47 CST 时长与滞后窗口的敏感性

第 88 批共 21 条延长轨迹，逐条核对父轨迹清单和两端协议候选值，保留失败条件。以对数变化绝对值比较，16 条时长效应较大。仅作敏感性分析。在分析环境执行以下命令，新目录须为空。

```bash
out=$(mktemp -d results/recheck/duration-XXXXXXXX)
python -m scripts.duration_window_effect results/recheck/batch88 results/recheck/combined88/current "$out/duration_window.csv"
python -m scripts.plot_duration_window "$out/duration_window.csv" "$out/duration_window.svg"
cmp "$out/duration_window.csv" results/recheck/post88/duration_window.csv
```

### 2026-12-16 19:09 CST 低温主队列夜间接续

19:08 核实仅 GPU 2、5 空闲。主队列 PID 4118367 和证据收集 PID 4118716 在运行。剩余 β 相 573、498 K 的 MACE 3141 预计合计 1.50 GPU 小时，等卡时间已超过一小时，原队列到 22:13:49 为止。为保留此前授权的两张空卡且利用夜间可能释放的设备，另安排一次与补充队列同截止时间的有界接续。工作区根目录的 bash resume-beta-night.sh mace（PID 507193）及 bash resume-beta-night.sh evidence（PID 507194）已提交，不重复执行。检查日志 checks/remaining-mace.night.log 与 checks/remaining-evidence.night.log。计算与分析分别在 22:13:49、22:43:49 以后，确认原进程退出且锁释放才接续。原轨迹及质检均齐全时自动跳过，启动前核验 results/recheck/post88/night-inputs.sha256，使用原设备互斥与断点恢复逻辑。最晚 12 月 17 日 07:13:12 结束计算，07:43:12 结束证据收集。不涉及新种子或延长组，未占用额外 GPU。

### 2026-12-16 19:13 CST 第 88 批核心复现扩展

已运行 bash scripts/replay_report.sh 88，输出 results/recheck/replay-88-0k06wwpx。基线和七组延长统计一致。新增五份表逐字节一致，包括直接求和复算的 27 条轨迹与八项误差、五温种子初始动量和拟合、21 条延长轨迹的时长与窗口分解。现核对九幅 SVG 核心图。未重复运行 MD。仍未完成全部生产与最终两轮复核。

### 2026-12-16 19:43 CST 用户授权启用原预留的两张卡

已核实原等待子进程 401878、415961 仅有 sleep 子进程，在退出并释放原队列锁后启动新队列。主队列 577633（beta-card5.sh mace，checks/beta-card5.log）与补充队列 577634（zig-card2.sh，checks/zig-card2.log）最晚均至 12 月 17 日 07:13:12。主队列已写入 β 573 K MACE 3141 首个 500 步块。补充队列启动前 GPU 2 被其他进程占用，已设置空闲即运行。既有夜间接续等待同一队列锁，不会并发写入。保留原 CPU 质检及证据进程。恢复时先核实进程和锁，勿再次运行一次性切换脚本 start-two-cards.sh。

### 2026-12-16 20:31 CST 第 89 批与补充同初态检查

第 89 批七组延长在 results/recheck/post88/replay89 重建，八项误差与第 88 批逐字节一致。573 K 的三势三种子等时比较见该目录 triplets573.csv。650 K 首组三条输入与判读见 results/recheck/zig650/reviewed3，逐帧图复算见 report/zig650.md。仅一条合格，未作三势排名。

573 K 三条父轨迹均为 110000 步，初始动量复算误差为零。已核对 results/recheck/beta573-long/{provenance,parent_reviews}.csv 并在 torch 环境执行 python -m scripts.extend_mace --beta573 --prepare-only，三个独立分支已保存各自父轨迹块哈希。仅准备了已有前缀，尚无新增延长步数。CPU 质检进程已启动，等待 210000 步的完成标志，最迟 12 月 17 日 07:43:12 结束。检查 collector.log 和 .collector.lock 避免重复采集。

20:31:50 已提交限时 extend-beta573.sh，日志 checks/extend-beta573.log。权重校验通过，正在等待至少三张空闲卡，外层截至 12 月 17 日 07:13:12，内层计算最多 3 小时。该队列持有 results/recheck/beta573-long/queue.lock，请勿重复启动。

### 2026-12-16 20:56 CST 用户明确要求本轮完成后暂停，覆盖前述延长计划

本轮仅主矩阵 90 条及已排的 Qi Zig_2 650 K 九条。不要再提交 573、498、650 K 的延长实验，也不要启动完整独立复核。保留已有 21 条延长证据。20:31 提交的额外 573 K 队列仅处于等卡阶段，已确认并停止等待脚本和对应 QC 进程，保留准备文件。GPU 2、5 保持原任务，用户另授权共享 GPU 3、4，各运行 CHGNet 3141 和 M3GNet 3141，日志 checks/zig-card3.log、checks/zig-card4.log。所有任务仅至 110000 步。完成后只做必要质检和总结更新，保留未通过项。

### 2026-12-16 21:27 CST 主矩阵满长

主实验 90 条达到目标长度，90 个独立目录。results/recheck/post89/all_lengths.csv 与 inventory90.csv 一致。七组延长不增加种子数。results/stage90 七张表校验和通过。五温同初态对照由分析环境中 python -m scripts.beta_five_temperature results/recheck/batch90 新目录 生成，见 results/recheck/post89/fivetemps。15 组同初态比较均观察到锂、硫和磷的短时 MSD 按 MACE、CHGNet、M3GNet 依次上升，框架相干度依次下降。650 K 补充实验另列。按 20:56 交接记录仅作当前批次必要质检和汇总。
