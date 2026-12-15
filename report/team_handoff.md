# 四模块复核与交接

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
