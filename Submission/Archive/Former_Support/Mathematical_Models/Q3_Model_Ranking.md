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

## 补充：早期候选、未入选模型与负面结果（历史实验档案）

六套代表性模型的主排名不变。下面保留原始实验中的其他候选及基准，说明模型迭代的取舍，而不是只展示成功结果。各小节按本节指定协议下的双气体平均 R² 降序排列；**不同小节不混排**。负 R² 表示该炉或宏平均意义下预测劣于相应的真实均值参照，不删除负分炉次。所有结果均为既有实验，未新增训练。

### A. 初始统计学习：19 个模型族（PLS、MoE、Alpha-Beta、Ridge 等）

同一轮十炉嵌套留一炉验证、检测时刻 ≥120 s、无烟气反馈，训练炉选择光谱提前量。按 H0 双气体平均排序，附历史 H1 两通道成绩以展示时基敏感性。H0/H1 不混算。

| 模型（原始代码 ID） | H0 CO R² | H0 CO₂ R² | H0 双气体平均 | H1 CO R² | H1 CO₂ R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| 峰形增强收缩集成（主索引第6） (`fusion_peak_ensemble`) | 0.4635 | 0.2263 | 0.3449 | 0.6959 | 0.4311 |
| 基础光谱独立模型集成 (`individual_ensemble`) | 0.4583 | 0.2004 | 0.3293 | 0.6909 | 0.4323 |
| 非线性纯过程集成 (`process_nonlinear_ensemble`) | 0.4136 | 0.2382 | 0.3259 | 0.7038 | 0.4485 |
| 非线性过程 Ridge (`process_nonlinear`) | 0.3652 | 0.1020 | 0.2336 | 0.7001 | 0.4276 |
| Alpha-Beta 跨炉偏差校准 (`alpha_beta`) | 0.2760 | 0.1578 | 0.2169 | 0.6690 | 0.3842 |
| 峰形增强全局融合 (`fusion_peak`) | 0.3554 | 0.0634 | 0.2094 | 0.6782 | 0.3884 |
| 线性过程 Ridge (`process`) | 0.2208 | 0.1872 | 0.2040 | 0.3086 | 0.4314 |
| 2 专家软路由 MoE (`soft_moe2`) | 0.3328 | 0.0530 | 0.1929 | 0.6768 | 0.3682 |
| 3 专家软路由 MoE (`soft_moe3`) | 0.3212 | 0.0614 | 0.1913 | 0.6616 | 0.3836 |
| 全局光谱—过程融合 Ridge (`fusion`) | 0.3312 | 0.0290 | 0.1801 | 0.6748 | 0.3821 |
| 线性过程集成 (`process_ensemble`) | 0.1577 | 0.1553 | 0.1565 | 0.3054 | 0.4372 |
| 2 专家硬路由 MoE (`hard_moe2`) | 0.3075 | -0.0205 | 0.1435 | 0.6745 | 0.3646 |
| 错配标签控制 (`zero_alignment`) | 0.2073 | -0.0050 | 0.1011 | 0.5887 | 0.1842 |
| 3 专家硬路由 MoE (`hard_moe3`) | 0.3797 | -0.1952 | 0.0923 | 0.6676 | 0.4026 |
| 纯光谱 PLS (`spectral_pls`) | -0.1415 | -0.0315 | -0.0865 | -0.1037 | 0.0768 |
| 训练炉均值基线 (`mean`) | -0.0665 | -0.3523 | -0.2094 | -0.0586 | -0.1988 |
| 纯峰形光谱 Ridge (`spectral_peak`) | -0.1144 | -0.3047 | -0.2096 | -0.1041 | -0.2233 |
| 纯光谱 PCA-Ridge (`spectral`) | -0.1195 | -0.3966 | -0.2581 | -0.1263 | -0.2746 |
| 光谱—过程状态交互 (`state`) | -0.3996 | -0.3735 | -0.3865 | 0.6858 | 0.3511 |

**取舍：** PLS 与纯光谱回归在 H0 下表现很弱；MoE 硬/软路由和 Alpha-Beta 校准未稳定超过收缩集成，十炉难以支持可靠的专家划分及参数迁移。状态交互出现负分，提示增加非线性复杂度并不自动改善跨炉泛化。H1 下纯过程非线性集成优于峰形光谱集成的双气体平均，说明光谱增量并不稳健。错配标签控制不是正式预测候选。原始 MAE、RMSE、最差炉 MAE 见 [macro_metrics.csv](../Results/Q3/spectral_gas_prediction/macro_metrics.csv)，模型定义及源码见 [初始模型报告](Q3_Spectral_Gas_Model_Candidate.md) / [model.py](../Source_Code/src/apmcm/q3/model.py)。

### B. 曲线迁移、函数主成分与神经网络

历史 H0_q2，训练炉内部选择提前量，检测时刻 ≥120 s，无烟气反馈。7 个曲线迁移候选与追加的 2 个梯度提升候选均列出；其中梯度提升与融合残差树的目标/提前量已核对一致。

| 模型（原始代码 ID） | CO R² | CO₂ R² | 双气体平均 R² |
| --- | ---: | ---: | ---: |
| 光谱+过程 MLP 残差网络 (`mlp_fusion`) | 0.7168 | 0.4930 | 0.6049 |
| 光谱+过程 Extra Trees (`tree_fusion`) | 0.7209 | 0.4862 | 0.6036 |
| 共享耗氧进度曲线 (`shared`) | 0.7155 | 0.4719 | 0.5937 |
| 光谱+过程 HistGradientBoosting (`boost_fusion`) | 0.7308 | 0.4519 | 0.5914 |
| 纯过程 Extra Trees (`tree_process`) | 0.7086 | 0.4427 | 0.5757 |
| 纯过程 MLP 残差网络 (`mlp_process`) | 0.7132 | 0.4176 | 0.5654 |
| 纯过程 HistGradientBoosting (`boost_process`) | 0.6991 | 0.3841 | 0.5416 |
| 初始过程 FPCA 得分预测 (`fpca_process`) | 0.6731 | 0.3991 | 0.5361 |
| 初始过程+光谱 FPCA 得分预测 (`fpca_fusion`) | 0.6118 | 0.2907 | 0.4513 |

**取舍：** 融合 MLP 在此历史协议下双气体平均略高于 Extra Trees，不应称为全面失败；但改为 H0 统一提前 30 s 后，MLP 的 CO₂ R² 为 0.4484，低于共享曲线 0.4573，而融合树为 0.4798。H1 统一提前 30 s 下对应 CO₂ R² 为 0.4795、0.5038、0.5075。融合树在三个情景均对两气体的共享曲线 R² 有小幅增益，故优先保留其作为代表。初始特征预测 FPCA 整炉形状未显示稳定收益；梯度提升提高 CO、降低 CO₂。保留纯过程对照与共享曲线基线，不仅以 R² 决定模型。详见 [曲线迁移方差表](../Results/Q3/curve_transfer/variance.csv)、[梯度提升方差表](../Results/Q3/boosted_curve/variance.csv) 和 [曲线迁移模型源码](../Source_Code/src/apmcm/q3/curve_transfer.py)。

### C. V5 因果特征与反馈的五个模型族、两种提前量方案

历史 H0，检测时刻 ≥120 s；prior、process、fusion、spectral 均无反馈，feedback60 使用每 60 s 可获得的真实烟气观测。下表从已归档五位小数逐炉表重新计算十炉等权均值；不同提前量与反馈信息集只作描述性排列，非同条件消融。不能将反馈收益全部归因于光谱。

| 提前量方案 / 模型族 | CO R² | CO₂ R² | 双气体平均 |
| --- | ---: | ---: | ---: |
| q2_fixed / feedback60 | 0.7760 | 0.5790 | 0.6775 |
| spectral_lag / feedback60 | 0.7759 | 0.5407 | 0.6583 |
| q2_fixed / prior | 0.7246 | 0.4297 | 0.5772 |
| spectral_lag / prior | 0.7296 | 0.4179 | 0.5738 |
| q2_fixed / fusion | 0.6776 | 0.4633 | 0.5704 |
| spectral_lag / fusion | 0.6914 | 0.4293 | 0.5603 |
| q2_fixed / process | 0.6833 | 0.3982 | 0.5408 |
| spectral_lag / process | 0.7003 | 0.3712 | 0.5357 |
| q2_fixed / spectral | 0.1363 | 0.0549 | 0.0956 |
| spectral_lag / spectral | 0.0918 | 0.0445 | 0.0681 |

纯光谱及过程、先验、融合模型均保留。数据来源：[逐炉 R²](../Results/Q3/v5_causal_spectral/fold_r2_rounded.csv)、[V5 方法报告](Q3_V5_Causal_Spectral_Report.md)；原始 V5 缓存未随包提交，新缓存重建入口尚待验证。

### D. 阶段专家内部比较

历史 H0，按时间（clock）或耗氧（oxygen）路由，在各路由的共同支持域比较全局 Ridge、阶段时滞 Ridge、阶段专家。不同路由支持域略有差别，不把全覆盖（full）数值与共同域混排。

| 路由 / 模型 | CO R² | CO₂ R² | 双气体平均 |
| --- | ---: | ---: | ---: |
| clock / stage_expert | 0.7124 | 0.5693 | 0.6408 |
| oxygen / stage_expert | 0.5655 | 0.6267 | 0.5961 |
| clock / stage_lag | 0.7366 | 0.2214 | 0.4790 |
| oxygen / stage_lag | 0.7382 | 0.1367 | 0.4375 |
| clock / global | 0.7087 | 0.1343 | 0.4215 |
| oxygen / global | 0.6992 | 0.1343 | 0.4167 |

耗氧路由 CO₂ 表现更高但 CO 下降；时钟路由阶段专家仍未解决 CO₂ 末段反转（1/10 炉方向正确）。光谱阶段分类宏 F1 为 0.370，低于时钟基线 0.749；不宣称识别出在线隐状态。来源：[阶段模型汇总](../Results/Q3/stage_aware_v1/stage_lag_summary.csv)、[阶段分类](../Results/Q3/stage_aware_v1/stage_classifier_summary.csv)、[尾段诊断](../Results/Q3/stage_aware_v1/tail_slope_diagnostics.csv)。

### 归档原则

本节保留 19 个初始模型族、9 个曲线/梯度提升候选、10 个 V5 方案—模型组合及 6 个阶段路由—模型组合；这些是不同实验口径的记录，含与主榜重复的代表模型，不等于 44 个互不相同的模型。B 炉单炉试验等非十炉可比研究不混入排名。各变体不新增独立目录或重复源码，现有共享模型模块、冻结结果表及报告为溯源依据。所有 H0 成绩仅为历史迭代证据，H1/H2 正式复算仍未完成。

## 复现与证据边界

- 正式数据 SHA-256: cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727。原始数据与 NPZ、全量逐点预测不随包提交。六套体系共用原始输入；V5 新增适配入口重建缓存，尚未验证与原始 q3_eda 数值等价。梯度提升新入口仅适配路径，不改变模型参数。
- 先读 [Supporting_Materials README](../README.md)，在独立工作副本安装依赖并运行。原始研究报告中保留历史路径与原始表述；本索引提供包内对应位置。MAE/RMSE 应称原始通道单位，旧报告中的 m³/s 不代表已确认的物理量。
- 所有结果来自同一批反复探索的十炉，不构成外部验证。H0/H1、反馈频率、目标提前量、评分域必须明确区分。
- [第五炉时基最终决定](FIFTH_HEAT_TIMEBASE_CLOSURE.md) 为现行口径：H1/H2 正式双情景，H0 历史；H2 不可恢复真实时间戳，不得伪造。现有模型未完成 H1/H2 下游统一复算。此处归档不等于正式封存最终模型，不更新论文或旧 ZIP。
- 本次为源码、报告、成绩表归档及路径适配，未重新训练六套模型，未执行完整独立复跑。
