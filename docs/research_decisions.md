# 结项研究决策

2026 年 11 月 30 日归档。决策证据见 [研究状态总账](../RESEARCH_STATUS.md) 和 [正式论文](../Submission/Final_Release/Bapmcm26314736.pdf)。

1. 使用官方更正版十炉数据，并保留原生波长网格和原始观测。 [校验值](../data/metadata/checksums.sha256)
2. 采用 H1 和四种 H2 条件时基，H0 留作历史比较。第五炉的真实缺帧位置和时钟仍不可识别。 [第五炉封存](../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md)
3. Q1 按离线光谱重构评价。保守修复、截顶数据和连续插值分别报告。 [Q1 模型](../Submission/Supporting_Materials/Mathematical_Models/Q1_Spectral_Reconstruction.md)
4. Q2 将过程重构、氧剂量统计和 V2 时滞对应到不同证据。气体通道积分和表观时滞按条件解释。 [模型总账](../Submission/Supporting_Materials/Mathematical_Models/FINAL_MODEL_REGISTER.md)
5. Q3 采用嵌套按炉留一与发布时点的信息边界。正式比较保留无反馈、5 秒和 15 秒反馈，固定提前量网格作为敏感性分析。 [Q3 证据与复现](../Submission/Supporting_Materials/Supplementary_Experiments/README.md)
