# Gate 0 文献与数据核查

检索于 2026-12-14 启动。课程原件第 11 项指定典型快离子导体、预训练势、多温度 MSD/D/Ea、AIMD 误差与加速比。组内计划另要求材料、模型、统计和机制四路交接。

| 来源 | 核查结果与本研究用途 |
|---|---|
| [Wang 等，ACS Materials Letters](https://doi.org/10.1021/acsmaterialslett.5c00336) | 论文摘要比较 12 个势，包含 MACE、CHGNet、M3GNet 家族，范围含 Li 扩散和静态性质。摘要所列 MACE-MPA 与本任务 MACE-MP-0 权重有别。作者公开 [SSE](https://github.com/dhw059/SSE) 包含 LiIonML-master 和扩散 SI PDF。需读 SI 确认生产温度、时长及参考。 |
| [Probing Machine Learning Interatomic Potentials on Ion Transport Properties](https://doi.org/10.1002/aidi.70143) | 补充对照方向为 Li/Na 固态导体，800 K AIMD 扩散筛选，包括预训练 CHGNet、MACE MPA-0 以及微调 EquiformerV2。筛选温度和训练设置限制与本项目直接重合的范围。 |
| [Qi 等，Materials 17, 1810](https://pmc.ncbi.nlm.nih.gov/articles/PMC11051406/) | 正文 AIMD 覆盖 500–900 K、12 种 LGPS 占位构型。Table 1 中 Zig_2 的整体、沿 c、ab 面 Ea 分别为 0.17 ± 0.008、0.15 ± 0.008、0.25 ± 0.026 eV。补充 Table S2 是构型线索，Fig. S3 是拟提取的 D(T)。论文数据声明指向文章本身，原始多温度轨迹待查。其他构型有不同 Ea，需独立登记，不能拼温度。 |
| [Mo、Ong 与 Ceder，Chem. Mater. 24, 15–17](https://terpconnect.umd.edu/~yfmo/Mo-LGPS-ChemMat2012.pdf) | 用 VASP/PAW/PBE 和从部分占位结构筛选出的特定有序近基态构型。AIMD 温变与方向扩散见 Figure 3，构型及计算细节见补充材料。作为 LGPS 路线 B 的独立备选，先核对 POSCAR 和示踪定义。 |
| [Wood 等，Dryad v5](https://datadryad.org/dataset/doi:10.5061/dryad.j3tx95xc3) | CC0。LGPS 700 K，约 47 ps，PBE/NVT/Γ 点、QE Car–Parrinello、Nose–Hoover 链，0.145 fs 积分且每 10 步保存。页面给出 sqrt(2)×sqrt(2)×1 超胞和 a=12.69 Å、c=12.45 Å，轨迹晶胞矢量须由原始文件核验。Li₃PS₄ 为 128 原子、700 K、约 50 ps，VASP BO AIMD，0.001 ps 积分与保存间隔。公开 API 已返回文件 ID、字节数及 SHA-256。 |
| [He 等，Nature Communications 8, 15893](https://www.nature.com/articles/ncomms15893) | 立方 LLZO、LGPS、LATP 的 AIMD 与协同扩散候选。立方 LLZO 与四方/掺杂构型要分开。复用其机制假设之前，须验证有足够温度的示踪 D 与配套构型。 |
| [Strain Sensitivity of Li-ion Conductivity in β-Li₃PS₄，PRX Energy 1, 023003 补充材料](https://journals.aps.org/prxenergy/supplemental/10.1103/PRXEnergy.1.023003/SM.pdf) | β-Li₃PS₄ 备用路线。Table S3 提供多个实际温度（约 498–650 K）的零应变和受应变晶胞、轨迹长度、D_tr 与 D_ch 及相对误差。Table S2 报告本研究示踪 Ea 为 0.46 ± 0.01 eV。使用零应变行并核对构型来源、温变晶胞与 Li 占位。700 K Dryad Li₃PS₄ 独立登记。 |
| [Camgur/uMLIPs-Li-SSE](https://github.com/Camgur/uMLIPs-Li-SSE) | 公开流程 README 表明使用 ⁷Li NMR 验证 Ea。适合作为批处理与分析候选，需核对实现和代码许可证。 |
| [Benchmarking machine learning models for predicting lithium ion migration](https://www.nature.com/articles/s41524-025-01571-z) | NEB 迁移和协同跳跃数据给出机制分析线索。势垒的目标量有别于长程示踪 Ea。 |

## 三个指定预训练模型

- MACE-MP-0 medium 选官方 `2023-12-03-mace-128-L1_epoch-199.model`，MPTrj 预训练。显式传入权重文件，CPU 起步，float32 和关闭 D3 作为初始计时配置，另做精度稳定性核对。MACE 默认值随版本变化。[权重与模型说明](https://github.com/ACEsuit/mace-foundations/releases) · [ASE 官方适配](https://github.com/ACEsuit/mace)
- CHGNet 选公开的 `0.3.0` 原始 MPTrj 权重，官方图网络以能量、力、应力和磁矩训练，CPU/CUDA 适配由 `CHGNetCalculator` 提供。模型版本需与库版本分别登记。[官方实现](https://github.com/CederGroupHub/chgnet) · [原论文](https://www.nature.com/articles/s42256-023-00716-3)
- M3GNet 优先作者 TensorFlow 版 `MP-2021.2.8-EFS`，Materials Project 弛豫数据拟合能量、力与应力。本机已有包 0.2.4 和权重分片。先验证其 ASE calculator，必要时核对 MatGL 官方 DGL 迁移版权重和同构型 E/F 一致性。当前 MatGL 下不同模型及架构需分开验证。[原版](https://github.com/materialyzeai/m3gnet) · [迁移框架](https://github.com/materialyzeai/matgl)

本机模型权重已查到 M3GNet。三模型对 Li、Ge、P、S 和第二体系元素的映射、哈希、CPU 兼容及有限能量与力须通过真实结构试跑核验。

## 进一步核查

- LiIonML-master 的实际文件为 `01_DatabaseProcessing.ipynb` 和 `02_ML.ipynb`。目录未给出可直接复用的三势统一 MD 与轨迹分析流程。[作者目录](https://github.com/dhw059/SSE/tree/main/LiIonML-master)
- 下载了 [Qi 的补充材料](https://mdpi-res.com/d_attachment/materials/materials-17-01810/article_deploy/materials-17-01810-s001.zip)。归档含一个 PDF。Table S2 第 4 页给出弛豫后 50 原子分数坐标与非正交晶胞。正文将 Zig_2 标为最稳定构型，Fig. S3(c) 标记为 Zig_2，含六个 D_total 数据标记。坐标只精确到表中三位小数。图的纵轴标为 log(D[cm²/s])，用图上斜率和 Table 1 Ea 校验对数底。

12 月 15 日复核 β-Li₃PS₄ 出版社附件、MIT 作者组公开论文、作者名及 DOI 在开放档案的检索结果，仍未找到 Table S3 对应的原始 MD 坐标。该表的 15 条零应变轨迹长 420–1260 ps，发表的示踪 D 由单离子速度自相关积分得到，逐轨迹相对误差来自分块。与本项目骨架校正 Einstein MSD 的共同定义是正常扩散极限的示踪 D，估计器、坐标参考系和采样时长均应保留为比较条件。已分别保存温度点的重复极值和以逐轨迹分块误差构成的显示包络。[论文方法](https://doi.org/10.1103/PRXEnergy.1.023003) · [表 S3](https://journals.aps.org/prxenergy/supplemental/10.1103/PRXEnergy.1.023003/SM.pdf) · [结构与参考统计](../results/reference/arrhenius/published_diffusion.csv)

该文补充材料在约 500 K 的零应变参考中给出 4c 位点的 Bader 占据 0.0248，8d、4b 和 4c 的代表性驻留时间分别约为 79、30 和 0.7 ps。较长的 8d 驻留意味着低温批次可能需要超出初始 100 ps 的采样。β 的位点几何由 AFLOW 的 Homma 原型按已核实的原点和温变晶胞生成，固定半径统计用于模型内部的同协议对照。[表 S5、S7](https://journals.aps.org/prxenergy/supplemental/10.1103/PRXEnergy.1.023003/SM.pdf) · [AFLOW 原型数据及许可](https://github.com/aflow-org/aflow_prototype_encyclopedia)

## 计时与资源

Dryad 页面确认使用 Livermore Computing 和 Stampede2，但没有同任务边界的逐步 wall time。短程方案优先检查本机构建的 VASP 6.5.1（含 gamma 可执行文件和 Intel oneAPI 库），核对使用许可、MPI、PBE PAW 和正常收敛。公开替代为 [CP2K](https://www.cp2k.org/features/) 与 [ASE CP2K 接口](https://www.cp2k.org/tools/ase/index.html)，先核验每个元素的 PBE 赝势与基组。BO AIMD 自测版本只提供本研究自测的速度基线，Dryad CPMD 的速度仍然未知。[Bohrium CP2K 工作流](https://bohrium-doc.dp.tech/en/docs/software/CP2K/) 已定位，授权账户和配额待核实。

### 迁移后复核 β 相激活能（2026-12-15）

[Žguns 与 Yildiz 补充材料](https://journals.aps.org/prxenergy/supplemental/10.1103/PRXEnergy.1.023003/SM.pdf) 第 24 页区分两种温区，正文偏好去掉约 650 K 的第二种拟合。第 25 页图 S18 左侧零应变示踪量给出全温区 0.46±0.01 eV、去最高温 0.49±0.02 eV。表 S2 的 0.46 eV 对应前者。表 S3 实际温度分别为 498–648、498–598 K。将表 S3 每条轨迹的相对误差近似为 ln D 的标准差，以其倒数加权残差，得到 0.46356±0.01186、0.48676±0.02076 eV。作者未在上述段落指定确切权重，此为可复现的数值解释。加权截距 log10(A/[m²/s]) 为 −5.31、−5.10，原图 −5.32、−5.10，精度有限。未加权逐轨迹拟合分别为 0.49766、0.51880 eV。按温度求算术平均再等权拟合为 0.49317、0.51276 eV。拟合误差为回归斜率标准误。[复算表](../results/recheck/windows/beta_methods.csv)
