# 2026 APMCM B 题｜研究与交付归档

**项目于 2026 年 11 月 30 日结项。** 本仓库记录转炉炉口火焰光谱、供氧过程与 CO/CO₂ 烟气观测通道的建模研究。正式论文和支撑材料已发布到 GitHub Release。后续可按本页索引查阅和复算。

## 正式交付

| 文件 | 下载 |
| --- | --- |
| 英文论文，176 页 | [Bapmcm26314736.pdf](https://github.com/zhoushuming073-cell/B-APMCM/releases/download/apmcm-2026-b-final/Bapmcm26314736.pdf) |
| 签署承诺书，单页 | [Bapmcm26314736cns.pdf](https://github.com/zhoushuming073-cell/B-APMCM/releases/download/apmcm-2026-b-final/Bapmcm26314736cns.pdf) |
| 支撑材料 | [Bapmcm26314736fj.zip](https://github.com/zhoushuming073-cell/B-APMCM/releases/download/apmcm-2026-b-final/Bapmcm26314736fj.zip) |
| AI 使用详情 | [AI 工具使用详情](https://github.com/zhoushuming073-cell/B-APMCM/releases/download/apmcm-2026-b-final/AI_Tool_Use_Details.pdf) |

Release 中的 AI 披露下载名为 `AI_Tool_Use_Details.pdf`。支撑 ZIP 中的同一份文件使用正式中文名 `AI工具使用详情.pdf`。请认准表中四个具名附件。 [GitHub Release](https://github.com/zhoushuming073-cell/B-APMCM/releases/tag/apmcm-2026-b-final) · [交付索引](Submission/README.md) · [技术验收](Submission/QA/FINAL_QA_REPORT.md)

## 研究结论

正式分析采用更正版的 10 个炉次，共 **13,589 条观测**，每条包含 **2,047 个原生波长通道**。第五炉 `6C02057` 在 H1 和四个 H2 候选时基下分别检验，真实缺帧过程和逐帧时间戳仍不可识别。

| 问题 | 采用的模型与结论 |
| --- | --- |
| Q1 光谱重构 | 在原生网格上进行多尺度筛查、保守修复与双线性连续重构，生成十炉光谱曲面。饱和点的模板估值按情景解释。 [光谱重构](Submission/Supporting_Materials/Mathematical_Models/Q1_Spectral_Reconstruction.md) |
| Q2.1 过程曲线 | 用非负积分 B 样条估计供氧，用局部均值和 PCHIP 重构及积分烟气通道。烟气通道单位存在口径差异，积分按通道累计量解释。 [过程曲线模型](Submission/Supporting_Materials/Mathematical_Models/Q2_1_Gas_Curve_Reconstruction.md) |
| Q2.2 氧剂量关系 | 在共同氧剂量范围内比较十炉的阶段响应。CO 后段维持高位，CO₂ 在第二阶段较高。 [H1/H2 结果](Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q2/relationships_summary.csv) |
| Q2.3 工况与时滞 | 采用 V2 长窗口和工况内配对分析。十炉结果未稳健支持流量升高时表观时滞缩短，绝对物理输运时滞仍不可识别。 [V2 答题口径](Submission/Supporting_Materials/Mathematical_Models/Q2_3_Final_Delivery.md) |
| Q3 跨炉预测 | 只使用发布时可获得的信息，采用嵌套十炉留一验证。H1 下训练折标定提前量为 13–14 秒。无反馈时，CO 全融合与 CO₂ 初始光谱先验的炉均 R² 分别为 **0.8690**、**0.6966**。5 秒反馈时，两者分别为 **0.9750**、**0.9313**。 [统一比较数据](Submission/Supporting_Materials/Supplementary_Experiments/Figure_Assets/figures_data/fig12_q3_unified_model_comparison.csv) |

Q3 的两种反馈条件拥有不同的信息集。上述结果来自同一批十炉的回顾性样本外验证，适用边界详见 [封存研究总账](RESEARCH_STATUS.md)。

## 仓库导航

| 目录 | 内容 |
| --- | --- |
| [Submission](Submission/README.md) | 正式交付文件、支撑材料、LaTeX 源包及验收记录 |
| [data](data/README.md) | 官方原始附件、工作簿、数据审计和校验值 |
| [docs](docs/README.md) | 赛题与规则、方法说明、实验协议 |
| [experiments](experiments/README.md) | 按问题组织的实验入口和历史比较 |
| [results](results/README.md) | 冻结结果、图表和证据索引 |
| [reports](reports/README.md) | 最终研究报告、工作记录和论文材料导航 |
| [src/apmcm](src/apmcm/) · [configs](configs/) | 研究源码与运行配置 |
| [scripts](scripts/) · [tests](tests/) | 校验、批量运行、重绘和测试 |
| [archive](archive/README.md) | 早期工程和实验快照 |

## 复现与验收

查阅 [支撑材料复现说明](Submission/Supporting_Materials/REPRODUCIBILITY.md) 获取独立运行的输入、依赖和输出路径。Q3 图 9–15 的复现从官方附件生成逐点预测，再重绘图件。 [Q3 图件复现步骤](Submission/Supporting_Materials/Supplementary_Experiments/README.md#reproduce-q3-figures-and-the-h1-lead-grid-from-the-zip)

研究代码的锁定依赖对应 Windows / CPython 3.13。从仓库根目录准备环境并运行数据校验和单元测试。

```powershell
git lfs pull
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
python scripts/verify_data.py
python -m pytest
```

正式支撑 ZIP 的文件白名单、校验值和结果总账可单独验证。

```powershell
python Submission/validate_delivery.py --zip Submission/Final_Release/Bapmcm26314736fj.zip
```
