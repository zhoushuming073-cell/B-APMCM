# Final Submission | 最终赛事交付

2026 APMCM B 题比赛交付准备区。**当前为待核验版本，尚非最终上传版本。** 本目录与实验开发、研究记录及历史归档分离。

更新日期：2026-11-29（北京时间）。

## 赛氪上传清单

截止时间：2026-11-30 09:00（北京时间，具体要求以实际提交页面为准）。

| 交付物 | 正式文件名 | 大小上限 | 当前状态 |
| --- | --- | --- | --- |
| 英文论文（含 Summary Sheet） | [Bapmcm26314736.pdf](Bapmcm26314736.pdf) | 50 MB | 已生成；待核查最新研究口径及匿名性 |
| 全员签字承诺书 | Bapmcm26314736cns.pdf | 20 MB | 待队员签署并单独提交，不在仓库公开个人信息 |
| AI 使用说明 | Bapmcm26314736ai.pdf | 20 MB | [现有说明](AI工具使用详情.pdf)待补齐实际使用记录并按要求命名 |
| 支撑材料 | Bapmcm26314736fj.zip | 200 MB | [旧 ZIP](Bapmcm26314736fj.zip)已存在；须从最终确认的目录重新构建 |

其他归档材料：[15 页阅读版](Reading_copy.pdf) · [LaTeX 源稿](Paper_source.zip) · [论文图件](Figures/)。

论文现有快照依据研究版本 `7eb12ef`，不能仅凭文件存在判定已符合最新研究决策。GitHub 归档与报名系统上传是两个独立状态。

## 支撑材料目录

```text
Supporting_Materials/
├── README.md
├── Mathematical_Models/   # 模型、验证报告和文献
├── Source_Code/           # 核心代码、实验入口、测试及打包脚本
├── Processed_Data/        # 紧凑数据审计与来源校验
├── Results/               # 实验结果、逐炉指标与 QA
├── Figures/               # 论文图件
├── configs/               # 数据及模型配置
├── pyproject.toml
└── requirements.lock.txt
```

详见[支撑材料复现指南](Supporting_Materials/README.md)。

| 研究部分 | 已归档材料 | 尚需核验 |
| --- | --- | --- |
| Q1 | 光谱重构模型、源码、十炉结果、图件 | 涉及第五炉物理时间轴的图表与统计 |
| Q2 | 六类曲线重构、耗氧关系、历史时滞及稳健性验证代码和结果 | Q2.3 V2 收尾证据是否已纳入交付；统一时基及单位解释 |
| Q3 | 集成验证报告、紧凑结果、七个原始 Python 脚本及部分候选实验 | 全流程独立复跑、最终模型确认及 H1/H2 口径复算 |

Q3 集成源码位于 [q3_integrated_validation](Supporting_Materials/Source_Code/experiments/q3_integrated_validation/)。七个脚本（extract、prepare、prepare_h1、prepare_raw_baseline、run、model_core、verify）均已核查存在。原始数据、生成缓存和完整逐点预测未全部随包保存；历史运行可按原说明重建，但本次文档更新未执行全量复算。

## 最新研究口径

- [第五炉时基封存决定](../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md)：H0 仅保留历史记录，H1/H2 为正式双假设；受第五炉时间轴影响的结果尚待复算核验。不得把 H0 结果改标签冒充 H2，不能编造缺失帧或真实时间戳。
- [Q2.3 V2 最终封存](../reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md)：未稳健识别高流量对应更短时滞，不将互相关峰位认定为物理输运时间。
- CO/CO₂ 通道单位尚存在解释冲突；绝对排放量解释须保留条件，不能将未经确认的通道数值当成真实体积流量。
- Q3 历史集成验证为同一批十炉的回顾性嵌套留炉评估，不是外部工业验证。

## 最终提交前核验

- [ ] 论文、摘要页、图表、模型及数值结果按最新研究口径统一。
- [ ] 检查 Q2.3 V2 证据与 H1/H2 复算结果的交付覆盖；无法识别的项目明确说明。
- [ ] 在干净工作副本中完成必要复现与结果对照，记录实际执行情况。
- [ ] 运行 `Supporting_Materials/Source_Code/scripts/verify_submission.py`，再使用 `build_submission_zip.py` 重新生成正式 ZIP；检查完整性、文件大小及内容。
- [ ] 核查论文匿名性、PDF 可读性、AI 使用记录、承诺书及四项正式文件命名。
- [ ] 队员完成报名系统上传，并核对提交确认状态。

支撑 ZIP 不应包含官方原始 Data.zip、XLSB 工作簿、Git LFS 指针、临时缓存、虚拟环境或无关历史实验。仅保留与交付有关的模型、源码、必要结果及复现说明。

研究决策见 [RESEARCH_STATUS.md](../RESEARCH_STATUS.md)。
