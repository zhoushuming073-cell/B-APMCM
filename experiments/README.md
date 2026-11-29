# 实验索引

正式论文使用的输入、模型、运行入口和验证协议集中在[支撑材料复现说明](../Submission/Supporting_Materials/REPRODUCIBILITY.md)。本目录保留研究过程中使用的专项，包括早期比较和不同时间口径。各专项的配置、运行命令和生成路径以自己的说明和脚本为准。

## Q1 光谱

| 专项 | 入口 |
| --- | --- |
| 原生网格的连续重构 | [q1_spectral_reconstruction](q1_spectral_reconstruction/) |
| 光谱转折与阶段诊断 | [q1_spectral_transition](q1_spectral_transition/) |

## Q2 供氧、气体通道与时滞

| 专项 | 入口 |
| --- | --- |
| 过程曲线与异常 | [q2_finalization](q2_finalization/) · [q2_anomaly_review](q2_anomaly_review/) · [q2_instantaneous_flow](q2_instantaneous_flow/) |
| 等剂量与关系稳健性 | [q2_relationship_study](q2_relationship_study/) · [q2_lag_robustness](q2_lag_robustness/) |
| V2 表观时滞与工况比较 | [q2_regime_delay_v2](q2_regime_delay_v2/) · [正式复现](../Submission/Supporting_Materials/Source_Code/experiments/q2_regime_delay_v2/README.md) |
| 早期时滞识别与多轮验证 | [q2_delay_identification](q2_delay_identification/) · [q2_prewhitened_delay](q2_prewhitened_delay/) · [q2_lag_round2](q2_lag_round2/) · [q2_stage_matched_lag](q2_stage_matched_lag/) · [q2_final_validation](q2_final_validation/) |
| 时基、缺失与联合逆向恢复 | [q2_timebase_audit](q2_timebase_audit/) · [q2_emission_timebase](q2_emission_timebase/) · [q2_missingness_mechanism](q2_missingness_mechanism/) · [q2_q3_joint_reconstruction](q2_q3_joint_reconstruction/) |
| 早期对齐与优化比较 | [q2_aligned_comparison](q2_aligned_comparison/) · [q2_optimized](q2_optimized/) |

## Q3 跨炉预测

| 专项 | 入口 |
| --- | --- |
| 结项 H1/H2 复跑与敏感性 | [正式复跑](../Submission/Supporting_Materials/Source_Code/experiments/delivery_validation_h1_h2/README.md) · [补充实验与图件](../Submission/Supporting_Materials/Supplementary_Experiments/README.md) |
| 早期集成、初始光谱和因果光谱 | [q3_integrated_validation](q3_integrated_validation/) · [q3_spectral_gas_prediction](q3_spectral_gas_prediction/) · [q3_v5_causal_spectral](q3_v5_causal_spectral/) |
| 留炉划分、曲线迁移和梯度提升 | [q3_b_holdout](q3_b_holdout/) · [q3_curve_transfer](q3_curve_transfer/) · [q3_boosted_curve](q3_boosted_curve/) |
| 反馈协议 | [q3_feedback_ablation](q3_feedback_ablation/) · [q3_feedback_audit](q3_feedback_audit/) · [q3_feedback_fine_search](q3_feedback_fine_search/) |
| 工况、物理化学和阶段专家 | [q3_physical_process](q3_physical_process/) · [q3_physical_mechanism_v1](q3_physical_mechanism_v1/) · [q3_physical_chemistry_v2](q3_physical_chemistry_v2/) · [q3_stage_aware_v1](q3_stage_aware_v1/) |

[结果索引](../results/README.md) · [冻结研究结论](../RESEARCH_STATUS.md) · [正式交付](../Submission/README.md)
