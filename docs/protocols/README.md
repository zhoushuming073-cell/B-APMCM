# 结项实验协议

- **数据与时基。** 使用校验后的官方更正版。各炉保留原生波长和炉次号。H1 与四种 H2 候选分别报告，第五炉真实时间轴仍不可识别。 [数据校验](../../data/metadata/checksums.sha256) · [时基决策](../../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md)
- **Q1。** 分开解释人工注入、真实峰遮挡和实际修复。饱和点采用明确标注的情景。离线曲面允许双向邻域。 [模型与验证](../../Submission/Supporting_Materials/Mathematical_Models/Q1_Spectral_Reconstruction.md)
- **Q2。** 比较时统一采样口径和评分域，分别报告留块误差、数值积分差和表观时滞。气体误差按记录通道单位描述。 [模型总账](../../Submission/Supporting_Materials/Mathematical_Models/FINAL_MODEL_REGISTER.md)
- **Q3。** 外层按炉次留一，内层在训练炉中选择参数、反馈权重和候选。以发布时可得信息构造特征，比较相同的时钟、预测提前量、目标和反馈条件。 [独立复跑](../../Submission/Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md)
- **复现。** 从已校验的官方附件运行正式脚本。输出位置、运行依赖与校验入口见 [支撑材料复现说明](../../Submission/Supporting_Materials/REPRODUCIBILITY.md)。
