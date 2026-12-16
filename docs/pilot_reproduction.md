# 700 K Zig_2 预实验与连贯续跑

本轮每模型运行 6000 步，1 fs，种子 1729，每 10 步保存坐标。暂用前 2000 步作初始温控过渡检查，后 4000 步用于排查结构和输运采样。正式温控和重复长度由 Gate 3 决定。Zig_2 为路线 B 文献重建结构。Dryad 路线 A 的原始构型仍待获取。

工作区根目录下执行，依赖安装见 `docs/smoke_reproduction.md`。当前 MACE 与 CHGNet 分别绑定 CPU 3 和 2，本机 M3GNet 绑定 CPU 1。保持同样的模型文件、设备亲和性和其他参数可重启。每 500 步完整提交轨迹及 Nosé–Hoover 链的状态，随运行可读。若终止发生在一块中间，重启从最后一个完整块继续。未提交的隐藏目录保留作诊断。

```bash
env PYTHONPATH=/tmp/umlip-torch-stack OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=-1 \
  taskset -c 3 python3 -m scripts.run_pilot mace data/qi_zig2_relaxed.cif \
  results/pilot/qi_zig2_700K_mace_1729 --steps 6000 \
  --checkpoint /tmp/umlip-ref/2023-12-03-mace-128-L1_epoch-199.model
env PYTHONPATH=/tmp/umlip-torch-stack OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=-1 \
  taskset -c 2 python3 -m scripts.run_pilot chgnet data/qi_zig2_relaxed.cif \
  results/pilot/qi_zig2_700K_chgnet_1729 --steps 6000
env PYTHONPATH=/tmp/umlip-tf-legacy TF_USE_LEGACY_KERAS=1 TF_NUM_INTEROP_THREADS=1 \
  TF_NUM_INTRAOP_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=-1 \
  taskset -c 1 /home/ubuntu/miniforge3/envs/ai4m/bin/python -m scripts.run_pilot m3gnet \
  data/qi_zig2_relaxed.cif results/pilot/qi_zig2_700K_m3gnet_1729 --steps 6000
```

Zig_2 的 M3GNet 后续延长到 30 ps，使用同一命令和目录，将 `--steps 6000` 改为 `--steps 30000`。6 ps 快照的 MSD 和配位文件独立保留。

β-Li₃PS₄ 的三个模型沿用各自软件环境并分别绑定 CPU 4（M3GNet）、6（CHGNet）、7（MACE）。输入 `data/beta_li3ps4_cells/beta_li3ps4_648K.extxyz`，设置 `--temperature 648 --steps 1000`，输出目录依次为 `results/pilot/beta_li3ps4_648K_m3gnet_1729`、`results/pilot/beta_li3ps4_648K_chgnet_1729` 和 `results/pilot/beta_li3ps4_648K_mace_1729`。这些轨迹用于检查重建结构的短程表现。

β 相短测的 101 帧均保留初始 P–S 四邻身份。后 0.5 ps 的 16 个 PS₄ 四面体由周期最小镜像确定键矢量，再用 SciPy `Rotation.align_vectors` 拟合初始到瞬时的刚体旋转。表中转角及形变为同一轨迹内各帧、各中心的中位数。P/S 子晶格相干强度各自使用初始最强八个倒格矢，以自身起点归一化，按 0.1 ps 采样。

| 648 K 模型 | P 相干强度 | S 相干强度 | PS₄ 拟合转角（°） | 六个 S–P–S 内角 RMS 差（°） | 四键长度 RMS 差（Å） |
|---|---:|---:|---:|---:|---:|
| MACE-MP-0 | 0.821 | 0.620 | 10.0 | 7.15 | 0.081 |
| CHGNet | 0.708 | 0.356 | 14.3 | 8.18 | 0.080 |
| M3GNet | 0.523 | 0.085 | 32.9 | 12.09 | 0.097 |

在这一种子中，M3GNet 的 S 子晶格低相干强度伴随更大的四面体定向运动和内角改变。三组后半段平均温度为 648.3、645.9、650.7 K。现有轨迹的扩散采样不足，也缺同条件原始 AIMD 结构动态。正式平衡和生产段将复核结构变化是否持续及其温度依赖。[逐帧结果](../results/pilot/beta_li3ps4_648K_m3gnet_1729_gate3_structure/) · [正式批次](production_reproduction.md)

```bash
run=results/pilot/beta_li3ps4_648K_m3gnet_1729
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.tetrahedral_motion \
  "$run" /tmp/beta-648K-m3gnet-rotations.csv --frames 101
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.framework_order \
  "$run" /tmp/beta-648K-m3gnet-sulfur-order --stop-frame 101 --stride 10 --element S
```

β 相的固定参考位点由原始 AFLOW CIF 扩展。按 Homma 设定恢复原点，将原型中的 Li 4a 映射至 4b，扩成含 32 个 8d、16 个 4b 和 16 个 4c 候选位点的 1×2×2 晶胞。六套温变晶胞的初始 48 个 Li 坐标与 8d、4b 中心逐个吻合，4c 保持空置。图样同时保留初始未占据的 4c 用于后续轨迹分析。[原始 CIF 与位点表](../data/reference/aflow_beta_li3ps4/) · [AFLOW 数据许可](https://github.com/aflow-org/aflow_prototype_encyclopedia)

648 K 的 0.50–1.00 ps 短窗，在 0.8 Å 内的 Li 坐标归属率为 MACE 43.4%、CHGNet 19.9%、M3GNet 9.7%。三组半径和驻留设置均未得到持续跃迁。M3GNet 的 4c 位点每点平均分配离子数随捕获半径从 0.7 到 1.0 Å 变化为 0 到 0.0527。该统计衡量与固定原型中心的相容性。论文的 Bader 占据采用扩散密度分区，且对应约 500 K。两种估计需要同温长时数据和可比定义，才能用于定量占据对照。[位点灵敏度表](../results/pilot/beta_li3ps4_648K_site_coverage.csv)

```bash
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.build_beta_site_maps \
  data/reference/aflow_beta_li3ps4/AFLOW_LB0D.cif data/beta_li3ps4_cells /tmp/beta-homma-sites
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.site_hops \
  results/pilot/beta_li3ps4_648K_m3gnet_1729 /tmp/beta-homma-sites/beta_li3ps4_648K_sites.dat \
  /tmp/beta-648K-m3gnet-sites --map-structure data/beta_li3ps4_cells/beta_li3ps4_648K.extxyz \
  --frame-fs 10 --coordinates continuous --sample-fs 10 --skip-fs 500 --duration-fs 500
```

每个完成的 Zig_2 pilot 可用下列命令生成结果。轨迹为 ASE 输出的连续笛卡尔坐标，10 fs 是帧间隔。

```bash
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.analyze_transport \
  results/pilot/qi_zig2_700K_m3gnet_1729 results/pilot/qi_zig2_700K_m3gnet_1729_analysis \
  --frame-dt-fs 10 --coordinates continuous --skip-frames 200 --stop-frame 601
PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.check_framework \
  results/pilot/qi_zig2_700K_m3gnet_1729 /tmp/umlip-framework-recheck.csv --frames 301
PYTHONPATH=/tmp/umlip-torch-stack python3 -m unittest discover -s tests -v
```

分析器以 1 ps 作为暂定拟合下限，并要求三组窗口有足够点数、主窗对数斜率及邻窗斜率稳定性。通过这些诊断的 D 仍标记待结构、重复和位点跃迁验证。窗口重叠的时间起点用于平均 MSD。

保存的 M3GNet 图基于原有两条早期 MSD 表。Zig_2 使用 6 ps 范围并去掉前 2 ps，β-Li₃PS₄ 使用 1 ps 并去掉前 0.5 ps。可使用相同输入表再次绘图：

```bash
MPLBACKEND=Agg python3 scripts/plot_pilot_msd.py \
  results/pilot/qi_zig2_700K_m3gnet_1729_analysis/msd.csv \
  results/pilot/beta_li3ps4_648K_m3gnet_1729_analysis/msd.csv \
  /tmp/umlip-m3gnet-early.svg
```

### β-Li3PS4 648 K 速度自相关诊断

对三个模型分别从 1 ps 预实验的后半段采样。下例用新的输出目录复算。

```bash
for model in mace chgnet m3gnet; do
  for stride in 1 2 3; do
    PYTHONPATH=/tmp/umlip-torch-stack python3 -m scripts.analyze_green_kubo \
      results/pilot/beta_li3ps4_648K_${model}_1729 /tmp/gk_${model}_${stride} \
      --skip-frames 50 --stop-frame 101 --sample-stride "$stride" --max-lag-ps 0.15
  done
done
```

见 results/pilot/green_kubo_sensitivity.csv。10 fs 采样时，积分截止从 0.06 延至 0.15 ps，三模型相对框架的积分均下降约 26–45%。短窗无法确认长时平台，不用作 D 或排序。
