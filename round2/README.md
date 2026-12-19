# 新三势主实验

入口为 round2。matrix.tsv 登记主矩阵，按上一轮第一种子 1729 对齐两材料五温，无补点、延长、复验或额外种子。Qi Zig_2 用 500、600、700、800、900 K，β-Li₃PS₄ 用 498、548、573、598、648 K。主矩阵以各自的 mpa.tsv、matter.tsv、dp.tsv 分发，首次运行的 queue.tsv 首项 MACE 因包名冲突在导入前退出，已修复并交由 mpa.tsv 执行。请勿重新启动旧 queue.tsv。

沿用 github-latest b925a65 的 run_pilot、qualify_production 和框架、输运分析模块。由 planA 提供模型环境与权重。MACE-MPA-0 medium 用 float32，MatterSim 为 5M，DPA-SSE 旧权重兼容过程见 ../planA/README.md。GPU 共享，时间与旧单核 VASP 仅为跨平台比值。单种子结果限于探索，回归标准误不包括跨种子波动。

检查队列用 tmux ls、tail logs/具体任务名。每条 110000 步，步长 1 fs、采样间隔 10 fs、检查点 500 步。首 10000 步平衡不纳入输运。固定晶胞 Nosé–Hoover chain、100 fs 热浴。初始占位以 audit.txt 与 run.json 为准。原目录没有迁移包总清单 FILES.sha256，迁移脚本未通过，改验 Git 数据及脚本、stage90 表、模型权重和每条输入哈希。保留原始结果。

恢复前确认旧进程已退出，检查 deadline（获授权截止 Unix 秒），在 round2 下分别运行 bash start mpa、bash start matter、bash start dp。它们跳过已满长轨迹并从已提交检查点恢复。日志内 stopped 表示中断，单独核查。每条满长自动调用原 QC。bash summary 更新清单和图表。短窗图使用 PYTHONPATH=../github-latest /usr/bin/python3 short_figs.py。

results/post_physics/ 下 fig1、3、7、9 为 CrySF 650 K，复用 planA 的 0–0.99 ps 共 34 帧，每 30 fs 一帧，无平衡段，仅供初态结构与短时运动对照。与旧图 3.99/9.99 ps 窗长不同。图 9 的 RDF 每 0.33 ps 一组。图 2 下排用 598 K β 生产段。图 4、5、6、8 根据已完成主实验生成。图 8 以 600 K 取代上轮补测的 650 K。结构风险或数值未通过者单列 excluded.csv。候选激活能仅在同一构型至少三个温度通过单轨迹检查时计算，不能据此证明跨温同相。主实验没有追加重复验证。

用户已确认仅 30 条、当前 L20 最多 240 GPU 小时。epoch 起算，deadline 含 15 分钟余量。启动前用 uv pip install --python /usr/bin/python3 --target deps --no-deps tidynamics==1.1.2，并使本目录 tidynamics 指向 deps/tidynamics。配置由 build.py 生成。脚本依赖 ../github-latest 及 ../planA，权重校验见 start。每个模型在自己的 tmux 会话中运行，GPU 小时按共享卡的占用时长计算，不能累加三个并行进程的墙钟时间。

最终报告见 report/summary.html（单文件离线版）与 report/summary.md。bash summary 最后执行 compare.py 更新图 4–6 及同种子六模型对照，需在完整工作区保留第一轮 results/recheck/batch90/qc。python publish.py 将已完成的 Markdown 与图嵌入单个 HTML。audit.py 检查完整性。轻量结果包含报告、九图、源表、每条质控及 MSD、日志和本轮脚本；不含原始轨迹、模型权重及依赖环境。原始轨迹位于工作区 round2/runs。

## GitHub 分支目录说明

此分支基于第一轮 b925a65。第一轮脚本和结果已位于仓库根目录。本地运行记录中的 ../github-latest 路径以 round2 为起点。只读报告和 CSV 无需配置环境。在全新克隆中如需按脚本重建六模型对照图，可在根目录创建 github-latest 目录并在其内将 scripts、data、results 分别软链接到 ../scripts、../data、../results，再按上文配置 tidynamics，从 round2 运行 PYTHONPATH=../github-latest /usr/bin/python3 compare.py。

仓库不分发 runs、原始 XDATCAR、aimd.npz、预训练权重和虚拟环境。重做轨迹级分析需另行取得相应原始输入。早期 queue.tsv、初次错误日志及本机设备清单只留在计算工作区。epoch 和 deadline 为此次历史运行时间记录，不授予新的计算额度。
