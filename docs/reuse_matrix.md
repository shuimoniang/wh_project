# 工具复用

| 模块 | 优先实现、版本与许可 | 适配和检查 |
|---|---|---|
| 势 | 官方 MACE、CHGNet、M3GNet ASE calculators。安装包 MACE 为 MIT，M3GNet 0.2.4 为 BSD 3-Clause，CHGNet 0.3.8 见 [CHGNet 许可全文](../migration/licenses/CHGNet.txt)。分别记录软件和权重条款。 | 显式传入目标权重。先试现存 M3GNet 0.2.4，另外两者安装隔离依赖。记录版本和文件哈希，检查元素映射和真实结构 E/F。 |
| 结构和轨迹 I/O | ASE 3.26.0（LGPL-2.1-or-later），pymatgen 2025.6.14（MIT）核对结构 | ASE `read/iread/write`，cellpar 转晶胞，POSCAR/XYZ/ASE trajectory。原始 XYZ 若缺晶胞须从官方元数据确认。两套坐标约定用已知非正交晶胞测试。 |
| 弛豫、积分、恒温 | ASE 3.26.0 的 FIRE、VelocityVerlet 和 Nose–Hoover chain | 先用共同固定晶胞及统一初速；主对照原则上沿用参考弛豫构型。验证稳态温度，短 NVE 检查时间步误差。 |
| PBC 和 MSD | MDAnalysis 2.10 系列（LGPL-2.1-or-later）`NoJump`、`EinsteinMSD`，tidynamics 1.1.2（BSD-3-Clause）FFT | 固定非正交晶胞先测试逐帧 NoJump，也用 ASE `find_mic` 复核相邻位移。先展开后分块/抽样。若直接使用 tidynamics，保持每离子 FFT 和求平均，另测小轨迹直接时间起点平均。 |
| D 和 Ea | SciPy 1.15.3（BSD-3-Clause）`linregress`，NumPy 2.2.6（BSD-3-Clause） | 胶水负责单位、窗口敏感性、复制间统计与拟合。pymatgen-analysis-diffusion 可做独立核对，默认平滑和延迟选择要统一后再比较。 |
| RDF 与路径 | ASE 分析/RDF、MDAnalysis `InterRDF`，OVITO Basic 可视化候选。CrySF 官方示例的 650 K Li 位点数据，SciPy 1.15.3 `cKDTree` 周期最近邻 | 对 RDF 截断半径做有限晶胞检查。使用作者发布的位点质心，避免重新聚类。`scripts.site_hops` 补充同帧率持续跃迁、晶格像与阈值灵敏度的统计接口；合成跨周期轨迹检查连续晶格像及最短驻留过滤。运行命令和数据来源见 [CrySF 对照](crysf_reference.md#li-位点与持续跃迁)。 |
| 批处理、复现与计时 | Python 参数与文件系统，ASE attach/trajectory，自带 `perf_counter`，DFT 使用 VASP 或 CP2K | 唯一配置指纹，段级产物和原子化 checkpoint，记录积分器热浴状态或分独立段处理。计时区分稳态完整 NVT 步、力、初始化及 I/O。 |

作者 SSE 与 Camgur 工作流适合对照方法和结构输入。原项目依赖与代码使用许可待完成核实。当前优先组合各软件的官方 API。
