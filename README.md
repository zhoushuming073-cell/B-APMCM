# 2026 APMCM B 题研究仓库

本仓库用于 2026 年 APMCM B 题的建模、实验、复核与竞赛材料整理，研究对象为转炉火焰光谱、供氧过程及 CO/CO₂ 烟气观测通道。仓库保存原始数据审计、连续重构方法、实验代码、冻结结果、研究报告和支撑材料。

正式分析使用更正版十个炉次，共 **13,589 行、每行 2,047 个原生光谱通道**。研究结论、证据等级和未决事项以 [研究状态总账](RESEARCH_STATUS.md) 为准；赛事支撑材料的当前执行范围以 [SUPPORT_HANDOFF](Submission/Supporting_Materials/SUPPORT_HANDOFF.md) 和 [放行清单](Submission/RELEASE_CHECKLIST.md) 为准。

> **当前交付状态（2026-11-29）：仅推进支撑材料交接，尚未达到最终赛事上传条件。** 现有论文 PDF、阅读版、LaTeX 源稿和支撑 ZIP 均来自较早研究快照，不应直接视为最终版本或上传文件。

## 当前研究状态

| 研究线 | 状态 | 当前结论与限制 |
| --- | --- | --- |
| 第一问：光谱连续重构 | **F · 已封存** | 十炉全量复算；保守异常修复、饱和情景和双线性连续重构已冻结。模板估值不是真实峰顶，离线双向修复也不等于在线算法。 |
| 第二问 2.1：过程曲线 | **F/H · 数值封存** | 非负积分 B 样条估计供氧通道，k2/PCHIP 重构烟气通道；51 个异常候选仅标记，原始数据未修改。CO/CO₂ 的真实单位仍待数据字典确认，通道积分不能直接称为绝对排放量。 |
| 第二问 2.2：非时滞关系 | **F/H · 维持封存** | 累计耗氧—烟气通道关系及阶段边际结果保留；物理解释受单位问题限制，不再扩展同批数据上的模型搜索。 |
| 第二问 2.3：工况条件时滞 V2 | **F/H · 重新封存** | 最终复核未稳健识别“高流量对应更短时滞”，也未识别绝对物理输运时滞。互相关峰位仅表示表观/有效响应偏移，不能当作管道运输时间。V1 仅保留历史说明。 |
| 第三问：烟气通道预测 | **E/H · 探索性** | 已比较光谱融合、曲线迁移、残差树、神经网络、梯度提升和阶段专家。CO 梯度提升、CO₂ 残差树及阶段专家仍是候选，不是最终模型；十炉反复探索不构成独立外部验证。 |
| 第五炉时基与缺失机制 | **F/H · 专项终止** | H0 退出正式分析，仅留历史记录；H1/H2 为当前双情景。H2 是证据相对更强的机制解释，不是已确认的真实时间轴。C 阶段未通过预登记门槛，不进行逐帧时间轴恢复。 |
| H1/H2 支撑验证 | **阶段性完成** | 已完成选定核心流程复跑、主要结果核验及 E2/E6 独立重实现；这不等于所有历史候选均已重跑，也不代表最终支撑 ZIP 或论文已放行。 |

**证据等级：** F = 已封存；E = 探索性实证；H = 待验证假设；P = 待完成。封存表示研究决策和版本被冻结，不代表物理真值已被独立确认。

第五炉的现行口径以 [时基专项最终封存决定](reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md) 为准。H1/H2 的候选轴、模型复算和证据边界见 [H1/H2 阶段性验证报告](Submission/Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Validation.md) 与 [独立复跑报告](Submission/Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md)。

## 数据与可复现环境

官方更正版数据位于 \`data/raw/official/Data.zip\`，由 Git LFS 管理。SHA-256：

\`\`\`text
cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727
\`\`\`

以下命令在仓库根目录运行。依赖锁文件针对 Windows / CPython 3.13 环境解析：

\`\`\`powershell
git lfs pull
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
python scripts/verify_data.py
python -m pytest
\`\`\`

如果只需运行已封存的主要专项，可使用：

\`\`\`powershell
python experiments/q1_spectral_reconstruction/run.py
python scripts/verify_q1_outputs.py
python experiments/q2_finalization/run.py
python experiments/q2_relationship_study/run.py
python experiments/q2_lag_robustness/run.py
python experiments/q2_stage_matched_lag/v1/run.py
python experiments/q2_stage_matched_lag/v2/power_identifiability.py
\`\`\`

Q2.3 V2 的 E1 供氧工况审计：

\`\`\`powershell
python experiments/q2_regime_delay_v2/e1.py
\`\`\`

批量入口仅覆盖脚本显式注册的专项，不代表仓库内全部实验：

\`\`\`powershell
python scripts/run_all.py --help
python scripts/run_all.py q2_optimized
python scripts/run_all.py q3_spectral_gas_prediction
python scripts/run_all.py
python scripts/build_figures.py
\`\`\`

批量复算写入各实验的 \`rerun/\` 目录；重绘图形写入 \`results/rebuilt_figures/\`，不会覆盖已冻结结果。未独立复核的探索性实验不会自动加入默认批量运行。各专项的完整输入、参数、输出和限制，以对应实验 README 与报告为准。

## 研究导航

| 内容 | 主要入口 |
| --- | --- |
| 最新研究状态与决策 | [RESEARCH_STATUS.md](RESEARCH_STATUS.md) |
| 数据审计与校验 | [正式数据](data/raw/official/Data.zip) · [审计表](data/metadata/audit.csv) · [SHA-256 清单](data/metadata/checksums.sha256) |
| 第一问：光谱重构 | [封存记录](reports/final/q1/第一问封存记录.md) · [实验入口](experiments/q1_spectral_reconstruction/README.md) · [十炉复算汇总](results/q1/finalization/q1_full_reconstruction_summary.csv) |
| 第二问 2.1：过程曲线 | [正式封存报告](reports/final/Q2_1_FINAL_FREEZE.md) · [复算入口](experiments/q2_finalization/) · [流量 V4](experiments/q2_instantaneous_flow/v4/) |
| 第二问 2.2：耗氧—烟气关系 | [最终研究报告](reports/final/Q2_2_FINAL_RELATIONSHIP_STUDY.md) · [补充稳健性检验](reports/final/Q2_2_LAG_HYPOTHESIS_ROBUSTNESS.md) |
| 第二问 2.3：V2 时滞复核 | [V2 最终复核与重新封存](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) · [实验入口](experiments/q2_regime_delay_v2/) |
| 第三问：预测模型与物理审计 | [梯度提升报告](reports/working/第三问梯度提升追加实验20个R2.md) · [曲线迁移报告](reports/working/第三问异质性曲线机器学习与方差.md) · [阶段专家报告](reports/working/Q3_STAGE_AWARE_PREDICTION_V1.md) · [单位与物理化学审计](reports/working/Q3_PHYSICAL_CHEMISTRY_AUDIT_V2.md) |
| 第五炉时基与缺失机制 | [最终封存决定](reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md) · [联合逆向恢复专项](experiments/q2_q3_joint_reconstruction/README.md) |
| H1/H2 核心复跑与 Q2.3 V2 验证 | [复跑报告](Submission/Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md) · [执行入口](Submission/Supporting_Materials/Source_Code/experiments/delivery_validation_h1_h2/README.md) |
| E2/E6 独立重实现 | [独立实现与隔离环境验证报告](Submission/Supporting_Materials/Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md) |
| Q1/Q2.1 附录图件 | [图件清单与口径说明](Submission/Supporting_Materials/Figures/appendix/figure_manifest.md) |
| 竞赛支撑材料交接 | [交接说明](Submission/Supporting_Materials/SUPPORT_HANDOFF.md) · [交付目录说明](Submission/README.md) · [最终放行清单](Submission/RELEASE_CHECKLIST.md) |

## 交付状态与使用边界

当前 \`Submission/\` 是支撑材料交接区。按现行团队安排，本阶段只处理支撑材料；论文、AI 使用说明暂缓，承诺书需要队员自行签署。支撑材料核心流程虽已完成选定 H1/H2 复跑，E2/E6 也有独立重实现，但原始 E2/E6 完整 runner 未恢复，独立重实现不能冒充原始源码复现。

**当前仍不得标记为“最终可上传”：**

- 现有论文 PDF、阅读版和 LaTeX 源稿基于较早研究快照，尚未按第五炉 H1/H2 决策完成全文更新。
- 现有支撑 ZIP 是旧快照；需要从完整、经核验的支撑材料树重新构建，并检查文件清单、CRC、哈希和 200 MB 限制。
- 离线隔离环境中的核心复跑已通过，但正常上游依赖安装、完整支撑包测试及最终 ZIP 验收仍是独立事项。
- H2 候选轴是预先设定的敏感性情景，不是恢复出的真实采样时间戳；任何结果均须保留条件性表述。

因此，**[Submission/RELEASE_CHECKLIST.md](Submission/RELEASE_CHECKLIST.md) 当前结论为 NOT READY FOR FINAL UPLOAD**。结构校验或 ZIP 构建成功，只能证明相应打包检查通过，不能替代科学复核、论文一致性审查或赛事系统最终确认。

## 目录结构

| 目录 | 职责 |
| --- | --- |
| \`configs/\` | 数据位置、模型参数、实验输入与复算配置 |
| \`docs/\` | 赛题资料、官方规范、方法与验证协议 |
| \`data/\` | 原始附件、提取数据、处理数据及审计 |
| \`src/apmcm/\` | 数据读取和 Q1–Q3 核心代码 |
| \`experiments/\` | 各专项的独立运行入口与说明 |
| \`results/\` | 实验输出、冻结表格和图形 |
| \`reports/\` | 工作报告、最终报告和论文材料占位目录 |
| \`Submission/\` | 竞赛论文历史快照、支撑材料交接区与放行清单 |
| \`archive/\` | 迁移前交付包、被替代实验及历史材料 |
| \`scripts/\` | 数据校验、批量运行和图形构建脚本 |
| \`tests/\` | 自动化测试 |

## 研究与 Git 协作约定

- \`main\` 是长期维护和集成分支；有明确隔离需求时再建立短期专项分支。
- 新实验必须记录数据版本、信息集、验证协议、运行入口、输出路径、证据等级和复跑状态。
- 已封存结果不直接覆盖；模型或口径变更时建立新版本并说明原因。
- 严格区分冻结结论、探索性结果、待验证假设和历史对照；同一批十炉上的多轮调参不能包装成独立验证。
- Q3 预测特征必须遵守发布时间的信息边界；不能使用未来观测、整炉归一化或最终累计耗氧构造实时输入。
- CO/CO₂ 单位未核实前，统一称为烟气观测通道；不宣称绝对流量、绝对排放量或完整物质守恒结论。
- 新增研究专项时，同步更新 [研究状态总账](RESEARCH_STATUS.md)、对应实验说明和本页导航。
