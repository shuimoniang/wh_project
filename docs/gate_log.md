# Gate 检查记录

## Gate 0 · PASS

见 `research_review.md`、`reuse_matrix.md`、`implementation_plan.md`、`protocol.md` 和来源登记。三条路线已有可核实候选。作者 SSE 公开 PDF 已读取，Fig. S42–S47 的演示为 MatterSim 和 SevenNet 对多个电解质的 300 K、3×3×3、1 ns MD。其模拟尺度、温度、模型与本项目主路线有别。第二体系构型来源及计时环境进入后续核验。

## Gate 1 · PARTIAL

- 已下载 Qi SI ZIP 并核对 SHA-256 为 `f2644063a5af9cc0b3fd3b0a881036b406d2adc10b5ce6510435a3d38062645b`。用 `pdftotext -layout` 提取 Table S2 弛豫构型，再用 ASE 读取 CIF，与 PDF 中四种元素的逐原子分数坐标比较。50 原子，Li₂₀Ge₂P₄S₂₄，PBC 全开，晶胞为 8.655×8.811×13.077 Å，α/β/γ 为 90.07/89.63/89.52°，最近原子距离 2.0339 Å。文件 SHA-256 为 `aa7b960106601812e5f66f0098905c71af66e89d656797c1bad48048a4d9f195`。晶胞以 Table S2 的数字精度重建。实际 AIMD 输入文件仍待核实。
- 图点来自同一 SI 的第 7 页 Fig. S3(c)，用 `pdftoppm -f 7 -l 7 -r 180 -png qi-supp.pdf qi` 渲染。记录红三角中心。横轴 x=285 到 529 对应 1000/T=1 到 2，纵轴 y=785 到 968 对应 log10(D)=−4 至 −6。手工读数误差估计 ±2 px（约 ±0.022 log10 单位），和原始 AIMD 采样误差分别记录。点按 500、600、650、700、800、900 K 归位。D 约为 4.88e−6、8.28e−6、1.24e−5、1.59e−5、2.05e−5、2.70e−5 cm²/s。用 SciPy linregress 拟合 log10(D) 对 1000/T 并将斜率乘 −1000×kB×ln(10)，Ea 为 0.1695 ± 0.0088 eV（拟合斜率标准误），与文献 0.17 ± 0.008 eV 一致。该对照支持 log 为以 10 为底。
- Dryad 轨迹文件名、字节数和预期 SHA-256 已登记。字节未取得，原始轨迹结构、坐标和采样轴仍待复核。

## Gate 2 · PARTIAL

- 原版 M3GNet 0.2.4 的 `MP-2021.2.8-EFS` 使用 TensorFlow checkpoint。TensorFlow 2.20 的默认 Keras 3 拒绝该格式。用隔离的 `tf-keras==2.20.1` 和 `TF_USE_LEGACY_KERAS=1` 恢复官方加载器。
- 用单线程 CPU 对 Zig_2 的 50 原子结构，M3GNet 初始能量 −215.79459 eV，力形状 (50, 3)，最大绝对力分量 0.21184586 eV/Å。ASE NVT（目标 700 K、种子 1729、1 fs、热浴阻尼 100 fs）预热 10 步后连续 40 步用时 1.7261 s（43.15 ms/步）。末步 368.22 K，力有限。此测量仅供兼容性与初步成本评估。TensorFlow 报告旧 API、复数转换和 CPU 运算回退警告，后续需检查复现性和真实温控。
- 官方 MACE-MP-0 medium 权重已下载。SHA-256 为 `01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845`。
- 三个指定 checkpoint 都通过 `scripts/smoke_models.py` 的 50 步验证。原始 `smoke.traj` 和 `smoke.json` 在 `results/smoke/`。读回时每条均有 51 帧，元素顺序、晶胞、PBC 一致，每帧有有限力。初始能量和最大力分量见对应 JSON。用 tidynamics FFT 与直接多时间起点定义交叉检查 Li MSD，绝对容差 10⁻¹⁰ Å²。末延迟 0.05 ps 的 MSD 约为 0.1472 Å² (MACE)、0.2121 Å² (CHGNet)、0.2258 Å² (M3GNet)。时间太短，处于局部响应和恒温过渡阶段，不能估计可靠 D。
- CHGNet 权重 `chgnet_0.3.0_e29f68s314m37.pth.tar` SHA-256 为 `d14ab7c0f093efe64b60a7bcd540bca10e74fb7f46c86108a079af60524659d1`。M3GNet 的 data、index、json SHA-256 依次为 `3d6d4bd777eb7af8efe7ccae0804ffbc58cdb9aac946db08b01e7e5f41eb70eb`、`7b6cdf0924e0ba9ac8d66c2905bf49ab3365e56def73de90b154d1506cfcc6ce`、`1aff67d1a07d460185d6e97286147a3e508cf323a532a70412832f374695ff72`。

## Gate 3–6 · PARTIAL

### 续轮进展

- CrySF 官方示例中的 650 K 轨迹已下载、校验和分析。完整原始文件跨一次步号重置，按原文约 200 ps 的记录取第二个连续段。50 原子的同帧构型已经交付，可实现 650 K 原始轨迹级匹配。主窗示踪 D = 1.4743×10⁻⁵ cm²/s，沿 c 与垂直 c 之比约 6.27，三个时间块差异仍需纳入比较。和 700 K Dryad、同温度的 Qi Zig_2 文献数据分开评价。[参考详情](crysf_reference.md)
- UPC 另一 LGPS 档案列出 650、900、1150、1400 K，文件下载表单返回后端连接失败。CrySF 的 Zenodo 下载页与文件 API 返回 403，官方 GitLab 示例可用。IonDiff 示例已经实际读回，400 K 是 Li₁₁₀La₄₈Zr₃₂O₁₉₂，800 K 是 Li₁₁₂La₄₈Zr₃₂O₁₉₂，两者组成不同且仅有两个温度，XDATCAR 各有多处计数重置。该例不能组成同一 LLZO Arrhenius 基准。拟继续以已重建并有六温度参考的 β-Li₃PS₄ 为第二体系。[IonDiff 示例说明](https://iondiff.readthedocs.io/en/latest/#execution)
- Zig_2 700 K M3GNet 30 ps 已完成，10–30 ps 拟合窗约 2–5 ps 给出候选 D = 9.048×10⁻⁵ cm²/s，局部对数斜率 0.839。温度均值 699.9 K，瞬时标准差 80.6 K。三块在 1–2 ps 的 D 为 9.703×10⁻⁵、1.090×10⁻⁴、8.864×10⁻⁵ cm²/s，第三块的 log–log 斜率 0.753，故尚未通过块诊断。主窗 D 较 Qi 700 K 1.593×10⁻⁵ cm²/s 的参考点估计高约 5.7 倍，现阶段只用于定位偏差。CHGNet 首轮 6 ps 扩散窗口不足，已延长至 30 ps；M3GNet 增加 700 K 独立种子并启动同 Zig_2 的 900 K 预实验，检查高温框架保持和后续拟合可用性。证据在 `results/pilot/qi_zig2_700K_m3gnet_1729_10to30ps/`。
- M3GNet 700 K 的 10–30 ps 段内，2001 帧的 P–S 第一壳身份全部保持。Ge–S 最近四邻发生变化的帧为 24/2001，分布在 5 个连续短区段，每段 2–6 帧（采样间隔 10 fs），随后均恢复。该证据提示局部 Ge 配位波动，仍需独立种子复核其与 Li 输运偏差的联系。

- 用同一个 Zig_2 2 ps 快照（含初始动量）在三个势下分别积分 50 fs NVE。0.5、1、2 fs 的最大绝对总能偏移（meV/atom）分别为：MACE 0.00622、0.02468、0.09900，CHGNet 0.00644、0.03121、0.12565，M3GNet 0.00386、0.01505、0.05720。三组偏移随步长减半约下降四倍，支持保留 1 fs 的预实验设置。该证据仅覆盖同一初始构型和 50 fs。原始表在 `results/pilot/nve/`，脚本为 `scripts/check_nve_timestep.py`。
- 使用 ASE 3.26.0 的 RDF，并将该版本的全粒子归一化修正为不同元素的配对粒子数归一化。非交叠三维晶胞内的已知 Li–S 距离解析测试通过。Zig_2 700 K M3GNet 在 2–10 ps 每 0.1 ps 取一帧，共 81 帧。短程单核 VASP 取末 4 帧。以 0.05 Å bin 比较，两者最高的 Li–S 与 Ge–S 峰位都分别在 2.475 Å、2.225 Å，P–S 峰位分别为 2.075 Å 与 2.025 Å。VASP 帧数与总时长有限，因此该峰位只用于局部结构检查。RDF 表见 `results/pilot/qi_zig2_700K_m3gnet_1729_through_10ps/rdf.csv` 和 `results/smoke/vasp_onecore/rdf.csv`。

- `scripts/analyze_transport.py` 以 ASE 最小镜像和 tidynamics FFT 处理恒晶胞轨迹，输出 Li 实验室及骨架质心坐标系 MSD、沿 c 与垂直 c 分量和骨架 MSD。六项单元与集成测试覆盖静态、漂移、非正交 PBC、已知各向异性扩散、Arrhenius、VASP 轨迹与分段续跑。四条真实短测均判为采样不足。
- 公开的 Žguns–Yildiz Table S3 已录入全部 15 条零应变示踪扩散记录（498、523、548、573、598、648 K），包括六套温变晶胞及原文相对误差。正文 Methods 采用 Homma 的 β-Li₃PS₄ Pnma 结构，8d 和 4b 全占据、4c 为空。用 AFLOW LB0D 的 Homma 原型（下载字节 SHA-256 `412111a354c931da37e687c61d6df1a3a7113ec25ab9edbd0c94083fbacf48bc`），沿 c 恢复 Homma 原点，按上述占位和 1×2×2 扩胞，逐温度应用 Table S3 的晶胞。ASE 检查各有 Li₄₈P₁₆S₆₄，最短原子间距 2.054–2.066 Å。该重建匹配发表的初始占位方案及零应变晶胞。AIMD 逐温度平衡后的实际原子坐标缺失，保留为 B 级候选。[原型](https://aflow.duke.edu/prototype-encyclopedia/A4BC4_oP36_62_acd_c_2cd-001/) · [Table S3](https://journals.aps.org/prxenergy/supplemental/10.1103/PRXEnergy.1.023003/SM.pdf)
- 等权平均每温度的零应变 D_tr 后作 ln(D_tr)–1/T 回归，Ea = 0.493 ± 0.019 eV（斜率标准误），与正文 Fig. 5 的约 0.49 eV 一致。补充 Table S2 给出 0.46 ± 0.01 eV。后续比较使用 Table S3 重算值，引用 Table S2 时注明来源差异。β 相低于实验稳定温区的条件须检查轨迹仍保持同一相。
- Zig_2 的 M3GNet 首 3 ps（301 帧）中 4 个 P 原子的最近四个 S 始终保持，两个 Ge 的合计初始近邻保留比例最低为 7/8。最大的 Ge 第四近邻距离为 2.723 Å，最小第四、第五壳距离差为 0.00025 Å，需区分近简并交换与持续配位变化。12 帧 VASP 短测的 Ge–S shell 无更换，时间差使其暂不可用于裁定相对稳定性。逐帧数据见 `results/pilot/qi_zig2_700K_m3gnet_1729_framework_through_3ps.csv` 和 `results/smoke/vasp/framework.csv`。
- M3GNet Zig_2 的完整 6 ps 段内 601 帧只有一帧出现 Ge–S 最近邻交换，P–S 第一壳保持，仍有显著骨架运动。去掉前 2 ps 后瞬时温度均值 706.0 K、标准差 85.6 K。0.5 ps 延迟下 Li 与骨架 MSD 分别为 3.908 和 1.314 Å²，依据 351 个重叠时间起点。该阶段位点跃迁、窗口稳定性及独立重复尚未充分。M3GNet 648 K β 体系跑完 1 ps，第二个 0.5 ps 均温 650.7 K，P–S 近邻身份保持。两个阶段的 MSD 见 `results/pilot/figures/m3gnet_early_msd.svg`，时间尺度和温度各异。
- 用同一 Qi Fig. S3(c) 纵轴标定，对蓝色方块和绿色圆点作颜色阈值连通域中心提取，排除 x≈315 的图例点。700 K 得文献 (D_capprox3.57×10^{-5}) cm²/s，(D_{ab}approx6.87×10^{-6}) cm²/s，比值约 5.20。六点方向 Ea 约 0.147、0.246 eV，量级与 Table 1 的 0.15、0.25 eV 一致。前 10 ps 的 M3GNet Zig_2（去前 2 ps）通过暂定 MSD 窗口数值诊断，主窗 1–2 ps 下得到候选 (D approx1.01×10^{-4}) cm²/s，及 (D_c/D_{\perp c}approx0.94)。此处的主窗为 `results/pilot/qi_zig2_700K_m3gnet_1729_through_10ps/transport.json`。样本尚短且骨架有明显运动，候选值只用于定位潜在速度高估及方向差异。需检查位点交换、长时间窗口、独立重复和实际 AIMD 构型后才用于模型误差结论。
- 单核 VASP 30 步任务已正常结束，所有 SCF 收敛，最后 20 步墙钟中位数 9.69535 s/step。与三势的阶段性 CPU 计时对照和限制见 `docs/timing_protocol.md`。
- 600 K Zig_2 M3GNet 种子 1729 完成 30 ps。用同样的 0.3 ps 采样间隔，10–20 ps 与 20–30 ps 的归一化骨架相干强度中位数分别为 0.309 与 0.139。整个 10–30 ps 按 10 fs 采样均保留初始 P/Ge 的四个最近 S 身份，有序度降低已经出现在局部壳层身份保持的情形。10–30 ps 轨迹在 2–5 ps 延迟窗的 Li MSD 斜率为 4.803 Å²/ps，局部对数斜率为 0.970；三个不重叠时间块中最后一块的局部对数斜率为 0.740，低于 0.8。该种子的候选扩散系数未通过块诊断。证据在 `results/pilot/qi_zig2_600K_m3gnet_1729_10to30ps/`，600 K 独立种子已列入生产队列。
- 600 K 诊断采用固定 S 身份拟合 PS₄ 刚体转角。以 0.2 ps 采样，PS₄ 拟合转角中位数从 0–10 ps 的 23.2° 增至 10–20 ps 的 74.0°，然后在 20–30 ps 降至 55.3°。后两段内角 RMS 差约 11.5–11.6°，键长 RMS 差约 0.08 Å。骨架相干强度与局部转角的时间演化不同，持续变化仍需结合取向空间分布和独立种子。[600 K 逐帧几何](../results/pilot/qi_zig2_600K_m3gnet_1729_tetrahedral_30ps.csv)

700 K Zig_2 的三个势各有 30 ps 试跑。以 0.2 ps 等距取样，10–30 ps 段将发生四邻身份改变的中心帧保留在计数中，其拟合角留空。同一 S 标签相对首帧拟合的转角包含置换等价取向间的真实配体位移。以下为各帧和各中心的中位数，仅作局部几何诊断。M3GNet 700 K 增幅有明显种子差异，两个种子的 PS₄ 内角偏离都比所测 MACE 和 CHGNet 大。该温度缺同晶胞、同温度的原始 AIMD 几何轨迹作为判据。

| 模型及种子 | PS₄ 转角（°） | PS₄ 内角 RMS 差（°） | 保留壳层的 PS₄ 中心帧 | GeS₄ 转角（°） | 保留壳层的 GeS₄ 中心帧 |
|---|---:|---:|---:|---:|---:|
| MACE 1729 | 10.6 | 7.09 | 404/404 | 7.8 | 202/202 |
| CHGNet 1729 | 44.5 | 8.18 | 404/404 | 9.0 | 202/202 |
| M3GNet 1729 | 117.1 | 12.35 | 404/404 | 18.2 | 201/202 |
| M3GNet 2718 | 59.5 | 12.41 | 380/404 | 13.7 | 179/202 |

[配位四面体时间序列](../results/pilot/figures/qi_zig2_700K_tetrahedral_motion.svg) · [拟合脚本](../scripts/tetrahedral_motion.py) · [绘图脚本](../scripts/plot_tetrahedral_motion.py)

短测每 1 fs 步含轨迹写入，40 步约为 MACE 630 ms/步、CHGNet 210 ms/步、M3GNet 50 ms/步。每模型用 1 线程，各进程曾同时运行。用这组短测速度粗估 90 条、每条 110 ps 的矩阵，约 815 单核小时，理想八路并发约 102 小时。这个量级估算未计第二体系原子数、长期 I/O 优化、批调度和温控。需用独占稳态计时重估，再判断补充算力。

VASP 6.5.1 的 12 步 BO NVT 短测成功退出，配置见 `configs/vasp_zig2_smoke/`。4 MPI rank、每 rank 1 线程，50 原子，2 fs 步长。12 次 SCF 均达到 EDIFF，XDATCAR 有 12 帧。最后 8 个 `LOOP+` wall times 的中位数为 1.9962 s/step（范围 1.9317–2.3921 s），按 2 fs 折合 998.1 wall s/ps。厚度极短且温度仍在过渡，MLIP 使用单线程且轨迹 I/O 边界与 DFT 不同。C7 仍为 PARTIAL，后续需匹配资源和稳态计时边界。原始 OSZICAR、XDATCAR、POSCAR、stdout 和 OUTCAR 计时/收敛摘录在 `results/smoke/vasp/`。完整 OUTCAR SHA-256 为 `ff0032cdc7c73ab5ab017b438b8e21a6e87dc642a5f2674ac50599339da779d9`。本地 Li/Ge/P/S 顺序的 PBE POTCAR SHA-256 为 `8b3a5a60645c29097c881c8a167fbc0bee556e46c1cb43620718a93e4ae24d1d`，仅保留哈希和元素顺序。

2026-12-15 20:37 GPU 复查。沙箱内外同为 2026-rgzn-wh18，未见 NVIDIA PCI 设备或 /dev/nvidia*，nvidia-smi 无法连接，宿主用户环境 torch 2.9.1+cu128 报告 0 个 CUDA 设备。未发现 Slurm、PBS、LSF 命令。仅说明此节点情况。当前 run_priority_queue.sh 禁用 CUDA，smoke_models.py 的 MACE 和 CHGNet 固定 CPU。GPU 迁移须另建运行目录并核对设备、精度、权重和首帧 E/F，再测稳态吞吐，不能仅删除环境变量或直接把异构轨迹当成同一后端续跑。

20:48 只读检查 28 条已启动正式轨迹，均读回末块原子坐标、动量和恒温器，并验证温度与结构输入。哈希及最近 20 块的耗时外推见 results/checkpoint_audit.csv。MACE 700 K 种子 1729 在 102000 步尚需约 50 单核分钟，超过当前剩余预算。未执行额外续跑。

20:53 清单覆盖 23 条跑满的正式轨迹，累计 2,917,000 步。用 scripts/index_trajectory_archive.py 索引 41 个独立目录（含预实验），18,924 项共 1,658,621,876 字节，sha256sum --quiet -c 全部通过。报告、README、docs 的相对 Markdown 链接逐项检查未发现缺失路径。原始目录与索引在同一机器，异地备份未证实。该项是阶段复核。

20:55 逐种子表分列数值检查、结构警报和复核意见。22 项测试通过，已发布误差文件与调整前逐字节一致。20:53 清单中的 67 个未完成条件均已生成命令，用 bash -n 验证语法，未执行。按现有单核速率估算八核负载 101.8–102.8 小时，未计进一步收敛性检查。没有新预算授权。

2026-12-15 nf5468 迁移复核。Gate 0 已复查公开入口，Gate 1 继续采用 CrySF A 级和两套 B 级，Dryad 401/403。Gate 2 三模型 GPU E/F 与 50 步通过，22 项测试通过。Gate 3 两材料实测见 results/recheck/budget.csv，GPU 不替代 CPU C7。Gate 4–6 PARTIAL，正式 GPU 两队列已提交首块，尚无新满长结果。详见 report/transfer_review.md。
