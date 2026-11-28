# Q2 数学建模与研究迭代归档 | Q2 model and evidence archive

源快照：`0d06ff058150ea87d3ba098ba341150fdb66173a`。收录第二问三条研究线、旧候选、全部可获得的源码与紧凑结果、历史图表、第五炉联合专项。不是重新训练、不是新 H1/H2 复算。原始文献/报告及实验材料的历史根仓库路径保留；本索引给出独立提交包的相应路径。

## 1. 现行结论及证据边界

| 研究线 | 方法 | 已归档的关键历史结果 | 现行解释 |
| --- | --- | --- | --- |
| Q2.1 六类过程曲线 | 非负积分三次 B 样条供氧；2 s局部均值+PCHIP烟气；解析积分；异常仅标记 | H0/H1累计氧阻断 MAE 2.141/2.182 m³；CO₂ 0.04708/0.04711、CO 0.12829/0.13189（原始通道单位）；20/20拟合成功；51候选异常 | 无独立高频流量真值；烟气浓度/流量单位待核实；时基相关结果须复核 |
| Q2.2 耗氧与烟气关系 | 剂量分段、边际关系、非重叠30 s块、炉次等权 | CO 随耗氧从约3.46至43.18后趋平台；CO₂第二阶段约18.34后下降；不支持统一线性比例 | 历史非时滞结论封存；不得据此断言绝对排放量或因果效应 |
| Q2.3 V2 E1–E6及最后复核 | 分工况、事件响应、动态滞后核、留炉、共同域、负对照和半合成 | 低/高供氧约2.41/4.84 m³/s；九炉直接60 s工况CO低/高42/43 s，CO₂42/58 s；配对差低减高-1/-16 s | 未稳健确认高流量短时滞，亦未否定机制；正式停止搜参 |
| 第五炉专项 | 时基审计、缺帧模拟、跨传感器、高维PCA、A/B/C盲验证 | C门槛MAE 9.384 s、位置覆盖69.8%，未通过≤5 s、≥85%门槛 | H1/H2双情景，H0历史；不补造观测、不恢复单一真时间轴 |

[第五炉最终封存决定](FIFTH_HEAT_TIMEBASE_CLOSURE.md) 优先于旧报告中的 H0 主情景或 H1 敏感性表述。H1为可计算均匀参考轴，H2为不规则缺帧机制假设，并非已知时间戳。所有时基敏感的历史数字需复算或明确敏感性界限。

## 2. Q2.1 — 曲线重构及算法演进

| 方法/实验 | 建模与报告 | 源码 | 结果 |
| --- | --- | --- | --- |
| 正式六曲线重构 | [提交报告](Q2_1_Gas_Curve_Reconstruction.md) / [原冻结报告](Q2_Archive/final/Q2_1_FINAL_FREEZE.md) | [finalization](../Source_Code/experiments/q2_finalization/) | [冻结汇总](../Results/Q2/final_freeze_2026-11-28/) · [重构验证](../Results/Q2/validation_2026-11-28/) |
| 供氧流量 V1–V4 | [历史流量研究](Q2_Archive/working/Q2_2_INSTANTANEOUS_FLOW_REPORT.md) | [V1–V4](../Source_Code/experiments/q2_instantaneous_flow/) | [全部版本](../Results/Q2/instantaneous_flow/) |
| 异常筛查 | [异常更新](Q2_Archive/working/Q2_2_FLOW_ANOMALY_UPDATE.md) | [v1](../Source_Code/experiments/q2_anomaly_review/v1/) | [审查及注入结果](../Results/Q2/anomaly_review/v1/) |
| 旧优化模型 | [原报告 HTML](Q2_Archive/final/q2_optimized/Q2_report.html) | [optimized](../Source_Code/experiments/q2_optimized/) · [共享 Q2 模块](../Source_Code/src/apmcm/q2/) | [optimized](../Results/Q2/optimized/) · [历史图](../Figures/Q2_Historical/optimized/) |

V1–V3 的预测型异质性研究与 V4 的氧流重构任务不同，不混用 R²、MAE；V4为重构模型，保留此前探索和失败记录。重构评分为历史阻断验证，不是现场高频真值。原始烟气观测不覆盖。

## 3. Q2.2 — 剂量、瞬时及累计关系

- [主报告](Q2_2_Oxygen_Dose_Relationships.md)、[原冻结关系研究](Q2_Archive/final/Q2_2_FINAL_RELATIONSHIP_STUDY.md)；[源码](../Source_Code/experiments/q2_relationship_study/)；[冻结关系表](../Results/Q2/relationship_study_final/)。
- [排放时基敏感性](Q2_Archive/working/Q2_2_EMISSION_TIMEBASE_REPORT.md)、[运行入口](../Source_Code/experiments/q2_emission_timebase/)、[结果](../Results/Q2/emission_timebase/)。
- [对齐比较](../Source_Code/experiments/q2_aligned_comparison/)、[紧凑表](../Results/Q2/aligned_comparison/tables/)、[图](../Figures/Q2_Historical/aligned_comparison/)；历史对齐数值不是纯输运时间。
- CO/CO₂表头浓度与题面 m³/s 冲突，详见 [单位审计](Q3_Physical_Chemistry_Audit_V2.md)。绝对体积、物质守恒与排放解释只作条件性结论。

## 4. Q2.3 — V2 sole formal delivery

[Final scope](Q2_3_Final_Delivery.md) · [V2 freeze](Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) · [H1/H2 replay](H1_H2_Delivery_Replay_and_Q2_3_V2.md) · [E2/E6 reimplementation](E2_E6_Reimplementation_and_Isolated_Validation.md). [V2 source](../Source_Code/experiments/q2_regime_delay_v2/) · [original V2 results](../Results/Q2/regime_delay_v2/) · [replayed V2 results](../Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/) · [E2/E6 evidence](../Results/E2_E6_Reimplementation/). V1 is summarized in [one historical note](Q2_3_V1_Historical_Note.md); no standalone V1 delivery assets. V2 better characterizes identification limits, not proven more accurate against physical truth.

## 5. 第五炉时基和联合恢复专项（Q2/Q3交叉）

[时基审计报告](Q2_Archive/final/timebase_audit/APMCM_Timebase_Audit_Report.md) · [入口](../Source_Code/experiments/q2_timebase_audit/) · [结果](../Results/Q2/timebase_audit/)；[缺失机制报告](../Results/Q2/missingness_mechanism/REPORT.md) · [高维报告](../Results/Q2/missingness_mechanism/highdim/REPORT.md) · [完整源码](../Source_Code/experiments/q2_missingness_mechanism/)。

[联合专项 A/B/C 原始归档](../Source_Code/experiments/q2_q3_joint_reconstruction/)（含 A原始ZIP、脚本、人工掩码、结果及日志；B/C源码、特征/模拟掩码归档与验证表）。A阶段盲定位未显示联合轴优于均匀轴；B机制模拟支持H2条件相容性；C门槛未通过，不得正式恢复第五炉。该专项为离线人工缺帧验证，不是在线 Q3 预测验证。A/B/C保留原始目录结构以支持原脚本读取及哈希核对，勿将模拟样本计为独立炉次。

## 6. 复现与交付边界

先按 [Supporting_Materials README](../README.md) 安装包、准备官方Data.zip。主线 Q2.1→Q2.2；Q2.3 V2 独立 [E1→E345→final_check](../Source_Code/experiments/q2_regime_delay_v2/README.md)。Q2.1导入路径、V1–V3输入/输出、V2 E1与排放时基路径做最小独立包适配。旧历史脚本保留原协议，部分需要原目录布局或明确CLI参数；特别是预白化/专用诊断可能依赖旧派生曲线或工作目录。未端到端复跑，不能宣称全部历史实验可从本包一键完成。

原始Data.zip、原始工作簿、原始等价缓存及六个大型逐点/原始更新事件表不重复提交；历史图另存 [Q2_Historical](../Figures/Q2_Historical/)，原报告的旧相对路径可能需要按本索引定位。人工缺帧专项的模拟掩码与归档结果保留，并非补造第五炉实测值。E2/E6完整源脚本和外部实验包在源仓库未找到，保留报告与已存结果，不能声称完整复现。未更新旧论文/最终提交ZIP；H1/H2统一复算仍为发布阻断项。
