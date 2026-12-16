# β-Li₃PS₄ 498 K

[CHGNet 1729](../results/recheck/queue47/evidence/beta_li3ps4_498K_chgnet_1729/diagnostics.json)通过输运数值检查，但框架相干度中位数仅 0.080。[十个时段](../results/recheck/beta498/chgnet_windows_1729.csv)相干度均低于 0.35。P–S 第一峰 2.075 Å，逐皮秒采样近邻保留率 100%。保留结构告警，不发布 D。复算分段用 `python -m scripts.beta_windows --temperature 498 --model chgnet 1729`。

## M3GNet 三次重复

[种子 3141](../results/recheck/queue47/evidence/beta_li3ps4_498K_m3gnet_3141/diagnostics.json)由 107500 步接续至 110000 步，仍计一个种子。数值检查通过，相干度中位数 0.052，逐皮秒近邻保留率 100%。[三条共 30 段](../results/recheck/beta498/m3gnet_windows_1729_2718_3141.csv)全部低于 0.35。保留结构告警，不采纳 D。分析环境复算用 `python -m scripts.beta_windows --temperature 498 --model m3gnet 1729 2718 3141`。

[CHGNet 2718](../results/recheck/queue47/evidence/beta_li3ps4_498K_chgnet_2718/diagnostics.json)全程相干度中位数 0.096，数值通过。[两个种子共 20 段](../results/recheck/beta498/chgnet_windows_1729_2718.csv)均低于 0.35，保留结构风险。

[MACE 1729](../results/recheck/queue47/evidence/beta_li3ps4_498K_mace_1729/diagnostics.json)的框架相干度中位数 0.683，[十段](../results/recheck/beta498/windows_1729.csv)均无结构告警。三个等长块的指数为 0.872、0.725、0.704，D 分别为 14.56、8.90、7.69 ×10⁻⁶ cm²/s。[预设网格](../results/recheck/queue47/evidence/beta_li3ps4_498K_mace_1729/offsets.csv)没有达标的长程位移时段，平移起点 1000 次最多仅一段达标。全程候选 D 为 9.28×10⁻⁶ cm²/s，分块和长程位移均未通过，暂不采用。
