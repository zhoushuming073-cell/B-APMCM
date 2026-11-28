# Q2.3 V2 最终收尾验证与重新封存（2026-11-28）

**决策：带证据限制重新封存 Q2.3。** 团队要求最后复核后停止模型搜索。V1 冻结记录、V2 E1–E6 及所有反例原样保留；Q1、Q2.1、Q2.2 非时滞部分不变。本文替代 V2 研究开放状态，不宣称精确物理输运时滞已识别。Q3 对齐仍需独立验证。

## 外部思路与独立设计
参考用户提供的网友截图（滚动去趋势、正向互相关、120–240 s窗口、流量三组）。其报告低/中/高42.8/35.5/13.2 s和合成恢复零误差；缺滚动尺度、滑窗搜索域、清洗细节及原始代码，无法逐项复现；180 s窗内搜索240 s若无窗外响应则无共同重叠支持。未复制其算法、数据清洗或结果，不以匹配其数值为目的。沿用既有冻结氧流重构、原始烟气观测，2 s等宽块均值；最后不足2 s丢弃。各信号全炉居中滚动均值去趋势（离线），逐窗对候选延迟的相同长度输入/响应分别中心化并归一化，取最大正向 Pearson；响应可跨出输入窗。主口径九个非争议炉，180 s窗/90 s步长，滚动60 s，滞后0–90 s、步长2 s；候选上限缩小时维持原90 s可用支持域，不因上限改变窗口。按窗口原始重构供氧中位数三分位分组。另作120/240 s窗、30/120 s滚动、30/60 s滞后上限、SG供氧中心差分、H0/H1全十炉、绝对相关共11配置×2气体。SG为约10 s三阶平滑后梯度，不替换正式Q2.1曲线；未复刻网友Hampel清洗及全炉240 s FFT。各设置为收尾探索选取，不是独立预注册。

E1输入 profiles.csv SHA256 73920168fbf378fcbea363e64f6de56c0daf0d68a32e6e489f29ec55311ef699；regimes.csv SHA256 a5d033ce36ce898bd398e0c4e2ec756ca0a1fed836d3ea6bc620b6bb2ac31fe5。官方 Data.zip SHA256 cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727，本轮均核对一致。

## 长窗互相关结果
| 配置 | CO低/中/高 s | CO₂低/中/高 s |
|---|---|---|
| 180 s主 | 28/47/38 | 46/59/39 |
| 120 s | 42/52/35 | 36/42/46 |
| 240 s | 40/52/42 | 46/30/38 |
| 滚动30 s | 36/45/36 | 38/42/42 |
| 滚动120 s | 36/50/39 | 38/35/42 |
| 上限30 s | 26/7/12 | 30/30/15 |
| 上限60 s | 26/47/30 | 40/32/36 |
| SG | 32/49/31 | 46/53/41 |
| H0全十炉 | 28/48/32 | 46/70/40 |
| H1全十炉 | 34/47/40 | 46/61/39 |
| 绝对相关 | 38/59/60 | 40/52/37 |

主配置49窗/气体；三分位边界4.825、4.925 m³/s，组代表流量4.745/4.872/5.147，非真实低/高工况。仅4炉能形成组内高低对照，低减高的炉次中位差CO +1.5、CO₂ -0.5 s。30 s上限CO₂非递增但边界命中率65.3%。11配置中仅该配置CO₂非递增，CO无。方向不稳健。

## 直接分工况（E1边界）
取九炉首个低流量（段平均<3.5）及最长较高流量（>=3.5）分段，各分段截取非重叠40/60 s等长窗口，确保90 s响应支持；按炉先取窗口中位，再跨炉等权。6配置×2气体；响应允许跨过供氧工况，不能排除事件叠加。主描述60 s窗、60 s滚动：9个低窗、63个高窗，9炉均成对；CO炉次低/高中位42/43 s，配对差中位-1 s，4/9炉低>高；CO₂ 42/58 s，配对差-16 s，2/9炉低>高。6配置中CO配对差范围-10至+4 s，CO₂ -40至+4 s；未稳定支持方向。

## 负对照和半合成
主长窗每气体300次对各炉去趋势烟气作随机循环移位，保持窗、流量组及去趋势供氧不变；零对照非递增比例CO 13.67%、CO₂ 12.33%，低减高差的经验单侧尾部比例0.754、0.292。直接工况每气体每配置300次同类对照，主配对差经验尾部比例0.419、0.831。共4200个移位面板。循环移位可能破坏真实非平稳反应结构，只作条件负对照，不称严格p值或独立确认。

在2 s已去趋势层注入真实氧枪信号恒定延迟10/30/60/80 s，其他炉去趋势气体作循环经验背景噪声，按全炉标准差标定SNR .15/.5/1；每气体每场景100次、2400面板。主窗估计平均MAE CO 28.23/19.20/11.93 s、CO₂ 26.83/16.96/10.25 s；±6 s命中率CO 25.28/53.36/73.17%，CO₂ 31.03/59.35/77.22%。非原始计数器层端到端模拟，非物理仿真；仅说明现实波动背景下零误差不能一般化。

## 最终论文建议与停止条件
1. 题设方向作为条件性物理先验，不将探索性递减结果或强约束拟合当实证；本数据未稳定确认，也未否定其机制。
2. E1确认约2.41/4.84 m³/s基本供氧工况；九炉CO₂记录起点到阈值起升46.5–51.5 s另作表观响应描述，不等同纯输运。旧14 s、CO48/24 s及共享72 s均为依赖方法的候选，不作唯一物理真值。报告本轮长窗及直接工况的结果、边界命中与负对照。
3. Q3的预测提前量在训练炉内独立选取并明确评分域，不能直接移植Q2未识别的秒数。第五炉H1仍仅敏感性；原始单位争议未解决。无新独立时间锚点或真实工艺信息，不继续搜参；后续仅论文整合、代码与数据归档维护。解封须团队重新决策。
4. 本轮完整复现包 Q2_Final_Delay_Verification.zip（SHA256 bba471b1fcaec109f15b492fb69f9fdb232bc4fb91fc95eabb84d7bfa07e04a0），含run.py、stage.py、逐窗/逐炉/模拟CSV及日志；最终收尾已归档两张原始紧凑表：[工况对照](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Results/Q2/regime_delay_v2/final_check/stage_summary.csv)、[已知时滞恢复](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Results/Q2/regime_delay_v2/final_check/simulation_summary.csv)；完整重复记录仍在交付包。各配置同一批十炉反复研究，无独立新炉确认。

历史：[V1 historical note](Q2_3_V1_Historical_Note.md) · [E1](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q2_Archive/working/Q2_3_REGIME_DELAY_V2_E1_REPORT.md) · [E2](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q2_Archive/working/Q2_3_REGIME_DELAY_V2_E2_REPORT.md) · [E3–E5](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q2_Archive/working/Q2_3_REGIME_DELAY_V2_E345_REPORT.md) · [E6](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q2_Archive/working/Q2_3_JOINT_TRANSPORT_REVIEW.md)。


**交付更新：** [V2 最终交付索引](Q2_3_Final_Delivery.md) 统一最新 H1/H2 复跑及 E2/E6 独立重实现证据。原始结果保留；现行第五炉 H1/H2 口径优先于本文旧 H1 敏感性描述。
