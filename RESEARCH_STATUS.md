# 研究状态总账｜结项记录

**2026 年 11 月 30 日结项归档。** 本页以已发布论文和支撑材料的证据口径为准。按时间追加的早期研究日志和完整专项索引可从 [结项前的总账快照](https://github.com/zhoushuming073-cell/B-APMCM/blob/169928d2c3503e101aca16944e1350eec5b80a1b/RESEARCH_STATUS.md) 追溯。 [正式论文与支撑材料](Submission/README.md)

| 研究线 | 封存成果 | 证据边界 |
| --- | --- | --- |
| Q1 光谱 | 原生波长网格上的多尺度异常筛查、保守修复和双线性曲面。 [模型](Submission/Supporting_Materials/Mathematical_Models/Q1_Spectral_Reconstruction.md) · [十炉复算](Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q1/q1_full_reconstruction_summary.csv) | 人工注入只检验受控情景。自然异常、真实饱和峰顶和离线重构均有各自的解释边界。 |
| Q2.1 曲线 | 供氧采用非负积分 B 样条，烟气观测通道采用局部均值和 PCHIP。 [模型](Submission/Supporting_Materials/Mathematical_Models/Q2_1_Gas_Curve_Reconstruction.md) · [校验表](Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q2/core_validation.csv) | 区分留块误差、解析积分一致性和独立观测网格梯形差。四种 H2 候选未通过旧版观测网格阈值。 |
| Q2.2 氧剂量 | 以十炉共同氧剂量区间划分四阶段，按各段时长对通道信号加权。 [模型总账](Submission/Supporting_Materials/Mathematical_Models/FINAL_MODEL_REGISTER.md) · [阶段结果](Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q2/relationships_summary.csv) | 结果反映阶段性统计关联。CO/CO₂ 在题面与表头中的单位口径不一致，绝对流量和排放量缺乏校准依据。 |
| Q2.3 V2 时滞 | 180 秒窗表观响应偏移、工况配对、随机移位与半合成检验均已归档。 [最终口径](Submission/Supporting_Materials/Mathematical_Models/Q2_3_Final_Delivery.md) · [V2 封存报告](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) | 流量与时滞未表现出稳健的单调递减关系，物理输运时滞不可唯一识别。 |
| Q3 预测 | 供氧剂量功能先验、初始光谱适配、等炉权重岭回归及可选反馈，按嵌套十炉留一回放评估。 [统一模型比较](Submission/Supporting_Materials/Supplementary_Experiments/Figure_Assets/figures_data/fig12_q3_unified_model_comparison.csv) · [逐炉结果](Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q3/) | 仅使用发布时已有输入。报告分别标记无反馈与稀疏反馈、条件时钟、训练折提前量和评分域。性能属于同批十炉上的回顾性验证。 |
| 第五炉时基 | H1 对第五炉使用 1 秒间隔，其余各炉为 0.5 秒。H2 在 0.5 秒原始采样假设下考察四种条件缺帧时间轴。 [时基封存决定](reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md) | H0 保留为旧口径。第五炉真实时间戳、跨传感器同步和缺帧位置仍无法确认。 |

## 复核入口

- [数学模型总账](Submission/Supporting_Materials/Mathematical_Models/FINAL_MODEL_REGISTER.md)和[数值结果总账](Submission/Supporting_Materials/FINAL_RESULTS_REGISTER.csv)记录正式论述、结果及证据路径。
- [H1/H2 独立复跑](Submission/Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md)记录核心过程曲线、逐点预测与 Q2.3 V2 的复核。 [技术验收](Submission/QA/FINAL_QA_REPORT.md)
- [数据说明](data/README.md)指向更正版附件、审计和 SHA-256。 [实验索引](experiments/README.md) · [结果索引](results/README.md) · [历史归档](archive/README.md)
