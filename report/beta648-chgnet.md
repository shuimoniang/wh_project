# β-Li₃PS₄ 648 K 的 CHGNet 重复实验

两个独立种子均通过输运数值检查，框架相干度中位数分别为 0.06655 和 0.06596。按十个 10 ps 区间划分，[20 个区间](../results/recheck/beta648/chgnet_windows_1729_2718.csv)全部低于 0.35 门槛。1729 曾出现持续 3.65 ps 的硫近邻变化，2718 未检测到持续换邻。两者均标记结构风险，暂不发布 D。

![分段结构与运动](../results/recheck/beta648/chgnet_windows_1729_2718.svg)

[2718 的逐离子与骨架诊断](../results/recheck/queue47/evidence/beta_li3ps4_648K_chgnet_2718/diagnostics.json)显示均温约 648.47 K，P–S 第一峰为 2.075 Å，逐皮秒检查的近邻保持率为 100%。相对初始构型的四面体转角中位数约 131°，硫子晶格相干度仅 0.084。局部近邻身份保持并不保证晶体有序。20 ps 锂 MSD 达到 119.25 Å²，不能将其直接解释为稳定 β 相的快速扩散。当前证据不足以认定发生热力学相变。

[1729 的全程记录](../results/recheck/batch51/qc/beta_li3ps4_648K_chgnet_1729/production_qc.json)与[2718 的全程记录](../results/beta_follow_qc/beta_li3ps4_648K_chgnet_2718/production_qc.json)保留各自判定。在分析环境中执行 `python -m scripts.beta_windows --temperature 648 --model chgnet 1729 2718` 可复算分段结果。

[3141](../results/recheck/queue47/evidence/beta_li3ps4_648K_chgnet_3141/diagnostics.json)在 23500 步后从原检查点续算，数值通过，全程相干度中位数 0.064。[三条合计 30 段](../results/recheck/beta648/chgnet_windows_1729_2718_3141.csv)均有结构告警。三条均不发布 D。
