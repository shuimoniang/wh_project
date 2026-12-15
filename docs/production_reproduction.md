# Zig_2 优先批次运行与恢复

完整设计见 [campaign.json](../configs/campaign.json)，物理准入与筛选见 [protocol.md](protocol.md)。首批在三个温度上各启动 MACE 与 CHGNet 一条。温度、种子、绑定 CPU 如下。后续种子仍按矩阵独立验证。

| 温度 | 种子 | MACE CPU | CHGNet CPU |
|---|---:|---:|---:|
| 600 K | 1729 | 0 | 2 |
| 700 K | 2718 | 1 | 4 |
| 800 K | 1729 | 3 | 5 |

在工作区根目录使用已登记的 Python 环境。MACE 的 `MODEL_OPTIONS` 指定 `--backend fastatomstruct --checkpoint /tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model`，`PYTHONPATH` 指向 `/tmp/umlip-fastatomstruct:/tmp/umlip-torch-stack`。CHGNet 不需要额外模型选项，`PYTHONPATH` 指向 `/tmp/umlip-torch-stack`。脚本内用锁保护同条件重复启动。已有运行时观察该任务；终止后恢复使用相同参数、版本、已校验权重和 CPU。

```bash
mkdir -p results/production
destination="results/production/qi_zig2_${TEMPERATURE}K_${MODEL}_${SEED}"
remaining=$(( $(date -d '2026-12-15 21:00:00 +0800' +%s) - $(date +%s) ))
test "$remaining" -gt 0 &&
  timeout --kill-after=15s "$remaining" env FASTATOMSTRUCT_NO_TELEMETRY=1 \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 \
    CUDA_VISIBLE_DEVICES=-1 taskset -c "$CPU" python3 -m scripts.run_pilot "$MODEL" \
    data/qi_zig2_relaxed.cif "$destination" --temperature "$TEMPERATURE" --seed "$SEED" \
    --steps 110000 ${MODEL_OPTIONS:-} >> "$destination.log" 2>&1
```

600 K 和 800 K 的 MACE 第二种子 2718 依次使用 CPU 7 和 CPU 6。排队任务等待各核现有的 M3GNet 600 K 诊断与 CHGNet 650 K 原始 AIMD 对照释放锁，且要求前序达到已指定的 30000 步，启动时重新计算截止时间。未提交的最后分段不参与分析。到达资源上限后，仅在追加资源获授权的前提下修改截止时限并恢复。

正式结果统一去掉前 1000 个 10 fs 帧的平衡段。布尔状态按生产步骤、结构检查和每温度的独立重复逐项登记。不要从某个 pilot 快照覆盖正式轨迹或数值。

CHGNet 的第二种子排在各温度首个正式轨迹达到 110000 步后启动，分别为 600/800 K 的 2718 和 700 K 的 3141。MACE 的 700 K 种子 1729 已有 30 ps Rust/XLA pilot 前缀。这个可追溯前缀与正式协议的积分设置相同，预先登记为续跑源，并保留已看过前 30 ps 的事实。它排在 CPU 7 的 600 K 第二种子之后，由原目录检查点续到 110000 步，仍与种子 2718 保持独立。pilot 和正式行共用的底层轨迹只计一次。

首批检查点的近期四块中位耗时约为 MACE Rust/XLA 0.372 s/step、CHGNet 0.229 s/step。M3GNet 的同晶胞短测约 0.042 s/step。以此估算，LGPS 的 45 条 110 ps 完整矩阵约需 295 单核小时，已超过八核 24 小时的 192 单核小时上限。这一估算尚未计入 128 原子 β-Li₃PS₄、延长与诊断。600、700、800 K 的 MACE 和 CHGNet 各两个种子，从零开始约需 110 单核小时。本轮先按照前述队列完成可及的主体系重复，完整矩阵和原始验收标准见 `configs/campaign.json` 与 `docs/GOAL_final.md`。

M3GNet 在 600、700、800 K 各排两个独立种子 1729、2718，分别使用 CPU 0、1、3。每个队列等待相同温度的首条 MACE 轨迹提交第 110000 步，再按种子顺序启动，并在每个种子开跑时按同一截止时间重算可用时长。三温度均使用 Zig_2 与 M3GNet 官方 `MP-2021.2.8-EFS` 权重，从第 0 步独立启动，既有诊断轨迹另存。启动需要 [TensorFlow 环境](smoke_reproduction.md)，命令沿用上方 `--steps 110000`、相同输入与温度种子参数，不传入 MACE 后端选项。骨架标记将随完成的轨迹复核，两个种子的配位或扩散差异纳入评价。

01:24 检测到 CPU 4、5、6、7 的执行会话退出，四条任务分别保留了 6500、6500、12500、500 步完整检查点。随后用 [固定优先队列](../scripts/run_priority_queue.sh) 按原输入、亲和性和截止时间恢复。该脚本串行处理单核任务，每条以原子提交的检查点接续。在确认某核既有任务和等待队列已退出后，可用下面的命令恢复该核。运行日志记录每次接续，任务结束以目标检查点和退出状态为准。

```bash
deadline=$(date -d '2026-12-15 21:00:00 +0800' +%s)
bash scripts/run_priority_queue.sh "$CPU" "$deadline"
```

01:47 又发现执行会话同时终止，八条计算均保留完整检查点。现在由本机 `ubuntu` 用户的临时 systemd 服务 `umlip-20261215-campaign.service` 运行 [批次监督脚本](../scripts/supervise_campaign.sh)，脱离交互命令会话。每核固定队列、逐步检查点和质控收集均沿用原参数与 21:00 截止。首次服务验证得到 `ActiveState=active`、`SubState=running`，八条轨迹均重新取得运行锁。各核日志在 `results/production/cpu-*-supervisor.log`，正式模拟日志和原始检查点路径保持不变。

```bash
systemctl --user show umlip-20261215-campaign.service \
  -p ActiveState -p SubState -p RuntimeMaxUSec -p Result
```

释放的核继续执行以下任务，等待各自前序正式轨迹和计时完成。启动与恢复使用同一脚本的 `extension` 参数，保持原截止时间。β-Li₃PS₄ 先覆盖 498、548、648 K，三点横跨参考温区且各有至少三条文献 AIMD 示踪 D。648 K 是三势已跑过共同预实验的温度，因此安排三个正式模型评估。两个较低温度需要在各自轨迹核对 β 相保持。

| CPU | 前序完成后启动 |
|---|---|
| 0、1、3 | β-Li₃PS₄ M3GNet，分别为 648、548、498 K，各按 1729、2718 顺序，均从起点独立模拟 |
| 2 | Zig_2 CHGNet 700 K 第三个种子 1729，从此前已查看的 30 ps 同协议轨迹续至 110 ps，只计一次 |
| 4 | Zig_2 CHGNet 900 K 种子 1729，按固定矩阵继续拓展主体系温区 |
| 5、6 | β-Li₃PS₄ 648 K 的 CHGNet、MACE，各从种子 1729 开始 |

β-Li₃PS₄ 648 K 三势 1 ps 预实验第二个 0.5 ps 的实测步耗时约 2.951 s（MACE torch）、0.448 s（CHGNet）和 0.083 s（M3GNet）。MACE 正式批次将使用已核对权重等价的 Rust 后端，128 原子体系的实际 MD 耗时待实测。按当前本地预算，部分 β 条件预计只能提交阶段性检查点。完整条件仍需 10 ps 平衡、100 ps 生产及独立种子复核。

生产达到目标后，从现有轨迹计算质控。命令中的目录参数是实验清单记录的真实路径。结构保持和通道访问按证据复核后，再向 `configs/transport_reviews.csv` 填写结论及证据路径。

```bash
export PYTHONPATH=/tmp/umlip-torch-stack OPENBLAS_NUM_THREADS=1
python3 -m scripts.qualify_production "${RUN_DIRECTORY}" configs/campaign.json \
  "results/production_qc/${RUN_ID}"
python3 -m scripts.experiment_inventory configs/campaign.json results /tmp/umlip-latest-inventory.csv
python3 -m scripts.summarize_diffusion /tmp/umlip-latest-inventory.csv results/production_qc \
  configs/transport_reviews.csv results/reference/arrhenius/published_diffusion.csv /tmp/umlip-transport-tables
```

每条轨迹保留候选斜率。发布 D 必须通过数值质控、结构与输运复核。与 AIMD 的正式 D 误差只使用至少两个独立种子且最大 D 与最小 D 比值 ≤1.5 的条件。Ea 按两个模型都具备充分重复、与参考重叠的至少三个温度点拟合。

D 误差表同时列出绝对差、带符号相对差和绝对对数差。Qi 参考区间为图像数字化容差。β-Li₃PS₄ 参考区间取各公开重复的 Green–Kubo 分块误差区间外包络，另保留重复极值与每温度轨迹时长。Ea 偏差在相同温点计算，列出绝对误差、偏差方向、模型和参考回归斜率标准误。模型种子组合范围通过每个温度各取一个实际种子后重拟合得到，表示有限重复的敏感性。最终拟合发布前，核对入选温度的晶相与扩散机制是否相容，并说明各区间的来源。

正式温度趋势、Arrhenius 和误差图直接读取已发布的重复结果，参考和模型分别用来源给定的显示范围及种子范围。没有经认可的模型对照行时绘图命令仅输出状态，待对照行产生后再生成对应材料的图。

```bash
PYTHONPATH=/tmp/umlip-torch-stack MPLBACKEND=Agg python3 -m scripts.plot_production_transport \
  results/production_tables results/reference/arrhenius/published_diffusion.csv results/figures
```

收集进程已启动。它等待正式端点 `chunk-000110000`，逐条执行完整数值质控，在验证成功后原子提交对应 QC 目录。试验校验使用已完成的 30 ps M3GNet 种子和临时的 20 ps 生产设置，收集器成功生成 `insufficient_valid_blocks` 判定，正式表未采用该输出。可单次扫描正式完成的检查点，也可用 `--deadline` 在同一预算截止前持续观察。结构和输运的科学复核仍通过 `configs/transport_reviews.csv` 登记。

```bash
PYTHONPATH=/tmp/umlip-torch-stack OPENBLAS_NUM_THREADS=1 nice python3 -m scripts.collect_production_qc \
  configs/campaign.json results results/production_qc
```
