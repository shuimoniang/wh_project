# 固态电解质 uMLIP 基准 · GPU 迁移交接

**接手入口**　解压目录 project，快照时间 2026-12-15 21:10:13 北京时间。先核验，再复制工作目录，最后把 [GOAL.md](GOAL.md) 中的任务交给新会话。项目未完成。主协议为 [最终复核版](docs/GOAL_final.md)，课程原始选题和小组计划在 docs/。快照状态以随包 results/experiment_manifest.csv、results/production_tables 和本文件为准。原报告内带时间的快照及日志记录当时的状态。

## 1　解包与验收

将压缩包和同名 .sha256 放在同一空目录，Linux 下执行。需要 GNU tar、gzip、sha256sum、Git、Bash、Python 3.10 或以上。建议预留至少 10 GB 用于解压、工作副本与短测，完整生产和 GPU 环境另行估算。

```bash
sha256sum -c umlip-gpu-transfer.tar.gz.sha256
tar -xzf umlip-gpu-transfer.tar.gz
cd project
bash migration/verify.sh
cd ..
cp -a project project-work
cd project-work
```

verify.sh 只读取科研原件，在临时目录重建清单和复算表。第一次校验失败先核实传输是否完整，禁止直接重写原始哈希。FILES.sha256 覆盖包内除自身外的文件。results/trajectory_archive.sha256 覆盖清单及 41 个运行目录的已提交块，共 18,996 项。此后工作副本变更会使初始哈希失效。保留原包。

包内直接包含源机未提交的改动、Git 忽略的长轨迹和参考数据、三套权重。迁移保留历史的方式为 migration/history.bundle，main 基线 185b698879944c76d27da6178c2f12eedaaff68e。无需 Git 即可阅读报告。若要在工作副本恢复原始历史，可在空的相邻目录执行以下操作，将已核验快照叠加到 main。避免执行强制检出覆盖当前修改。

```bash
git clone -b main project/migration/history.bundle project-git
rsync -a --exclude=.git project/ project-git/
git -C project-git status --short
```

不携带源机 Git 本地配置、远程身份、用户凭据、工具私有目录、虚拟环境、驱动、缓存、锁、未提交的 .writing-* 临时块、VASP 程序和 POTCAR。授权 VASP 重跑须另行取得本地许可与同版 PAW。历史计时所需日志已保留。migration/licenses 是软件许可副本，模型与资料的使用和再发布需分别核对 [来源表](docs/sources.csv)。本包供原研究团队内部迁移。migration/reference 中 Qi 的 ZIP 与 data/reference_manifest.csv 中哈希对应；umlip-sse-si.pdf 是 Du 等的补充材料，不能代替 Žguns–Yildiz 的 β 相依据。

## 2　当前边界

| 项目 | 本次冻结状态 |
|---|---|
| 完整矩阵 | 2 材料 × 3 模型 × 5 温度 × 3 种子。每条 1 fs，10 ps 平衡加 100 ps 生产。累计 2,929,000 / 9,900,000 步，约 29.6% |
| 90 条计划 | 25 条跑满，3 条部分完成，62 条尚未启动。跑满的 25 条中 24 条有自动 QC，1 条待处理 |
| LGPS 核心 | 三温三势双种子 17/18。另有 CHGNet 700 K 第三个种子和 900 K 首个种子。后者尚未 QC |
| β-Li₃PS₄ | M3GNet 在 498、548、648 K 各两条跑满。MACE 和 CHGNet 648 K 仅部分完成。最新 548 K 第二条需复核衍生表 |
| 逐种子结果 | 8 条可列单种子 D。3 条分块异常，2 条因同条件种子离散过大暂缓，11 条状态为结构待复核。结构和数值警报可重叠，以分列标记为准 |
| 验收 | C1、C2、C7、P3 通过，其余 7 项部分完成。模型 Ea、共同温区精度、跨材料结论和最终两轮复核尚缺 |
| 预算 | 源机初始 CPU 队列已到期。之后仅提交了两条限时收尾任务。剩余矩阵的旧 CPU 估算约 818 核时，不含额外延长。此数值不代表 GPU 预算或授权 |

### 三条未满的恢复点

| 相对运行目录 | 已提交步 | 剩余步 |
|---|---:|---:|
| results/pilot/qi_zig2_700K_mace_1729_rust | 105500 | 4500 |
| results/production/beta_li3ps4_648K_mace_1729 | 26000 | 84000 |
| results/production/beta_li3ps4_648K_chgnet_1729 | 47500 | 62500 |

每块包含 trajectory.traj、thermostat.npz 和 chunk.json。每 500 步提交一块，每 10 步写帧。首块有初帧。恢复时必须保留位置、速度、三链恒温器及步数。700 K 种子 1729 的 MACE 与 CHGNet 目录位于 pilot，映射见 configs/campaign.json，不能重复计数。源机收尾服务名 umlip-lgps-finish-20261215.service，21:00:37 启动，上限一小时。迁移包不会把活进程搬走。冻结之后的结果不在包中。

若源机仍可用，优先在源机确认服务终止后同步新增完整块。以下命令在新机 project-work 内执行，SOURCE 是已授权、可读的源项目根路径或已挂载副本。先查看 dry run，确认两侧同名既有文件哈希一致，尤其是 run.json 和分叉处的末块。若新机已经在该目录运行过或发现差异，停下并隔离两套结果，不能直接拼接。

```bash
r=results/pilot/qi_zig2_700K_mace_1729_rust
rsync -anic --exclude='.writing-*' --exclude='*.lock' "${SOURCE:?}/$r/" "$r/"
rsync -a --ignore-existing --include='chunk-*/' --include='chunk-*/*' --exclude='*' "$SOURCE/$r/" "$r/"
python -m scripts.experiment_inventory configs/campaign.json results /tmp/post-sync-inventory.csv
```

只允许同步原服务已关闭的完整块，不能将新机 GPU 结果追加到原 CPU 目录。若保留原环境，CPU 恢复须复核原 CPU 亲和性、版本、权重与后端。run_pilot 逐字段比较清单，设备、后端或核号改变会拒绝恢复。不要修改旧 run.json 来绕过检查。无法延续时，另建独立 GPU 队列并登记替代关系。

## 3　环境重建与验证

源机没有可见 GPU。版本记录见 migration/source-torch.txt 与 source-tf.txt，为关键包清单。requirements 文件是恢复起点，在目标 GPU 平台尚未实测。先用目标机器的受支持工具链准备 Python。示例以 Linux 虚拟环境为例，每个区块单独运行。分析和测试可使用与源机相同的 Python 3.10。

```bash
python3.10 -m venv ../env-analysis
source ../env-analysis/bin/activate
python -m pip install -r migration/requirements-analysis.txt
python -m unittest discover -s tests
python -m scripts.audit_resume results/experiment_manifest.csv > /tmp/audit-copy.csv
python -m scripts.recheck_published > /tmp/audit-published.csv
deactivate
```

只在调度器分配的计算节点测试，先执行 `nvidia-smi -L`，核查驱动、剩余配额和调度器分配。试跑入口要求一个可见 GPU。不要在登录节点启动 MD。先从目标平台支持的渠道安装匹配驱动的 CUDA 版 PyTorch，源机主环境版本 2.9.1+cu128。若平台已提供合适环境可复用，避免替换集群系统包。

```bash
python3.10 -m venv ../env-torch
source ../env-torch/bin/activate
# 在这里按目标驱动、平台官方说明安装 CUDA 版 PyTorch
python -c 'import torch; print(torch.__version__,torch.version.cuda,torch.cuda.device_count()); assert torch.cuda.is_available() and torch.cuda.device_count()==1'
python -m pip install -r migration/requirements-torch.txt
python -m pip check
bash migration/probe.sh mace
bash migration/probe.sh chgnet
deactivate
```

M3GNet 使用原 TensorFlow 版 MP-2021.2.8-EFS，另建环境。源版本 Python 3.13.7、TensorFlow 2.20.0、tf-keras 2.20.1。按平台安装 TensorFlow GPU 所需 CUDA 和 cuDNN，不能假设只装 tensorflow 就会识别 GPU。

```bash
python3.13 -m venv ../env-tf
source ../env-tf/bin/activate
export TF_USE_LEGACY_KERAS=1
python -m pip install -r migration/requirements-tf.txt
python -m pip check
python -c 'import tensorflow as tf; print(tf.config.list_physical_devices("GPU")); assert len(tf.config.list_physical_devices("GPU"))==1'
bash migration/probe.sh m3gnet
deactivate
```

probe.sh 校验权重，复用 50 原子 Zig_2，先 10 步预热、再计 40 步。MACE 显式读包内 .model；CHGNet 与 M3GNet 默认读取已安装软件包内的模型文件，check_weights.py 先核对安装副本与归档 SHA-256。若不一致，禁止默默换权重。核对 results/gpu_probe 下的 smoke.json 和 first_frame_check.json。后者只给初始 E/F 差异，不自动放行。数值阈值、精度、后端策略须在看生产结果前确定。确认 GPU 显存和实际执行、短程稳定、速度后，再分别给两材料测稳态成本。原 CPU fastatomstruct 路径不支持此处的 GPU 选项。

## 4　运行和结果回收

**不要原样执行** scripts/run_priority_queue.sh、scripts/supervise_campaign.sh、scripts/finish_lgps_pair.sh 或 results/resume_plan.csv。它们固定旧路径、CPU 绑定和 CUDA_VISIBLE_DEVICES=-1。无 --device cuda 时默认 CPU。65 行旧计划仅用于核对缺口。下面给出未启动条件的单任务例子，仅在用户授权、模型验证、资源核准且确认该条件没有新结果后执行。GPU 通过调度器分配一张，作业时限由调度器控制，输出目录必须独立。

```bash
source ../env-torch/bin/activate
python -m scripts.run_pilot mace data/qi_zig2_relaxed.cif \
  results/gpu_runs/qi_zig2_600K_mace_3141 --device cuda --backend default \
  --checkpoint migration/weights/2023-12-03-mace-128-L1_epoch-199.model \
  --steps 110000 --temperature 600 --seed 3141 --step-fs 1 --stride 10 --chunk 500
```

GPU 目录目前**不会自动进入**原 CPU 清单。先在独立的 campaign 配置副本中通过 production_continuations 为对应 run_id 注册相对 results 的新路径，例如 `"qi_zig2_600K_mace_3141": "gpu_runs/qi_zig2_600K_mace_3141"`。保留已有映射。替代已有条件时需另存原结果、独立质控目录和审查记录，严禁复用旧 QC；新机重新排队后核号也可能变化。以下在分析环境操作，先处理快照缺失的数值质控。临时输出保持独立，避免覆盖原表。

```bash
source ../env-analysis/bin/activate
work=$(mktemp -d)
cp -a results/production_qc "$work/qc"
python -m scripts.collect_production_qc configs/campaign.json results "$work/qc"
python -m scripts.experiment_inventory configs/campaign.json results "$work/inventory.csv"
python -m scripts.summarize_diffusion "$work/inventory.csv" "$work/qc" configs/transport_reviews.csv \
  results/reference/arrhenius/published_diffusion.csv "$work/tables"
echo "$work"
```

有 GPU 注册时将上面的 configs/campaign.json 改为对应副本。自动 QC 后还需结构和统计复核，再更新 configs/transport_reviews.csv。系统只收集已达标的完整块。旧 scripts/refresh_inventory.sh 绑定源目录布局，先在工作副本验证，不能直接用它覆盖新 GPU 注册信息。

## 5　科学结论和剩余验证

- [研究报告](report/final_report.md)、[首批复核](report/production_review.md)、[已发布表](results/production_tables/benchmark_errors.csv)。LGPS 600 K 的 MACE 与 CHGNet 相对文献读图 AIMD 误差约 +140% 和 +486%，800 K MACE 约 +144%。600 K MACE 在截断 90 ps 后种子比值超过阈值。700 K CHGNet 三种子比值 1.595，800 K 仅一个种子合格。勿选择性删除不利结果。
- 三个势在同核 700 K 短程 BO NVT 的加速比分别为 26.05、46.71、240.76（MACE、CHGNet、M3GNet），详见 [原始边界](docs/timing_protocol.md)。GPU 对 CPU 的速度比另列，不能替代同硬件计时。M3GNet 的结构风险不能解释为已证实相变。
- 参考证据分开保存。CrySF 650 K 原始 AIMD 共 199.98 ps；Qi Zig_2 是 B 级多温读图值；Dryad 700 K 原始轨迹曾遇 401/403；β 相 B 级参考采用 Green–Kubo，420–1260 ps。不可混合构型拟合或把读图误差当重复置信区间。详见 [参考清单](data/reference_manifest.csv)、[文献综述](docs/research_review.md)、[CrySF 核验](docs/crysf_reference.md)。
- [协议](docs/protocol.md) 要求核对 PBC、温度、长位移、时间块、正常扩散与结构。主窗 10–25 ps，另有邻窗和三块诊断，种子比值上限 1.5。每个有效条件目标 3 个种子。至少两模型在三个相同可信温度达到最低重复要求后再做共同温区 Ea 和 AIMD 误差，当前没有发布模型 Ea。
- 任务优先级、Gate 缺口和退出标准见 [GOAL.md](GOAL.md)、[完整目标](docs/GOAL_final.md)、[验收表](docs/acceptance_matrix.csv)、[四人交接](report/team_handoff.md)。原始模拟和初筛、最终科学放行、两轮独立复核是不同阶段。检查点可读和测试通过均不等同于项目验收。
