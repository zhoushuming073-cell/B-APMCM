# 2026 APMCM B 题研究仓库

转炉火焰光谱连续重构、供氧与烟气响应时滞分析。正式分析使用更正版十个炉次，共 13,589 帧。本仓库保存数据审计、模型代码、实验协议、冻结结果和研究报告。

## 当前研究边界

最新研究状态、推荐模型、证据等级、待决问题及全部专项索引见 **[RESEARCH_STATUS.md](RESEARCH_STATUS.md)**（2026-11-29 更新）。

- **第一问：已封存。** 十炉全量复算，保守异常修复、饱和情景和双线性连续重构已冻结；模板值不是真实峰顶。
- **第二问 2.1：数值曲线已封存，绝对流量/排放解释待核实。** 非负积分 B 样条估计供氧通道，k2/PCHIP 重构烟气通道；51 个异常候选仅标记，原始数据不修改。Q3 V2 的条件氧平衡审计发现，若 CO/CO₂按同基准 m³/s 解释，COx 氧当量为累计氧枪供氧的 2.93–6.53 倍；单位冲突未解决前，累计 CO/CO₂只能称为通道积分，不能宣称绝对排放量。
- **第二问非时滞关系研究：维持封存（2026-11-28）。** 累计耗氧—烟气通道、通道积分与阶段边际关系保留原结果及单位限制；历史时滞四轮及最终验证保留，见[原最终报告](reports/final/Q2_2_FINAL_RELATIONSHIP_STUDY.md)。
- **第二问 Q2.3 时滞 V2：带证据限制重新封存。** E1–E6及最后独立互相关复核完成。约2.41/4.84 m³/s供氧工况稳定，但直接工况与长窗检验均未确认递减时滞，14/48/24/72 s不作物理真值；停止同批数据搜参，Q3提前量独立验证。[V2 最终复核与重新封存](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md)。
- **第三问：探索性。** 已完成光谱融合、曲线迁移、残差树、神经网络、梯度提升和物理过程实验；CO 梯度提升与 CO₂ 残差树为当前候选，非最终模型。光谱增量须按相同信息集及评分域审查。
- **第三问阶段与单位审计。** 阶段专家 V1 在共同支持域下将 CO₂宏平均 R²由 0.134 提升至 0.569，CO 提升有限；但光谱尚未证明额外阶段识别能力，CO₂尾部反转仍未解决。新增物理化学审计 V2：同基准 m³/s 解释不通过条件氧平衡，十炉 COx 氧当量/氧枪累计供氧为 2.93–6.53 倍；尾段 CO₂通道上升、CO下降、COx通道和下降、表观 CO₂份额上升均为 10/10。由于通道单位未确认，撤回“总碳气体流量下降”的解释，不把通道和当作排放量。
- **第五炉：专项正式终止，H1/H2 双口径冻结。** H0 退出正式分析（非统计证伪）；H2 为优先机制解释，H1 为可计算参考情景。真实时间轴与同步性未识别；既有 H0/H1 结果仅供历史审计，受时基影响的论文结果须按 H1/H2 复算后方可引用。[最终封存决定](reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md)。
- **第五炉联合逆向恢复 A/B/C 验证进展。** A 已执行，B 独立机制鉴别支持 H2；C 启动门槛未通过，不正式重建第五炉。[专项入口](experiments/q2_q3_joint_reconstruction/README.md) · [B/C 实验报告](experiments/q2_q3_joint_reconstruction/phase_bc/README.md)。

## 快速开始

以下命令均在仓库根目录运行。依赖锁按 Windows / Python 3.13 环境解析。

```powershell
git lfs pull
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
python scripts/verify_data.py
python -m pytest
```

已封存 Q1 和 Q2.1 可分别复算：

```powershell
python experiments/q1_spectral_reconstruction/run.py
python scripts/verify_q1_outputs.py
python experiments/q2_finalization/run.py
python experiments/q2_relationship_study/run.py
python experiments/q2_lag_robustness/run.py
python experiments/q2_stage_matched_lag/v1/run.py
python experiments/q2_stage_matched_lag/v2/power_identifiability.py
```

Q2.3 V2 的 E1 供氧工况审计可单独复算（探索性，不估计烟气时滞）：

```powershell
python experiments/q2_regime_delay_v2/e1.py
```

默认读取 `data/interim/extracted/process.csv` 和 `results/q2/instantaneous_flow/v4/flow_summary.csv`，输出到 `results/q2/regime_delay_v2/e1/rerun/`，不覆盖冻结结果。方法与证据边界见 [E1 执行报告](reports/working/Q2_3_REGIME_DELAY_V2_E1_REPORT.md)。

查看既有批量实验入口（仅覆盖脚本注册的专项，不含全部新增实验）：

```powershell
python scripts/run_all.py --help
python scripts/run_all.py q2_optimized
python scripts/run_all.py q3_spectral_gas_prediction
python scripts/run_all.py
python scripts/build_figures.py
```

批量复算输出到各实验的 `rerun/` 目录，重绘图形输出到 `results/rebuilt_figures/`。**尚未独立复核的探索性实验不会自动加入默认批量运行**；Q2.3 预白化实验如需单独检查，可运行：

```powershell
python experiments/q2_prewhitened_delay/run.py
```

该脚本默认输出到 `results/q2/prewhitened_delay/rerun/`，不会覆盖已归档的 `tables/` 结果。具体边界见 [实验说明](experiments/q2_prewhitened_delay/README.md) 和 [Q2.3 研究报告](reports/working/Q2_3_PREWHITENED_DELAY_REPORT.md)。

## 研究导航

| 研究线 | 报告 / 入口 | 冻结结果 |
| --- | --- | --- |
| 数据与审计 | [正式数据](data/raw/official/Data.zip) · [审计表](data/metadata/audit.csv) · [SHA-256](data/metadata/checksums.sha256) | [数据审计说明](archive/original_full_experiment_package/APMCM_Full_Experiments/README.md) |
| 第一问：光谱重构 | [封存记录](reports/final/q1/第一问封存记录.md) · [复算入口](experiments/q1_spectral_reconstruction/README.md) | [十炉复算总账](results/q1/finalization/q1_full_reconstruction_summary.csv) · [窄峰遮挡指标](results/q1/tables/q1_peak_mask_fit_metrics.csv) |
| 第二问 2.1：正式封存 | [封存报告](reports/final/Q2_1_FINAL_FREEZE.md) · [复算入口](experiments/q2_finalization/) | [冻结 QA](results/q2/final_freeze_2026-11-28/) · [重构验证](results/q2/validation_2026-11-28/) |
| 第二问关系与历史时滞 V1：原结果保留 | [最终研究报告](reports/final/Q2_2_FINAL_RELATIONSHIP_STUDY.md) · [补充稳健性检验](reports/final/Q2_2_LAG_HYPOTHESIS_ROBUSTNESS.md) · [复算入口](experiments/q2_relationship_study/) | [关系结果](results/q2/relationship_study_final/) |
| 第二问 Q2.3 工况条件时滞 V2：重新封存 | [V2 最终复核与重新封存](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) · [最终复核代码](experiments/q2_regime_delay_v2/final_check/) · [E1–E5](reports/working/Q2_3_REGIME_DELAY_V2_E345_REPORT.md) · [E6](reports/working/Q2_3_JOINT_TRANSPORT_REVIEW.md) | 保留历史结果，未识别绝对时滞 |
| 第二问高流量—短时滞假说检验 | [实验入口](experiments/q2_lag_robustness/) · [检验报告](reports/final/Q2_2_LAG_HYPOTHESIS_ROBUSTNESS.md) | [紧凑结果](results/q2/lag_hypothesis_robustness/) |
| 第二问第三轮：同炉同耗氧进度匹配（封存后补充） | [实验入口](experiments/q2_stage_matched_lag/v1/) · [第三轮报告](reports/final/Q2_3_STAGE_MATCHED_LAG_ROUND3_ADDENDUM.md) | [紧凑结果与 QA](results/q2/stage_matched_lag_2026-11-28/) |
| 第二问第四轮：流量—时滞可识别性与功效审计 | [实验入口](experiments/q2_stage_matched_lag/v2/) · [第四轮报告](reports/final/Q2_3_STAGE_MATCHED_LAG_ROUND4_POWER_AUDIT.md) | [匹配、回归、功效与 QA](results/q2/round4_identifiability_2026-11-28/) |
| 第二问 2.1：解析供氧 V4、异常筛查 | [流量 V4](experiments/q2_instantaneous_flow/v4/) · [异常检测 V1](experiments/q2_anomaly_review/v1/) · [更新报告](reports/working/Q2_2_FLOW_ANOMALY_UPDATE.md) | [V4 结果](results/q2/instantaneous_flow/v4/) · [异常候选](results/q2/anomaly_review/v1/) |
| 第二问：第五炉缺失机制 | [实验说明](experiments/q2_missingness_mechanism/) · [研究报告](results/q2/missingness_mechanism/REPORT.md) | [模拟结果](results/q2/missingness_mechanism/) |
| 第五炉 Q2/Q3 联合逆向恢复 | [A 完整复现](experiments/q2_q3_joint_reconstruction/phase_a/) · [B 计划](experiments/q2_q3_joint_reconstruction/Phase_B_Plan.md) · [C 计划](experiments/q2_q3_joint_reconstruction/Phase_C_Plan.md) | A/B 已运行；C 门槛检验未通过，专项终止；H1/H2 论文复算待办 |
| 第二问：对齐比较 | [实验入口](experiments/q2_aligned_comparison/) | [结果](results/q2/aligned_comparison/) |
| 第二问：优化实验 | [优化实验报告](reports/final/q2_optimized/Q2_report.pdf) | [90 秒窗口证据](results/q2/delay_identification/tables/final_delay_evidence_summary.csv) |
| 第二问：时基审计 | [时基审计报告](reports/final/timebase_audit/APMCM_Timebase_Audit_Report.pdf) | [时基审计结果](results/q2/timebase_audit/) |
| 第二问 2.2：累计排放时基（历史敏感性） | [历史报告](reports/working/Q2_2_EMISSION_TIMEBASE_REPORT.md) · [实验入口](experiments/q2_emission_timebase/) | [历史结果](results/q2/emission_timebase/) |
| 第二问 2.2：瞬时流量 V1–V3（历史模型探索） | [历史报告](reports/working/Q2_2_INSTANTANEOUS_FLOW_REPORT.md) · [实验入口](experiments/q2_instantaneous_flow/) | [历史结果](results/q2/instantaneous_flow/) |
| 第二问 2.3：原时滞识别（历史对照） | [实验入口](experiments/q2_delay_identification/) | [历史结果](results/q2/delay_identification/) |
| 第二问 2.3：预白化时滞（历史敏感性） | [历史报告](reports/working/Q2_3_PREWHITENED_DELAY_REPORT.md) · [实验说明](experiments/q2_prewhitened_delay/README.md) | [历史结果](results/q2/prewhitened_delay/tables/) |
| 第三问：光谱—烟气预测 | [模型报告](reports/working/Q3_SPECTRAL_GAS_MODEL_REPORT.md) · [实验入口](experiments/q3_spectral_gas_prediction/) | [冻结结果](results/q3/spectral_gas_prediction/) |
| 第三问：B 炉专项 V1–V3（探索性） | [模型报告](reports/working/Q3_B_HOLDOUT_MODEL_REPORT.md) · [实验入口](experiments/q3_b_holdout/) | [冻结评分](results/q3/b_holdout/) |
| 第三问：V5 光谱与低频烟气反馈（探索性） | [研究报告](reports/working/Q3_V5_CAUSAL_SPECTRAL_REPORT.md) · [实验入口](experiments/q3_v5_causal_spectral/) | [冻结评分](results/q3/v5_causal_spectral/) |
| 第三问：曲线迁移、残差树与神经网络 | [方差报告](reports/working/第三问异质性曲线机器学习与方差.md) · [运行说明](experiments/q3_curve_transfer/README.md) | [逐炉指标](results/q3/curve_transfer/folds.csv) · [方差汇总](results/q3/curve_transfer/variance.csv) |
| 第三问：梯度提升追加实验 | [20 个 R² 报告](reports/working/第三问梯度提升追加实验20个R2.md) · [运行说明](experiments/q3_boosted_curve/README.md) | [20 个 R²](results/q3/boosted_curve/twenty_r2.csv) · [20 张图](results/q3/boosted_curve/figures/README.md) |
| 第二问：历史时滞审计 | [首轮复核](results/q2/first_round_audit/README.md) · [第二轮统一口径](experiments/q2_lag_round2/README.md) | [敏感性分析](results/q2/lag_round2_2026-11-28/REPORT.md) |
| 第三问：低频烟气反馈 | [时序审计](reports/working/Q3_FEEDBACK_AUDIT_2026-11-28.md) · [消融](reports/working/Q3_FEEDBACK_ABLATION_2026-11-28.md) | [逐炉结果](results/q3/feedback_ablation/fold_r2.csv) |
| 第三问：十炉物理过程 | [研究报告](reports/working/q3_physical_process/REPORT.md) · [实验说明](experiments/q3_physical_process/) | [结果](results/q3/physical_process/) |
| 第三问：物理化学机制 V1 | [研究报告](reports/working/Q3_PHYSICAL_MECHANISM_V1.md) · [实验说明](experiments/q3_physical_mechanism_v1/) | [尾段、阶段、谱线与消融结果](results/q3/physical_mechanism_v1/) |
| 第三问：阶段条件时滞与阶段专家 V1 | [研究报告](reports/working/Q3_STAGE_AWARE_PREDICTION_V1.md) · [实验说明](experiments/q3_stage_aware_v1/) | [阶段、时滞、消融与尾段诊断](results/q3/stage_aware_v1/) |
| 第三问：测量语义与物理化学审计 V2 | [研究报告](reports/working/Q3_PHYSICAL_CHEMISTRY_AUDIT_V2.md) · [实验说明](experiments/q3_physical_chemistry_v2/) | [条件氧平衡与尾段组成审计](results/q3/physical_chemistry_v2/) |

最终交付：[论文](reports/submission/paper/) · [摘要页](reports/submission/summary_sheet/) · [控制页](reports/submission/control_sheet/)。目前为待整合交付区域，已有正式封存材料在 [reports/final](reports/final/)。

研究过程文档：[实验进度](reports/working/实验进度.md) · [数学模型与实验证据](reports/working/2026%20APMCM%20B题——第三版数学模型与实验证据.md) · [第三问项目指南](reports/working/THIRD_QUESTION_PROJECT_GUIDE.md) · [第三问研究记录](reports/working/第三问研究.docx)。

## 目录结构

| 目录 | 职责 |
| --- | --- |
| `configs/` | 数据位置、模型参数、实验输入与复算配置 |
| `docs/` | 赛题资料、官方规范、方法与验证协议 |
| `data/` | 原始附件、提取数据、处理数据及审计 |
| `src/apmcm/` | 数据读取和 Q1–Q3 核心代码 |
| `experiments/` | 各专项的独立运行入口与说明 |
| `results/` | 实验输出、冻结表格和图形 |
| `reports/` | 工作报告、最终报告和提交材料 |
| `archive/` | 迁移前交付包、被替代实验及历史材料 |

## Git 协作约定

- `main` 是唯一长期维护和集成分支。
- 专项实验确有隔离需要时，才建立短期分支；不要为每次参数调整长期保留分支。
- 实验完成后通过 Pull Request 合并到 `main`，确认合并后删除临时分支。
- 冻结结果、探索性结果和已验证结论必须明确区分；不覆盖历史结果来制造连续性。
- 新增专项时同步更新 [研究状态总账](RESEARCH_STATUS.md) 及本页导航，注明实验输入、代码、结果、证据边界和复跑状态。


## Q2.3 V1 Final Validation (historical, 2026-11-28)

Q2.3 has completed four research rounds plus a final validation and was **带明确限制封存** before the V2 reopening. The final result is an apparent cross-correlation time shift, not a verified physical transport delay. Under H0/90 s, the CO and CO₂ median peak locations are both 14 s; low/middle/high flow-group medians are CO 13/12/16 s and CO₂ 13/14/14 s. No stable decreasing flow-delay relation was identified. The semi-synthetic known-delay recovery experiment shows poor recovery under empirical autocorrelated backgrounds, and the zero-response control exposes calibration problems in the 180 s circular-shift/BH diagnostic.

- Final report: [Q2.3 Final Validation and Freeze](reports/final/Q2_3_FINAL_VALIDATION_AND_FREEZE.md)
- Compact results: [Q2.3 final validation results](results/q2/q2_3_final_validation_2026-11-28/README.md)
- Reproducibility code/package and full replicate-level CSVs are delivered as the accompanying Q2_3_Final_Validation_and_Freeze.zip artifact; the one-command entry point is documented there.

Historical V1 stopping decision; superseded for Q2.3 only by the V2 protocol above. Frozen V1 results remain unchanged.


## Q2.3 V1 历史封存（2026-11-28）

团队已宣布 Q2.3 研究正式封存（带明确证据限制）。[最终文献与机制解释](reports/final/Q2_3_MECHANISM_LITERATURE_AND_CLOSURE.md)补齐六篇期刊文献、条件效应与边际关系的区分及论文讨论段落；[BibTeX](docs/methodology/q2_3_mechanism_references.bib)可直接用于论文。题设的方向性预期未被十炉观测稳健识别，不能据此否定其物理机制。14 s 仅为表观互相关峰位。CO₂ 匹配差 +8/+10 s 已核清：+8 s 为炉次层中位差（论文主统计量），+10 s 为配对层中位差。旧精简表字段误标已修正；见[一致性审计](results/q2/q2_3_final_validation_2026-11-28/MATCHING_SUMMARY_CONSISTENCY_AUDIT.md)。此为 V1 历史决定；Q2.3 V2 后续已完成复核并重新封存，其余冻结范围不变。


## Q2.3 源码补归档（2026-11-28）

[完整复现源码与冻结输入](experiments/q2_final_validation/) 已纳入仓库，包含原八个 Python 文件、依赖、配置及可校验恢复的 26 文件源包。不再依赖外部附件才能复跑。当时归档未重启模型研究，未重新执行 100 次模拟；新版立项见上述 V2 协议。


## Q2.3 V2 E1–E5 已执行

[E3–E5 已执行报告](reports/working/Q2_3_REGIME_DELAY_V2_E345_REPORT.md)。该轮为历史探索；最终状态以 V2 重新封存报告为准。


## Q2.3 V2 最终复核与重新封存

[V2 最终复核与重新封存](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md)。复算先运行 E1，再以 `profiles.csv` 和 `regimes.csv` 为输入运行 `experiments/q2_regime_delay_v2/final_check/run.py` 与 `stage.py`。两个运行源码的 Git blob 已与本地实际执行文件核验一致。完整重复记录在会话交付包。停止新增时滞模型搜索。
