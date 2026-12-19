# 方案 A 小样本 GPU 预测

本轮只比较短时运动。每种新势各做 12 帧静态预测及三条 1 ps NVT。没有长轨迹、温度扫描、训练或微调。旧三势只读取已有 CrySF 轨迹的前 1 ps。

![CrySF 对照](pilot.png)

## Li MSD（Å²，延迟 0.60 ps）

|模型|CrySF 650 K|Qi 700 K|β-Li₃PS₄ 598 K|
|---|---:|---:|---:|
|MACE-MPA-0|0.953|0.741|0.748|
|MatterSim-5M|1.643|1.792|0.695|
|DPA-SSE|0.831|0.540|0.752|

九条短轨迹均保留所有 P 的初始四个 S 近邻。Qi 上的 Li 位移分歧最大，β 相的 Li 位移接近。

## 如何读图

在 650 K 的 CrySF LGPS 上，三个新势的 Li 和 S 均落入 AIMD 短窗分布中间 90%。旧 M3GNet 两项均偏高，CHGNet 和原 MACE 的 S 高于该区间。MACE-MPA-0 的 Li MSD 为 0.953 Å²，接近首窗 AIMD 的 0.936 Å²。换用全程平均 1.216 Å²，数值接近程度会变化。没有配对的 AIMD 速度，单种子起始窗口也没有平衡段，不能据此排名扩散系数、激活能或长期稳定性。

- short.csv 的 cry、qi、beta 分别代表 CrySF 650 K、Qi Zig_2 700 K、β-Li₃PS₄ 598 K。只对 cry 有同起始构型的 AIMD，不能把它当成另两者的基准。T_last_half_K 是最后 50 个采样点的均温。
- 逐帧按周期边界展开，扣除非 Li 原子质量中心平移，使用 0.60 ps 延迟，0–0.39 ps 每隔 30 fs 取一个起点，共 14 个起点。AIMD 原始采样间隔 15 fs，模拟每 10 fs 保存。图中对照带取 199.98 ps AIMD 中每 1.02 ps 开始一个窗口，共 196 窗的经验分位数，并非置信区间。AIMD_all 则采用全部可用起点。
- structure.csv 跟踪每个 P 最近四个 S 的身份集合，给出所有 P 和采样帧中的保留比例及第 4、5 近邻距离边界。保留原邻居仍允许四面体转动。
- pairs.csv 比较同一组 12 个 CrySF 构型（第 0 帧起每隔 1200 帧）的力分量均方根差，以及去除常量偏移的每原子能量均方根差。XDATCAR 没有 DFT 力和能量，这些仅是模型间差异。三对 Li 力分量差为 0.049–0.059 eV/Å。
- mpa、matter、dp 对应 MACE-MPA-0 medium、MatterSim-v1.0.0-5M、DPA-SSE。DPA-SSE 的训练材料覆盖 LGPS 家族，不能视为相同条件的零样本泛化测试。

## 复现

在原项目根目录的 planA 下执行。依赖上一级的 data/reference/crysf_lgps_650K/XDATCAR、results/pilot 下原三势的前两个轨迹分块，以及 github-latest/data 下两份起始结构。CrySF 来源见 ../github-latest/docs/crysf_reference.md。原始数据哈希在 sample.py 中校验。

本机使用 /usr/bin/python3 3.10、ASE 3.26.0、NumPy 2.2.6、torch 2.9.1+cu128、MatterSim 1.2.0、e3nn 0.5.9 和 NVIDIA L20-24Q。mpa.txt 与 dp.txt 为在本机软件基础上叠加的独立包清单。下载链接见 sources.txt，下载后用 sha256sum -c weights.sha256 检查。仅加载可信来源的权重。

重做分析可执行以下命令。plot.py 会同时生成三个表。

    /usr/bin/python3 sample.py
    /usr/bin/python3 plot.py

若需从原权重重新预测，先在干净的输出目录准备以上输入与依赖。已存在的轨迹文件会跳过。

    bash add mpa -r mpa.txt
    bash add dp -r dp.txt
    mv lib-dp/deepmd/lib/libdeepmd_op_pt.so lib-dp/deepmd/lib/libdeepmd_op_pt.so.off
    PYTHONPATH=lib-dp /usr/bin/python3 compat.py
    bash launch matter
    bash launch mpa
    bash launch dp
    PYTHONPATH=lib-dp /usr/bin/python3 validate_dp.py

DPA-SSE 原始模型来自 AIS Square 266。DeepMD-kit 3.1.3 的编译扩展需要 torch 2.10，本机在独立目录关闭此扩展，走 PyTorch 路径。compat.py 按 DeepMD 的 DPA2 旧版本反序列化逻辑关闭三个新选项，只填补四个缺失的压缩或元数据项，严格加载全部已有权重。validate_dp.py 检查首帧力复现及 Li、S 各一个力分量与能量中心差分的一致性，绝对差均小于 1e-7 eV/Å。没有用原作者的旧环境逐帧核对。不同模型有并行运行时段，日志耗时不用于速度排名。
