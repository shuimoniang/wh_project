# 固态电解质锂离子扩散 uMLIP 基准

**第二轮更新**　[中文报告与九张图](round2/report/summary.md) · [离线结果包](round2/round2-results.zip) · [六模型对照表](round2/results/post_physics/six_models.csv) · [复现说明](round2/README.md)


## 最新结果 · 90 条主轨迹与 9 条补温轨迹

[中文总结与九张分析图](report/summary.md) · [离线 HTML，下载后打开](report/summary.html) · [作图数据与复现说明](results/post_physics/README.md) · [主实验数据表](results/stage90/README.md) · [650 K 补充实验](report/zig650.md)

99 条轨迹中有 32 条通过单种子检查，其中 27 条形成 10 组可与 AIMD 比较的扩散系数。三温活化能仍为候选结果。下图只列合格组，[排除清单](results/post_physics/excluded.csv)保留其余 72 条的诊断结果。

![扩散预测与 AIMD 对照](results/post_physics/fig4.svg)

仓库包含分析脚本、测试、图表、质检记录和派生数据。模型权重、原始模拟轨迹及大型迁移归档留在计算环境。离线报告可直接阅读，从原始坐标重算需先恢复相应输入。

### 历史预览

[第 84 条轨迹阶段的九张分析图](preview84/README.md) · [PDF 图册](preview84/atlas.pdf)

**当前优先交付**　[离线图文报告](report/summary.html) · [Markdown 总结](report/summary.md) · [更新后的任务顺序](GOAL.md) · [详细实验记录](report/final_report.md)
 
> GPU 迁移快照请先读 [交接文档](HANDOFF_GPU.md) 和 [续接任务](GOAL.md)。原始轨迹、权重和未提交改动随包保留。

这是「人工智能与材料」课程项目，比较零样本 MACE-MP-0、CHGNet、M3GNet 与 AIMD 的 Li 示踪扩散、结构保持与计算效率。目标和完整验收标准见 [GOAL_final.md](docs/GOAL_final.md)。实验进度和验收状态见下方索引。

| 内容 | 入口 |
|---|---|
| 当前阶段与证据缺口 | [STATUS](docs/STATUS.md) · [验收矩阵](docs/acceptance_matrix.csv) |
| 数据与文献 | [参考清单](data/reference_manifest.csv) · [650 K LGPS 原始 AIMD](docs/crysf_reference.md) |
| 权重、环境与端到端测试 | [软件与短测](docs/smoke_reproduction.md) |
| 运行、续跑与初步分析 | [预实验说明](docs/pilot_reproduction.md) · [协议](docs/protocol.md) |
| VASP 对照与计时 | [计时协议](docs/timing_protocol.md) |
| 矩阵与参考数值 | [第 90 批数据表与字段说明](results/stage90/README.md) · [迁移时清单](results/experiment_manifest.csv) · [文献 Arrhenius](results/reference/arrhenius/published_arrhenius.svg) |
| 结构检查与证据日志 | [逐 Gate 证据](docs/gate_log.md) |
| 报告、验收与人工复核 | [阶段研究记录](report/final_report.md) · [第 8.3 节验收](report/final_acceptance.md) · [组员交接](report/team_handoff.md) |

## 在迁移工作区复算第 88 批

在含 activate-umlip.sh 和 project-work 的工作区根目录运行。需要已迁移的轨迹、质检记录、历史快照和分析环境。每次执行都会在 results/recheck 下创建新目录，不启动 GPU 实验。

```bash
bash project-work/migration/verify_model_assets.sh
source activate-umlip.sh analysis
bash scripts/replay_report.sh 88
```

入口会核对基线和七组延长的统计表、六份历史表、四份当前复算表、两份计时表和九张核心图。另核对时长与拟合窗口分解、同种子初始动量与活化能、直接求和的逐种子 D 及成组误差共五份表。历史图保留原采样长度与批次，不能用于替代当前判定。详见[阶段报告](report/summary.md)。

## 安装分析依赖与运行测试

在仓库根目录使用 Python 3.10 创建分析环境。下列版本与集群的分析环境一致。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ase==3.26.0 numpy==2.2.6 scipy==1.15.3 \
  tidynamics==1.1.2 matplotlib==3.10.8 pymatgen==2025.6.14
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v
```

## 补齐外部数据与计算环境

| 资源 | 获取方式与放置位置 |
|---|---|
| CrySF 650 K LGPS AIMD 与 Li 位点 | 按下方命令下载固定提交的 `XDATCAR` 和 `SitesMap.dat`，校验后提取连续段。 [CrySF 原始示例](https://gitlab.bcamath.org/hacortes/crysf/-/tree/6031f4ae6f40b34bed382e43d2d79babc15653e2/examples/exampleVASP) |
| AFLOW β-Li₃PS₄ 原型 | 下载 `aflow.cif` 保存为 `data/reference/aflow_beta_li3ps4/AFLOW_LB0D.cif`。仓库已包含由此生成的位点映射和温变结构。 [AFLOW CIF](https://aflowlib.org/p/LB0D/aflow.cif) |
| Dryad 700 K CPMD 和文献补充材料 | 数据集版本、下载入口及 SHA-256 见 [参考清单](data/reference_manifest.csv) 与 [来源表](docs/sources.csv)。Dryad 的构型和采样协议与 CrySF 650 K 不同。 [Dryad v5](https://doi.org/10.5061/dryad.j3tx95xc3) |
| MACE-MP-0、CHGNet、M3GNet | 用官方 MACE-MP-0 medium 权重 `2023-12-03-mace-128-L1_epoch-199.model`，下载后通过 `--checkpoint` 指定路径。CHGNet 0.3.8 包含本项目所用 0.3.0 权重，M3GNet 0.2.4 包含 `MP-2021.2.8-EFS`。环境、权重校验、短测及可选的 fastatomstruct 2.3.0 后端见 [短测说明](docs/smoke_reproduction.md)、[证据日志](docs/gate_log.md) 和 [正式运行说明](docs/production_reproduction.md)。 [MACE 官方发布](https://github.com/ACEsuit/mace-foundations/releases/tag/mace_mp_0) |
| VASP 6.5.1 与 PAW 势 | 从有授权的 VASP 安装获取 `vasp_gam` 和 PBE PAW `POTCAR`。使用 `configs/vasp_zig2_smoke/` 的输入及 Li、Ge、P、S 顺序，运行方式见 [计时协议](docs/timing_protocol.md)。 |

在仓库根目录运行以下命令恢复 CrySF 和 AFLOW 输入。CrySF 的原始轨迹与提取后的连续段合计约 50 MiB。

```bash
set -e
crysf_dir=data/reference/crysf_lgps_650K
aflow_dir=data/reference/aflow_beta_li3ps4
crysf_url=https://gitlab.bcamath.org/hacortes/crysf/-/raw/6031f4ae6f40b34bed382e43d2d79babc15653e2/examples/exampleVASP
mkdir -p "$crysf_dir" "$aflow_dir"
curl -fL "$crysf_url/XDATCAR" -o "$crysf_dir/XDATCAR.original"
curl -fL "$crysf_url/SitesMap.dat" -o "$crysf_dir/SitesMap.dat"
curl -fL https://aflowlib.org/p/LB0D/aflow.cif -o "$aflow_dir/AFLOW_LB0D.cif"
sha256sum -c <<'EOF'
a13745678bc071a3ecfc25e9127f33182db468ddf32a562dbb9e4ad084f782ea  data/reference/crysf_lgps_650K/XDATCAR.original
dbf0ef98752ccdbe7ac5e58688644dd2234650db389fd6af2cd0da6203579823  data/reference/crysf_lgps_650K/SitesMap.dat
412111a354c931da37e687c61d6df1a3a7113ec25ab9edbd0c94083fbacf48bc  data/reference/aflow_beta_li3ps4/AFLOW_LB0D.cif
EOF
python3 -m scripts.extract_xdatcar_segment "$crysf_dir/XDATCAR.original" \
  "$crysf_dir/XDATCAR" --segment 1 --expected-step-gap 10
echo "06e99d4454aa2a8641982f6de20bc2bfad9232f62f3ec78416283f814384b7e8  $crysf_dir/XDATCAR" | sha256sum -c
```

## 结果与复现

仓库保留实验清单、CSV 表格、SVG 图、JSON 分析与运行配置、日志及短测和计时样本。可从 [正式汇总表](results/production_tables/)、[质控结果](results/production_qc/)、[预实验图](results/pilot/figures/) 和 [参考结果](results/reference/) 开始查看。

长预实验和正式模拟的 `results/pilot/*/chunk-*/`、`results/production/*/chunk-*/` 随计算持续增长，原始轨迹与恒温器检查点保存在集群项目目录。同一批历史轨迹需从集群原目录复制对应的完整运行目录。重新模拟及分析请参考 [预实验命令](docs/pilot_reproduction.md)、[正式运行与质控命令](docs/production_reproduction.md) 和 [第 90 批数据表与字段说明](results/stage90/README.md) · [迁移时清单](results/experiment_manifest.csv)。说明中记录的 `/tmp` 环境、解释器路径和 CPU 绑定需按运行机器调整。运行锁、临时分段和 Python 缓存由运行环境生成。

### 模拟原始数据完整性

[断点文件索引](results/trajectory_archive.sha256) 按 [清单](results/experiment_manifest.csv) 对同一目录去重，涵盖正式与预实验共用的轨迹、每块统计、恒温器和运行配置。完整原始文件保存在本项目所在计算节点，克隆仓库后需另行取得忽略的长轨迹。索引不提供外部下载，也不含受许可约束的 VASP 赝势或模型文件。持有原始数据时在项目根目录执行 `sha256sum --quiet -c results/trajectory_archive.sha256`。更新清单时应同步运行 `python3 -m scripts.index_trajectory_archive results/experiment_manifest.csv results/trajectory_archive.sha256`。请在更新前核验旧索引，索引自身不代替备份。
