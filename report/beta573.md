# β-Li₃PS₄ 573 K

[CHGNet 1729](../results/recheck/queue47/evidence/beta_li3ps4_573K_chgnet_1729/diagnostics.json)通过输运数值检查，框架相干度中位数 0.070，P、S 子晶格分别为 0.491、0.085。[十个时段](../results/recheck/beta573/chgnet_windows_1729.csv)均低于 0.35。P–S 第一峰 2.075 Å，逐皮秒采样近邻保留率 100%。保留结构告警，不发布 D，不纳入误差或 Ea。仍需其他种子检验。分段图表来自 `python -m scripts.beta_windows --temperature 573 --model chgnet 1729`。

[首条 M3GNet 1729](../results/recheck/queue47/evidence/beta_li3ps4_573K_m3gnet_1729/diagnostics.json)输运数值检查通过，P–S 第一峰在 2.075 Å，逐皮秒采样近邻保留率 100%。但框架相干度中位数为 0.050，[所有十段](../results/recheck/beta573/m3gnet_windows_1729.csv)均低于 0.35。暂不采用该条 D。分析命令为 `python -m scripts.beta_windows --temperature 573 --model m3gnet 1729`。

[CHGNet 2718](../results/recheck/queue47/evidence/beta_li3ps4_573K_chgnet_2718/diagnostics.json)框架相干度中位数 0.076，数值通过，但[两个种子全部二十段](../results/recheck/beta573/chgnet_windows_1729_2718.csv)仍有结构告警，不发布 D。

[M3GNet 2718](../results/recheck/queue47/evidence/beta_li3ps4_573K_m3gnet_2718/diagnostics.json)全程相干度中位数 0.052，数值通过。[两个种子 20 段](../results/recheck/beta573/m3gnet_windows_1729_2718.csv)均有结构告警。[10 fs 近邻追踪](../results/recheck/post77/573-shell.csv)显示 P 13 与 P 45 的四硫近邻集合分别从 23.67、39.09 ps 至末帧未恢复初态，跨度 86.33、70.91 ps。其间各自出现 11、5 种集合，不能理解为同一种新配位持续了整个时段。保留结构风险。复算用 `python -m scripts.shell_events results/gpu_runs/beta_li3ps4_573K_m3gnet_2718`。

[第三个 M3GNet 种子 3141](../results/recheck/queue47/evidence/beta_li3ps4_573K_m3gnet_3141/diagnostics.json)通过输运数值检查。框架相干度中位数 0.052，P–S 第一峰 2.025 Å，逐皮秒四硫近邻集合保留率 100%。[三条共 30 段](../results/recheck/beta573/m3gnet_windows_1729_2718_3141.csv)均有结构告警，不采用 D。

[MACE 1729](../results/recheck/queue47/evidence/beta_li3ps4_573K_mace_1729/diagnostics.json)框架相干度中位数 0.582，[十个时间段](../results/recheck/beta573/windows_1729.csv)均无结构告警。三个等长块的 D 分别为 1.942、2.987、3.285 ×10⁻⁵ cm²/s，最大与最小之比 1.69。全程候选值 2.418×10⁻⁵ cm²/s 因分块不一致暂不采用。待同组所有种子结构判读完成后，按协议安排全组三条延长至 200 ps。

[CHGNet 3141](../results/recheck/queue47/evidence/beta_li3ps4_573K_chgnet_3141/diagnostics.json)通过数值检查，框架相干度中位数为 0.071，P、S 分别为 0.513、0.088，未检出持续换邻。[三种子全部 30 段](../results/recheck/beta573/chgnet_windows_1729_2718_3141.csv)的框架相干度均低于 0.35，不发布 D。

[MACE 2718](../results/recheck/queue47/evidence/beta_li3ps4_573K_mace_2718/diagnostics.json)的框架相干度中位数为 0.610，未出现持续换邻，[两个种子共二十段](../results/recheck/beta573/windows_1729_2718.csv)均无结构告警。均温 573.98 K，三个等长块的指数为 1.060、0.963、0.870。[预设网格](../results/recheck/queue47/evidence/beta_li3ps4_573K_mace_2718/offsets.csv)中 4/10 段满足长程位移要求，平移起点后仍有 991/1000 种满足两段达标。单种子 D 为 2.714×10⁻⁵ cm²/s，暂缺第二个合格种子。

[MACE 3141](../results/recheck/queue47/evidence/beta_li3ps4_573K_mace_3141/diagnostics.json)框架相干度中位数 0.607，[三条共三十段](../results/recheck/beta573/windows_1729_2718_3141.csv)均无结构告警。三个等长块的指数为 0.892、0.929、0.683，候选 D 分别为 2.179、2.787、1.474 ×10⁻⁵ cm²/s，分块未通过。全程候选值 2.442×10⁻⁵ cm²/s 不采用。仅 2718 通过，573 K 暂不能形成成组误差。本轮不追加延长。
