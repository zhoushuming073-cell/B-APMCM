# Final Submission | 最终赛事交付

本目录为 2026 APMCM B 题最终交付的准备区，与研究记录、实验开发及历史归档分离。

## 当前论文版本

[论文（含源码附录）](Bapmcm26314736.pdf) · [15 页阅读版](Reading_copy.pdf) · [LaTeX 源稿](Paper_source.zip) · [图件](Figures/) · [AI 使用说明](AI工具使用详情.pdf) · [支撑材料 ZIP](Bapmcm26314736fj.zip)

本版依据研究快照 `7eb12ef`，包含 Q2.3 E6 及十炉 Q3 结果。GitHub 归档状态与报名系统提交状态分别记录。

## 赛氪上传清单

以实际提交页面为准。截止时间：2026-11-30 09:00（北京时间）。

| 文件 | 命名规则 | 格式 | 大小上限 | 状态 |
| --- | --- | --- | --- | --- |
| 英文论文（含 Summary Sheet） | B{TeamNumber}.pdf | PDF | 50 MB | 已生成，待队员审定 |
| 承诺书（打印后全员手写签名） | B{TeamNumber}cns.pdf | PDF（亦支持图片） | 20 MB | 必交，待完成 |
| AI 使用说明 | B{TeamNumber}ai.pdf | PDF | 20 MB | 已生成，待队员补齐实际使用记录 |
| 支撑材料 | B{TeamNumber}fj.zip | ZIP（亦支持 RAR/7z/PDF） | 200 MB | 目录已重组；ZIP 待重建，Q3 集成源码待补 |

TeamNumber 为完整参赛队号（含 apmcm 前缀）。本次按队伍要求归档带队号的论文；签名承诺书由队员单独办理。

## 支撑材料建议结构

```text
Supporting_Materials/
├── README.md
├── Mathematical_Models/
├── Source_Code/
├── Processed_Data/
├── Results/
├── Figures/
├── configs/
├── pyproject.toml
└── requirements.lock.txt
```

- 仅纳入与正式论文对应的模型、代码、必要处理数据、结果与复现说明。
- 不纳入赛题原始数据、Git LFS 指针、历史实验归档或临时文件。
- 确保 Q1–Q3 最终模型、图表、参数和运行入口与论文一致。
- AI 使用说明应如实记录实际工具、使用环节及人工核验；具体要求以赛事正式规范为准。
- 提交前检查论文匿名性、文件命名、PDF 可读性、文件大小及上传确认状态。
- 签名承诺书含个人信息，由队员保管并提交报名系统。

## 状态

[Supporting_Materials](Supporting_Materials/) 已按指定结构重组，纳入 Q1、Q2 冻结模型、源码、紧凑结果、图件及现有 Q3 组件材料，并排除直接原始数据副本。Q3 集成验证报告与紧凑结果已归档，但对应的完整 runner、model_core、预处理脚本及运行缓存尚未进入仓库。新 ZIP 构建脚本已加入 Supporting_Materials；当前 Bapmcm26314736fj.zip 仍是旧版，不应直接上传。请先恢复 Q3 集成源码、完成复现核验，再运行 build_submission_zip.py 生成正式支撑材料包。既有研究资料见 [reports](../reports/) 与 [RESEARCH_STATUS.md](../RESEARCH_STATUS.md)。
