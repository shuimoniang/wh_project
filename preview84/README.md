# 锂扩散分析预览 · 第 84 条主轨迹

[PDF 图册](atlas.pdf) · [离线 HTML](index.html) · [当前研究报告](../report/summary.md)

![九图总览](overview.jpg)

[局部结构](1.png) · [分元素 MSD](2.png) · [短时动力学](3.png) · [扩散误差](4.png) · [温度趋势](5.png) · [计算效率](6.png) · [峰高与峰位](7.png) · [骨架关联](8.png) · [时间演化](9.png)

图 1、3、7 取自 CrySF 650 K 匹配短轨迹。图 2、8、9 使用 LGPS Zig_2 700 K 的前 100 ps 生产段，图 9 仅展示种子 1729。图 4、5 基于 combined84 入选组。图 6 使用当期报告的 CPU 计时和扩散偏差。共同温点不足，暂不排名激活能。

在仓库根目录用安装了 NumPy、Matplotlib、Pillow 和 Noto Sans CJK JP 字体的环境运行 `python preview84/plot.py`，可从已提交的派生数组和项目表格重建各图及图册。总览拼图使用 ImageMagick。仅在需要从本地完整轨迹提取缺失数组时运行 `python preview84/extract.py`，另需 ASE。原始轨迹未上传。
