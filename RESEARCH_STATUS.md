# 研究状态总账 | RESEARCH_STATUS

更新日期：2026-11-29（北京时间）。本页与 main 分支当前研究状态同步；以 [main 最新提交](https://github.com/zhoushuming073-cell/B-APMCM/commits/main) 为准。本文是研究决策导航，不替代各专项报告、原始数据或冻结结果；后续有新实验时同步更新本页及 [README](README.md)。

> **最新决策（2026-11-28）：Q2.3 V2 带明确证据限制重新封存（F/H）。** E1–E6 与最终复核均已执行。九炉直接工况对照未稳健支持高流量短时滞；长窗与负对照同样未确认。停止同批数据搜参，不将14/48/24/72 s作为已识别物理时滞。Q1、Q2.1、Q2.2非时滞及历史结果不变。[V2 最终复核与重新封存](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md)。

> **最新决策（2026-11-29）：第五炉时基专项正式终止。** 最终 H1/H2 双口径冻结，H0 退出正式分析（非统计证伪）；受时基影响的历史模型及结果须按新口径复算并核验后才能进入论文。真实时间轴不可识别，不正式逐帧重建。[最终封存决定](reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md)。以下旧 H0/H1 数值与主/敏感性描述仅为历史实验记录，不代表现行论文口径。

## 1. 当前决策与证据等级

- **F（已封存）**：已有明确冻结决定、模型及归档验证结果；不意味着物理真值已独立确认。
- **E（探索性实证）**：有实际实验或归档评分，但使用反复探索的十炉，尚非独立确认；复跑状态以原报告为准。
- **H（待验证假设）**：有机制线索或先验，但不可视为已证实。
- **P（待完成）**：尚需决策、复核或形成交付物。

| 研究线 | 等级 | 当前决策 | 首要证据 |
| --- | --- | --- | --- |
| Q1 光谱连续重构 | F | 主算法、参数、情景及绘图口径已封存 | [封存记录](reports/final/q1/第一问封存记录.md) |
| Q2.1 六类过程曲线 | F/H | 数值曲线拟合与异常标记已冻结；但 CO/CO₂是否为 m³/s 尚有题面/表头冲突，累计排放的绝对物理解释待数据字典确认 | [封存报告](reports/final/Q2_1_FINAL_FREEZE.md) · [单位审计](reports/working/Q3_PHYSICAL_CHEMISTRY_AUDIT_V2.md) |
| Q2.2 耗氧—烟气关系（不含新版时滞） | F/H | 非时滞关系维持封存，绝对排放解释受单位冲突限制；历史时滞研究保留 | [最终研究报告](reports/final/Q2_2_FINAL_RELATIONSHIP_STUDY.md) |
| Q2.3 工况条件时滞 V2 | F/H | 已重新封存：基本供氧工况2.41/4.84 m³/s；E1–E6与最终复核未稳健识别非递增规律及绝对物理时滞。历史结果保留；Q3提前量独立验证 | [V2 最终复核与重新封存](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) |
| Q3 实时烟气预测 | E/H | 保留梯度提升、残差树、阶段专家作数值通道预测候选；单位未确认前，目标称烟气观测通道，不称绝对流量/排放 | [梯度提升报告](reports/working/第三问梯度提升追加实验20个R2.md) · [曲线迁移报告](reports/working/第三问异质性曲线机器学习与方差.md) |
| 第五炉时基与缺失 | F/H | 专项终止；H1/H2 双情景冻结，H2 优先机制解释；H0 仅留历史记录，论文复算待办；时间轴与传感器同步性未识别 | [缺失机制报告](results/q2/missingness_mechanism/REPORT.md) · [新专项](experiments/q2_q3_joint_reconstruction/README.md) |
| Q2/Q3 A 阶段：完整炉次人工缺帧恢复 | E | 五炉留一、200 组模拟已执行；联合时间轴无增益，未通过正式恢复条件；目标炉未使用 | [完整报告](experiments/q2_q3_joint_reconstruction/phase_a/README.md) |
| 竞赛论文与提交包 | P | 优先将已封存结果和未决边界整合成论文 | [论文目录](reports/submission/paper/) · [摘要页](reports/submission/summary_sheet/) · [控制页](reports/submission/control_sheet/) |

## 2. 数据与共同约束

正式数据：[Data.zip](data/raw/official/Data.zip)，SHA-256 为 `cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727`。10 炉、13,589 帧/行，每帧 2,047 个原生波长通道。数据以[审计表](data/metadata/audit.csv)和[校验值](data/metadata/checksums.sha256)为准。

- H0：题面 0.5 s/行，全部十炉；H1：仅第五炉 6C02057 按 1 s/行，其他炉仍为 0.5 s/行。H2：0.5 s 原始采样、不规则缺行，真实时间戳不可识别。现行正式分析仅采用 H1/H2 假设情景，不把假设当实测时间轴；H0 仅作历史记录。不得改写原始数据。
- 第五炉 775 行，净耗氧 3536.60 m³；在对照工况可比假设下，估计保留率约 52.3%，非实测丢帧率。随机和短簇状缺失比规则降采样更匹配部分烟气和氧计数器统计；跨光谱、烟气的缺失同步性未识别。
- 独立样本单位是炉次，不是时点；同一批十炉的多轮模型选择不构成独立验证。Q3 发布时刻只能使用此前已可获得的信息；离线双向重构、最终耗氧、整炉归一化及未来数据不能直接用于实时预测。
- R² 区分炉均与合并，累计量与瞬时量、H0/H1、评分域、预测提前量和反馈条件不得混比。

## 3. Q1：已封存

- 多尺度时空残差筛查、双向模板保守修复、原生波长双线性连续曲面；保留 raw、仅异常修复、模板饱和估值、硬截顶下界情景。
- 十炉全量复算：51,236 个候选、5,074 个批准修复点；14,805 个上限读数，其中 14,373 获模板估值、432 未解决。合成筛查点召回 88.24%，非真实标注准确率。
- 正式图采用硬截顶下界情景，65,535 上限点作标记；模板估值不等于真实峰顶，双向修复不等于在线算法。后续仅做论文表述和排版，非必要不重新搜参。
- [冻结结果及曲面](results/q1/finalization/) · [入口](experiments/q1_spectral_reconstruction/) · [诊断](results/q1/diagnostics/) · [封存记录](reports/final/q1/第一问封存记录.md)。

## 4. Q2：过程曲线、关系与时滞

### Q2.1 已封存（六条曲线）
非负三次 B 样条直接表示有效瞬时供氧，解析积分拟合累计氧；CO₂/CO 采用 2 秒局部均值 + PCHIP（k2），解析积分得到累计排放。所有原始烟气观测保留，51 个候选（3 单点、10 多点、38 阶跃）仅标记待审。

| 指标 | H0 | H1 |
| --- | ---: | ---: |
| 累计氧阻断验证 MAE (m³) | 2.141 | 2.182 |
| CO₂ k2 MAE (m³/s) | 0.04708 | 0.04711 |
| CO k2 MAE (m³/s) | 0.12829 | 0.13189 |

20/20 拟合成功、非负、累计单调、质量平衡检查通过（最大数值差 0.0773 m³）；累计排放与原始梯形积分差异不超过 0.021%。无独立高频流量真值、无自然异常标签；不得把合成注入召回当作真实准确率。原始数据零修改。

[正式冻结报告](reports/final/Q2_1_FINAL_FREEZE.md) · [复算入口](experiments/q2_finalization/) · [冻结 QA 与汇总](results/q2/final_freeze_2026-11-28/) · [重构验证](results/q2/validation_2026-11-28/) · [解析流量 V4](experiments/q2_instantaneous_flow/v4/) · [异常检测](experiments/q2_anomaly_review/v1/)。

### Q2.2 非时滞关系维持封存（不做预测）

本轮使用 Q2.1 冻结的十炉六类过程曲线，研究累计耗氧—CO/CO₂ 瞬时流量、累计排放、阶段边际排放及流量条件有效时滞。**非时滞关系维持 2026-11-28 封存；时滞部分已按 V2 协议复核并重新封存。以下旧时滞描述为历史证据。**

- 四阶段剂量关系显示 CO 流量由约 3.46 升至 43.18 m³/s 后趋于平台；CO₂ 流量在第二阶段约 18.34 m³/s 达到较高水平，随后下降。
- 单位耗氧边际排放随阶段变化：H0 下 CO 约 0.835、5.956、8.362、8.734；CO₂ 约 2.594、3.713、2.769、2.437 m³/m³。H1 仅作第五炉时基敏感性分析。
- 30 s 非重叠块的氧气增量与平均烟气流量呈中等但炉次异质的关联，不支持跨炉统一线性比例。
- 补充时滞检验改变窗口起点、流量估计口径，并进行已知 20 s 固定时滞注入。180 s CO₂ 的负向信号只在部分口径下出现；40 项主比较无一通过 Holm 校正。合成检验还显示中心差分流量可能制造虚假的负向关系。
- 因此，“高流量对应更短有效时滞”保留为未证实的物理假说，不宣布成立，也不宣布不存在。H0 为主情景，H1 为敏感性；不训练预测模型。

### Q2.3 V2 E1 供氧工况审计（已执行）

九个非争议炉均有约 2.4 m³/s 的开吹工况，首段终点中位数 72 s，最长平台流量中位数 4.84 m³/s。共 27 个候选变点，21 个通过前后各至少 40 s、变化幅度至少 0.5 m³/s 的输入筛选。第五炉 H0/H1 单列。E1 未证明流量—时滞非递增。[E1 已执行报告](reports/working/Q2_3_REGIME_DELAY_V2_E1_REPORT.md) · [复算入口](experiments/q2_regime_delay_v2/e1.py)。

### Q2.3 V2 E2 供氧事件响应识别（已执行）

9 个非争议炉的 10 个供氧事件，主配置首次升流 CO/CO₂ 中位时滞 37/39 s，后续升降流 39/52 s。背景趋势、惯性、搜索范围敏感；后续 12 个气体拟合中 10 个惯性命中 40 s 上界，仅第四炉同时进入两组，不能直接比较为低/高流量时滞。E3–E5 已执行（见下节）。报告及主结果已归档，完整运行脚本与结果包本次会话交付，尚未同步仓库。[E2 报告](reports/working/Q2_3_REGIME_DELAY_V2_E2_REPORT.md)。

### Q2.3 V2 E3–E5 全过程动态时滞与验证（已执行）

13种配置、130组模型汇总，九炉共同650 s域自由候选 CO 48/24 s、CO₂ 30/78 s；CO 对背景样条敏感，CO₂约束退化为固定72 s，两通道均无稳定留炉改进。1200个半合成面板显示指定核下时滞恢复良好，但错误方向约束仍可拟合，零响应也会产生非零峰位。不能据此确认绝对物理时滞或非递增规律，不直接输入 Q3。此为该轮历史决定；现按最终复核重新封存。[E3–E5 报告](reports/working/Q2_3_REGIME_DELAY_V2_E345_REPORT.md) · [运行源码](experiments/q2_regime_delay_v2/e345.py) · [共同域结果](results/q2/regime_delay_v2/e345/common650_summary.csv)。

### Q2.3 V2 E6 共享输运时滞及弱信号验证（已执行）

九炉共同域共享时滞72/72 s，扩大搜索变为120/120 s，联合自由模型CO/CO₂留炉RMSE均劣于无输入基线。64个抽样谱列构成三种亮度代理，最优延迟落搜索边界；700组双通道半合成面板中极弱递减情景双时滞±6 s恢复率23%。未识别绝对物理时滞及非递增规律，当时建议停止继续搜参；现按最终复核重新封存。[E6报告](reports/working/Q2_3_JOINT_TRANSPORT_REVIEW.md) · [紧凑结果](results/q2/regime_delay_v2/e6/summary.csv)。完整运行源码及数据仍在本次会话实验包，未同步仓库。

### Q2.3 V2 最终复核（已重新封存）

180 s长窗主口径 CO低/中/高28/47/38 s、CO₂46/59/39 s；九炉直接等长60 s工况对照CO低/高42/43 s、CO₂42/58 s，配对差中位-1/-16 s。4200个循环移位面板、2400个半合成面板提示偶然递减及弱信号识别风险。[V2 最终复核与重新封存](reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) · [长窗运行源码](experiments/q2_regime_delay_v2/final_check/run.py) · [工况运行源码](experiments/q2_regime_delay_v2/final_check/stage.py)。

### Q2.3 V1 有效响应时滞（历史封存结果）

- 90 s 窗口下 CO、CO₂ 的有效时滞中位数均约 14 s；180 s 窗口下分别约 32 s、36 s。
- H0 180 s CO₂ 高低流量时滞中位差为 −33.5 s，H1 为 −33.0 s，但分别只有 4/5 炉能够形成炉内对比；窗口平移后没有足够窗口形成有效对比。
- 该时滞是反应、输运、取样和分析仪动态共同形成的有效响应时差，不是纯管道运输时间。十炉是独立实验单位，炉内窗口不是独立炉次。

[最终研究报告](reports/final/Q2_2_FINAL_RELATIONSHIP_STUDY.md) · [补充稳健性检验](reports/final/Q2_2_LAG_HYPOTHESIS_ROBUSTNESS.md) · [复算入口](experiments/q2_lag_robustness/) · [紧凑结果](results/q2/lag_hypothesis_robustness/)。

### Q2.3 第三轮：同炉同耗氧进度匹配（封存后探索性补充）

- 在同一炉次内，以累计耗氧进度为匹配变量，对低流量与高流量窗口进行无放回一对一匹配；90 s 为主窗口，180 s 为敏感性窗口，同时检查 Pearson/Spearman、不同流量分位及进度 caliper。
- H0、90 s、Pearson、25/75 分位、0.15 caliper 下，CO 与 CO₂ 各形成 7 对、覆盖 5/10 炉；炉次中位时滞差（高流量减低流量）分别为 +4 s、+8 s，95% 炉次 Bootstrap 区间分别为 [−4, +6] s、[−26, +20] s；两种气体均仅 1/5 炉呈负差。
- 0.05 和 0.10 进度 caliper 均无匹配；0.15 下配对进度差中位数为 0.134，说明主分析只是放宽容差后的阶段近似匹配，共同支持仍然不足。
- 因此第三轮仍未获得“高流量对应更短时滞”的稳健证据，也不能反向断言高流量会延长时滞。它是封存后的探索性 addendum，不改变原有冻结决定，不作因果解释。

[第三轮报告](reports/final/Q2_3_STAGE_MATCHED_LAG_ROUND3_ADDENDUM.md) · [复算入口](experiments/q2_stage_matched_lag/v1/) · [紧凑结果与 QA](results/q2/stage_matched_lag_2026-11-28/)。

### Q2.3 第四轮：可识别性与检验功效审计（封存后探索性补充）

- 以 H0、90 s、Pearson 为主分析，71 个窗口/气体、每炉 4–8 个窗口；流量与累计耗氧进度存在炉内相关，线性进度调整后的残差流量 SD 中位数约 0.880 m³/s。
- 连续阶段调整使用全部 10 炉；线性与二次进度控制下，CO/CO₂ 点估计接近零且符号会变化，所有全窗口主分析 95% 炉次聚类区间跨零。排除 30 s 搜索边界窗口后也未出现稳定负向关系。
- 条件功效模拟每个效应量 1,200 次：连续调整达到 80% 功效所需负向效应约 4–6 s/炉内残差流量 SD；第三轮匹配法约 8–12 s。小效应仍难以排除。该模拟在窗口级时滞估计上注入效应，不是原始信号层面的物理仿真。
- 原始 Data.zip 指纹一致；本地重建曲线与仓库冻结曲线字节哈希不同，报告明确限定为关键数值级复现，不声称字节级复现。
- 历史决策：第三/四轮未改变 V1 冻结结论。V2 重启的是跨工况有效响应时滞识别，不是重复搜索独立流量效应；物理输运时间及独立因果效应仍受独立观测缺失限制。

[第四轮报告](reports/final/Q2_3_STAGE_MATCHED_LAG_ROUND4_POWER_AUDIT.md) · [复算入口](experiments/q2_stage_matched_lag/v2/) · [匹配、回归、功效与 QA](results/q2/round4_identifiability_2026-11-28/)。

## 5. Q3：模型候选与淘汰依据（尚未封存）

下表按 CO₂ / CO 列示。Q3 主候选实验均为同一批十炉上的探索，跨轮数值须核查评分域和提前量；以下不构成独立确认。

| 实验 | 结果/定位 | 证据 |
| --- | --- | --- |
| 初始 19 模型族双时基嵌套留炉 | 760 项评分；光谱增量未稳定证实，保留作历史基准 | [报告](reports/working/Q3_SPECTRAL_GAS_MODEL_REPORT.md) |
| B 炉 V1–V3 | 单炉专项；V2 B 炉 R² 0.7574/0.9032，不代表十炉泛化 | [报告](reports/working/Q3_B_HOLDOUT_MODEL_REPORT.md) |
| V5 因果光谱 | Q2 固定时滞改造：无反馈融合 0.4633/0.6776；60 s 反馈 0.5790/0.7760；反馈是不同信息集，单列情景 | [报告](reports/working/Q3_V5_CAUSAL_SPECTRAL_REPORT.md) |
| 曲线迁移 | H0 共享曲线 0.4719/0.7155，融合残差树 0.4862/0.7209，融合网络 0.4930/0.7168；树跨三情景更稳健 | [报告](reports/working/第三问异质性曲线机器学习与方差.md) |
| 梯度提升 | H0 融合 0.4519/0.7308；纯过程同结构 0.3841/0.6991；CO 候选优先，CO₂ 保留残差树；第五炉 CO₂ 为负 | [报告](reports/working/第三问梯度提升追加实验20个R2.md) |
| 十炉物理探索 | E | CO₂ 起升先于 CO：10/10 炉，阈值定义下中位领先 77.5 s；光谱单独识别阶段未稳定超过时间基准；非因果结论 | [报告](reports/working/q3_physical_process/REPORT.md) |
| 物理化学机制 V1 | E/H | 尾段 CO₂上升、CO下降、Q_sum下降在 9/10 炉一致；主升段局部光谱—烟气偏移较稳定，尾段相关弱；动量交互提升整体宏平均 R²但仍错过 CO₂尾部反转 | [研究报告](reports/working/Q3_PHYSICAL_MECHANISM_V1.md) · [实验说明](experiments/q3_physical_mechanism_v1/README.md) |
| 阶段条件时滞与阶段专家 V1 | E/H | 嵌套 LOHO 共同支持域：CO₂ 宏平均 R² 0.134→0.569、CO R² 0.709→0.712；路由依赖时间/耗氧阈值。MAE 单位改为原始通道单位，CO₂尾部反转仍失败 | [研究报告](reports/working/Q3_STAGE_AWARE_PREDICTION_V1.md) · [实验说明](experiments/q3_stage_aware_v1/README.md) |
| Q3 测量语义与物理化学审计 V2 | E/H | 同基准 m³/s 解释下，十炉 COx 氧当量/氧枪累计供氧为 2.93–6.53 倍，中位 5.77；尾段 CO₂上升、CO下降、COx通道和下降、表观 CO₂份额上升均为 10/10。单位待数据字典确认 | [研究报告](reports/working/Q3_PHYSICAL_CHEMISTRY_AUDIT_V2.md) · [结果表](results/q3/physical_chemistry_v2/) |

P0：先向数据提供方核实 CO/CO₂单位、氧气列 YQXH、总烟气流量及干湿基准。未核实前，Q2累计排放解释和 Q3物质守恒结论均保持条件性。数值预测方面暂保留 V5、梯度提升、阶段专家，但所有 MAE 标注原始通道单位；下一轮在相同信息集、提前量、评分域和外层炉次下公平比较，并单独评价尾段转折。物理建模优先采用 COx 通道和与表观 CO₂份额两个组成坐标；没有总烟气流量、H₂/H₂O、浴内 C/FeO/温度数据，不拟合绝对反应速率。无独立新炉时明确限制。

[曲线迁移结果](results/q3/curve_transfer/) · [梯度提升 20 个 R²](results/q3/boosted_curve/twenty_r2.csv) · [20 张图](results/q3/boosted_curve/figures/README.md) · [物理过程结果](results/q3/physical_process/)。

### Q3 物理化学机制 V1（2026-11-28，探索性）

- 尾段 60 s 的通道斜率：CO₂、CO、COx 通道和、表观 CO₂份额的方向一致性均为 9/10。**注意：V2 已撤回将 CO+CO₂解释为总碳气体流量的说法；它只是两个浓度型通道的数值和。**
- 首尾 10 s 通道中位数变化：CO₂ +2.295、CO −11.715、COx 通道和 −9.045 个通道单位、表观 CO₂份额 +9.4 个百分点。该结果支持组成重新分配，但不能证明总碳产气减速或排放量下降。
- 气体定义阶段内，主升过渡段局部互相关中位偏移为 CO₂ 32.5 s、CO 30 s；尾段约 42.5 s，但尾段中位绝对相关仅 0.109/0.089。所有阶段标签均为回顾性诊断，不是在线输入。
- K I 双线在 CO 占比转变前 30 s 的局部对比度 10/10 炉上升；控制时间、累计耗氧与宽带亮度后为 7/10，Holm 校正后未达到 5% 显著性，暂列候选状态特征。
- 简化 Ridge 嵌套留一炉消融：fusion_interaction 的宏平均 R²为 CO₂ 0.218、CO 0.372，相对宽谱 fusion 基准 0.149/0.313 有提升；但尾段预测仍把 CO₂回升预测成下降，CO 下降幅度也被低估。总量/份额简单线性分解未改善。
- 当前 Q3 模型 warmup=120 s，覆盖不到早期完整反应建立阶段。下一轮需重新设计启动段评分、阶段在线识别和尾部转折评价。
- 物理诊断脚本已归档于 src/apmcm/q3/physical_mechanism.py，可复现尾段、阶段、阶段时滞和谱线事件表；pilot Ridge 消融 runner 仍待归档。完整 XLSB CLI 加载尚未在本会话运行时内完成，脚本函数已在十炉内存数据上执行核对。

证据边界：十炉已被反复探索，不是独立确认；无炉口 O₂、浴内碳/硅/锰、FeO、温度、管路流速及分析仪阶跃响应真值。互相关偏移不能当作纯运输时间；CO₂表观份额不能当作工业完整后燃比。

[完整报告](reports/working/Q3_PHYSICAL_MECHANISM_V1.md) · [结果表](results/q3/physical_mechanism_v1/) · [实验说明](experiments/q3_physical_mechanism_v1/README.md)。

### Q3 测量语义与物理化学审计 V2（2026-11-28，探索性）

- 原始表头称 CO₂/CO“浓度”，题面又写 m³/s。条件氧平衡检验：若两列为与氧枪供氧同基准的流量，十炉 COx 氧当量积分/氧枪累计供氧为 2.93–6.53 倍，中位数 5.77；该解释不通过物质守恒审查。
- 尾段端点比较（起点、终点各 10 s）：CO₂通道上升 10/10，CO 下降 10/10，COx 通道和下降 10/10，表观 CO₂份额上升 10/10；中位变化分别 +2.295、−11.715、−9.045 通道单位、+9.42 个百分点。
- 尾段起始累计耗氧进度中位数约 89.0%；九炉氧枪速度估计变化在 ±5% 内，第五炉 6C02057 增加 82.4%。第五炉应作为不同操作工况单独审查。
- 机制解释：末段脱碳减弱、CO 后燃相对增强与数据相容；但没有总烟气流量、H₂/H₂O、O₂/N₂及浴内 C/FeO/温度，不能识别完整 PCR、绝对碳排放或反应速率。
- 已将 V1 的 Q_sum 改为 COx 通道和、p_CO2 改为表观 CO₂份额；V1/阶段专家 MAE 单位改为原始通道单位。Q2.1/2.2 绝对流量与排放解释也已加条件性提示。

[完整报告](reports/working/Q3_PHYSICAL_CHEMISTRY_AUDIT_V2.md) · [实验说明](experiments/q3_physical_chemistry_v2/README.md) · [结果表](results/q3/physical_chemistry_v2/)。

### Q3 阶段条件时滞与阶段专家 V1（2026-11-28，探索性）

- 四段诊断边界中位数约为 42.5、110、302.5 s；阶段条件最佳偏移中位数：CO₂ 15/25/20/35 s，CO 0/25/20/35 s。阶段 4 的相关很弱，不作物理输运时间解释。
- 嵌套十炉留一验证、共同支持域：CO₂ 全局时滞 Ridge → 阶段时滞 Ridge → 阶段专家的宏平均 R² 为 0.134 → 0.221 → 0.569；MAE 为 2.934 → 2.837 → 2.123。
- CO 同三模型宏平均 R² 为 0.709 → 0.737 → 0.712，MAE 为 6.378 → 6.321 → 5.973；阶段专家对 CO 的 R² 没有实质提升。
- 仅光谱阶段分类宏平均 F1 为 0.370；时间基线为 0.749，时间/供氧 + 光谱为 0.721。当前不能宣称光谱已识别在线隐状态。
- 时间阈值边界整体平移 ±10 s 后，阶段专家优势仍在；累计耗氧路由对 CO₂ 更好、对 CO 更差，路由方式尚未定型。
- 尾段 60 s：CO₂ 实测中位斜率 +2.456，阶段专家预测 −0.837，方向仅 1/10 炉正确；CO 方向 9/10 正确，但下降幅度明显低估。
- CLI 已从正式 Data.zip 完整执行。启动脚本为 src/apmcm/q3/stage_aware.py，压缩源码包为 src/apmcm/q3/stage_aware_source.py.gz；完整逐时点预测由脚本生成，冻结提交只保留紧凑审计表。

证据边界：四阶段是固定段数的回顾性烟气伪标签；测试炉路由只使用训练炉阈值，但新工况下的边界可迁移性未验证。十炉反复探索不构成独立确认；本版不解决 CO₂ 尾段反转，不是最终或可部署模型。

[完整报告](reports/working/Q3_STAGE_AWARE_PREDICTION_V1.md) · [实验说明](experiments/q3_stage_aware_v1/README.md) · [结果表](results/q3/stage_aware_v1/)。

## 6. 实验与结果完整索引

以下覆盖当前快照全部一级专项实验目录；版本子目录按功能索引。入口存在不代表当前环境已复跑，冻结大表可能由脚本生成或保留于历史包。

| 专项 | 实验入口/说明 | 结果 |
| --- | --- | --- |
| Q1 光谱重构 | [入口](experiments/q1_spectral_reconstruction/) | [Q1](results/q1/) |
| Q2 对齐比较 | [入口](experiments/q2_aligned_comparison/) | [结果](results/q2/aligned_comparison/) |
| Q2 异常筛查 | [V1](experiments/q2_anomaly_review/v1/) | [结果](results/q2/anomaly_review/) |
| Q2 时滞识别 | [入口](experiments/q2_delay_identification/) | [结果](results/q2/delay_identification/) |
| Q2 排放时基 | [入口](experiments/q2_emission_timebase/) | [结果](results/q2/emission_timebase/) |
| Q2.1 正式封存 | [入口](experiments/q2_finalization/) | [结果](results/q2/final_freeze_2026-11-28/) |
| Q2 瞬时流量/异质性 | [V1–V3](experiments/q2_instantaneous_flow/) · [V4（Q2.1）](experiments/q2_instantaneous_flow/v4/) | [结果](results/q2/instantaneous_flow/) |
| Q2 缺失机制 | [入口](experiments/q2_missingness_mechanism/) | [结果](results/q2/missingness_mechanism/) |
| Q2/Q3 联合逆向恢复 | [A 复现](experiments/q2_q3_joint_reconstruction/phase_a/) · [B 计划](experiments/q2_q3_joint_reconstruction/Phase_B_Plan.md) · [C 计划](experiments/q2_q3_joint_reconstruction/Phase_C_Plan.md) | A/B 已执行；C 启动门槛验证未通过，未正式恢复；专项终止 |
| Q2 优化实验 | [入口](experiments/q2_optimized/) | [结果](results/q2/optimized/) |
| Q2 预白化时滞 | [入口](experiments/q2_prewhitened_delay/) | [结果](results/q2/prewhitened_delay/) |
| Q2.3 第三轮阶段匹配时滞 | [入口](experiments/q2_stage_matched_lag/v1/) | [结果](results/q2/stage_matched_lag_2026-11-28/) |
| Q2 时基审计 | [入口](experiments/q2_timebase_audit/) | [结果](results/q2/timebase_audit/) |
| Q3 B 炉 | [入口](experiments/q3_b_holdout/) | [结果](results/q3/b_holdout/) |
| Q3 梯度提升 | [入口](experiments/q3_boosted_curve/) | [结果](results/q3/boosted_curve/) |
| Q3 曲线迁移 | [入口](experiments/q3_curve_transfer/) | [结果](results/q3/curve_transfer/) |
| Q3 物理过程 | [说明](experiments/q3_physical_process/) | [结果](results/q3/physical_process/) |
| Q3 初始光谱气体预测 | [入口](experiments/q3_spectral_gas_prediction/) | [结果](results/q3/spectral_gas_prediction/) |
| Q3 V5 | [入口](experiments/q3_v5_causal_spectral/) | [结果](results/q3/v5_causal_spectral/) |
| Q3 测量语义与物理化学审计 V2 | [说明](experiments/q3_physical_chemistry_v2/) | [结果](results/q3/physical_chemistry_v2/) |

## 7. 下一步（建议优先级）

1. P0：向数据提供方核实 CO/CO₂真实单位、氧气列 YQXH、总烟气流量及干湿基准；在核实前，Q2累计排放解释保持条件性。
2. P0：统一 Q3 公平比较条件，决定每种气体的最终候选与退回模型，报告逐炉分数、误差和失败案例。
3. P0：撰写竞赛论文、摘要与控制页，引用冻结表和明确的探索性结果；不将报告目录中的历史版本当作最新交付。
4. P1：第五炉专项已终止；论文前按 H1/H2 统一复算受时基影响的模型与图表，H0 不再作为正式结果。不人为重建缺失原始观测。
5. P1：完成第二问图表、论文文字和全篇符号/单位的一致性检查；不再扩展第二问模型。

## 8. 后续提交约定

- 实验新增或变更时，记录问题编号、数据版本、信息集、验证协议、运行入口、输出路径、关键结果、证据限制和当前决策；新增专项同步更新第 6 节及首页导航。
- 已封存模型如需改变，新增版本并记录原因，不覆盖历史表格、不把探索性分数写成正式结论。全文报告优先于本总账的摘要数值。
- 结果大文件按既有 LFS/本地复算约定管理；历史资料留在 archive。默认批量脚本仅包含其显式注册的实验，不代表全部专项。
- 本次是文档和索引审查，未独立重新执行全部实验。


## Q2.3 Final Validation and Freeze — 2026-11-28

- Status: **带明确限制封存**; no fifth model-search round.
- H0/90 s absolute Pearson peak median: CO 14 s, CO₂ 14 s. Flow tercile medians: CO 13/12/16 s; CO₂ 13/14/14 s. No monotone decreasing flow-delay relation is supported.
- Known-delay semi-synthetic recovery: noiseless self-check is good, but empirical autocorrelated backgrounds produce weak recovery (90 s MAE roughly 6–13 s; ±2 s recovery generally below 45%). Zero-response 90 s peak medians (CO 14.4 s, CO₂ 14.8 s) overlap the observed 14 s medians.
- The 180 s circular-shift/BH diagnostic has poor empirical-null calibration: panels with at least one q≤0.1 rejection are 37% for CO and 75% for CO₂ across 100 zero-response replications.
- Flow effect: no matches at progress caliper 0.10; at 0.15, 7 pairs from 5 heats per gas. Matched high-minus-low lag differences are +4 s (CO) and +8 s (CO₂), with heat-bootstrap intervals crossing zero. Stage-adjusted coefficients change sign between linear and quadratic specifications.
- Engineering: second-round AR(1) slice syntax fixed; 40-test primary family rerun, 0 Holm-significant. Archived compact records match on every field that was actually archived (24/24 records). Official frozen flow summaries match 20/20 heat/scenario rows.
- The 14 s value is reported only as an apparent response time shift, not a physical gas-transport delay. Full report and compact tables are in the final validation report/results directory.


## Q2.3 团队正式封存决定 — 2026-11-28

**状态：正式封存（带明确证据限制）。** 团队明确结束 Q2.3 研究，保留四轮研究与最终验证。六篇期刊文献、工艺耦合解释、数学条件效应框架及论文可用讨论见[封存文档](reports/final/Q2_3_MECHANISM_LITERATURE_AND_CLOSURE.md)，[BibTeX](docs/methodology/q2_3_mechanism_references.bib)。不把观测非单调解释为违反物理规律，也不声称已证实负向效应被混杂掩盖。本次未修改模型或结果，未复跑实验。CO₂ 匹配中位差口径已核清：论文采用炉次层 +8 s，配对层 +10 s 仅作描述性结果。旧精简 CSV 字段误标已修正，见[一致性审计](results/q2/q2_3_final_validation_2026-11-28/MATCHING_SUMMARY_CONSISTENCY_AUDIT.md)；不重启研究。Q3 不受本次文档封存变更影响。


## Q2.3 源码补归档（2026-11-28）

[完整复现源码与冻结输入](experiments/q2_final_validation/) 已纳入仓库，包含原八个 Python 文件、依赖、配置及可校验恢复的 26 文件源包。不再依赖外部附件才能复跑。归档不重启模型研究，未重新执行 100 次模拟。 原始匹配表已找回：CO₂ 在 0.15 容差下的配对层中位差为 +10 s，炉次层中位差为 +8 s（炉次 Bootstrap 区间 [-26,20] s），旧精简 CSV 将配对层值误记为炉次层字段。以 [原始双统计量表](results/q2/q2_3_final_validation_2026-11-28/matching_summary_original_full.csv) 为准，原始完整表不变，旧精简表可由提交历史追溯；现行精简表已恢复两列。此前争议已澄清，无需重估，结论不变。


## 第五炉专项封存（A/B 已执行，C 门槛验证未通过；2026-11-29 正式终止）

[专项入口](experiments/q2_q3_joint_reconstruction/README.md)。A 的原始 45 个成员文件与原 ZIP 完整归档，本次仅校验文件字节、未重跑实验。B 独立实验支持 H2 相对于 H1 的条件相容性，C 时间定位 MAE 9.384 s、位置覆盖 69.8%，未通过预登记门槛；正式目标重建未启动。最终保留 H1/H2 双情景，专项正式终止；H0 退出正式分析，论文复算尚未执行。[B/C 报告](experiments/q2_q3_joint_reconstruction/phase_bc/README.md)。既有冻结模型、提交区及原始数据不改动。
