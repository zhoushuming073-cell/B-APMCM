# Q3 模型迭代与历史成绩排名 | Model evolution and archived scores

归档范围：2026 APMCM B 题第三问，六套代表性模型体系。依据主仓库快照 `403e068c9a2ef1d32dffeed248942c6808b79f7a` 中已执行的实验，非新训练、非最终 H1/H2 成绩。

## 历史成绩（降序）

统一列序 CO / CO₂；每种气体取十个留出炉的等权 R²，再对两个气体等权平均。数值取自原始冻结汇总或原报告。不同实验的提前量、评分域、反馈信息集不同，**只作历史描述性排序，不是统一协议下的性能比较**。H0 已退出正式论文分析。

| 排名 | 模型体系 | CO R² | CO₂ R² | 双气体平均 R² | 历史协议 |
| --- | --- | ---: | ---: | ---: | --- |
| 1 | Q1–Q2–Q3 integrated fusion | 0.964902 | 0.894178 | 0.929540 | H0, 5 s反馈, 90 s lag window, detector ≥60 s |
| 2 | V5 causal spectral + feedback | 0.7760 | 0.5790 | 0.6775 | H0, Q2 fixed-shift adaptation, 60 s反馈, detector ≥120 s |
| 3 | Stage-conditioned lag / Ridge experts | 0.712375 | 0.569284 | 0.640830 | H0, clock routing, common support, no gas feedback |
| 4 | Extra Trees residual fusion | 0.720943 | 0.486185 | 0.603564 | H0, training-fold lead, detector ≥120 s, no gas feedback |
| 5 | Histogram gradient boosting residual fusion | 0.730803 | 0.451908 | 0.591355 | same held-out targets and leads as rank 4, no gas feedback |
| 6 | Spectral peak-shape shrinkage ensemble | 0.463450 | 0.226272 | 0.344861 | H0, spectral lead, detector ≥120 s, no gas feedback |

V5 使用报告四位小数；阶段专家采用原始 stage_lag_summary.csv 精度，排名不变。R² 为逐炉宏平均，不是 pooled R²。

## 模型方法、源码、结果与运行入口

| 排名 | 建模方法 | 核心源码 / 运行入口 | 冻结结果 |
| --- | --- | --- | --- |
| 1 | [Q3_Integrated_Validation.md](Q3_Integrated_Validation.md) | [七个原始脚本及复现说明](../Source_Code/experiments/q3_integrated_validation/) | [integrated_validation](../Results/Q3/integrated_validation/) |
| 2 | [Q3_V5_Causal_Spectral_Report.md](Q3_V5_Causal_Spectral_Report.md) | [v5_causal_spectral.py](../Source_Code/src/apmcm/q3/v5_causal_spectral.py), [缓存重建与执行](../Source_Code/experiments/q3_v5_causal_spectral/) | [v5_causal_spectral](../Results/Q3/v5_causal_spectral/) |
| 3 | [Q3_Stage_Aware_Prediction_V1.md](Q3_Stage_Aware_Prediction_V1.md) | [stage_aware.py](../Source_Code/src/apmcm/q3/stage_aware.py), [原始 gzip 源码](../Source_Code/src/apmcm/q3/stage_aware_source.py.gz), [复现入口](../Source_Code/experiments/q3_stage_aware_v1/) | [stage_aware_v1](../Results/Q3/stage_aware_v1/) |
| 4 | [Q3_Curve_Transfer_Extra_Trees.md](Q3_Curve_Transfer_Extra_Trees.md) | [curve_transfer.py](../Source_Code/src/apmcm/q3/curve_transfer.py), [run.py](../Source_Code/experiments/q3_curve_transfer/run.py) | [curve_transfer](../Results/Q3/curve_transfer/) |
| 5 | [Q3_HistGradientBoosting.md](Q3_HistGradientBoosting.md) | [boosted_curve.py](../Source_Code/src/apmcm/q3/boosted_curve.py), [run.py](../Source_Code/experiments/q3_boosted_curve/run.py) | [boosted_curve](../Results/Q3/boosted_curve/) |
| 6 | [Q3_Spectral_Gas_Model_Candidate.md](Q3_Spectral_Gas_Model_Candidate.md) | [model.py](../Source_Code/src/apmcm/q3/model.py), [run.py](../Source_Code/experiments/q3_spectral_gas_prediction/run.py) | [spectral_gas_prediction](../Results/Q3/spectral_gas_prediction/) |

## 技术迭代（不是严格实验时间顺序）

- 峰形光谱收缩集成：同帧物理谱带、训练炉等权 Ridge 与跨炉收缩组合；光谱增量有限。
- 共享耗氧进度曲线 + Extra Trees：以共享曲线为基准，以交叉拟合残差学习炉间异质性；三种情景下融合树相对共享曲线有小幅 R² 改善。
- 梯度提升：相同目标与提前量下，CO R² 提升，CO₂ 下降；保留两套算法及失败炉次，不作事后气体专用冠军选择。
- 阶段专家：引入工况条件时滞和训练炉阈值路由，改善 CO₂，仍未解决尾部反转（仅 1/10 炉方向正确）。
- V5：引入实时单边谱带特征和低频烟气残差反馈；反馈是不同信息集，并非纯算法增益。
- 集成：Q1 在线单边光谱适配、Q2 因果供氧样条与训练炉 lag、共享曲线及岭回归/炉次专家、实时反馈。不是原离线 Q1 的逐点完全复用。

## 集成模型同条件消融（H0, 90 s窗口, 5 s反馈）

| 模型 | CO R² | CO₂ R² | 双气体平均 |
| --- | ---: | ---: | ---: |
| 初始光谱先验 + 反馈 | 0.963625 | 0.916030 | 0.939828 |
| 完整融合 + 反馈 | 0.964902 | 0.894178 | 0.929540 |
| 原始特征融合 + 反馈 | 0.963557 | 0.894062 | 0.928810 |
| 纯过程 + 反馈 | 0.951391 | 0.884196 | 0.917794 |
| 最近观测持续预测 | 0.844419 | 0.714566 | 0.779493 |

完整融合不是双气体平均最高的模型；初始光谱先验必须保留。完整融合的 H0 0/0.5/5/15 s反馈 R²（CO / CO₂）分别为 0.846859/0.696064、0.969201/0.899992、0.964902/0.894178、0.953731/0.878705。H1 历史 5 s反馈为 0.975032/0.911497，不与 H0 直接混排。完整融合的 12–14 s 有效提前量不是已知物理运输延迟。

## 复现与证据边界

- 正式数据 SHA-256: cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727。原始数据与 NPZ、全量逐点预测不随包提交。六套体系共用原始输入；V5 新增适配入口重建缓存，尚未验证与原始 q3_eda 数值等价。梯度提升新入口仅适配路径，不改变模型参数。
- 先读 [Supporting_Materials README](../README.md)，在独立工作副本安装依赖并运行。原始研究报告中保留历史路径与原始表述；本索引提供包内对应位置。MAE/RMSE 应称原始通道单位，旧报告中的 m³/s 不代表已确认的物理量。
- 所有结果来自同一批反复探索的十炉，不构成外部验证。H0/H1、反馈频率、目标提前量、评分域必须明确区分。
- [第五炉时基最终决定](FIFTH_HEAT_TIMEBASE_CLOSURE.md) 为现行口径：H1/H2 正式双情景，H0 历史；H2 不可恢复真实时间戳，不得伪造。现有模型未完成 H1/H2 下游统一复算。此处归档不等于正式封存最终模型，不更新论文或旧 ZIP。
- 本次为源码、报告、成绩表归档及路径适配，未重新训练六套模型，未执行完整独立复跑。
