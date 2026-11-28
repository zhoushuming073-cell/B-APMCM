# 2026 APMCM B 题交付目录

当前发布范围为 **支撑材料交接**。Q2.3 采用 V2，第五炉采用 H1/H2 条件分析。正式赛事整套材料仍待放行，状态见[放行清单](RELEASE_CHECKLIST.md)。

| 文件 | 用途 |
| --- | --- |
| [支撑材料目录](Supporting_Materials/README.md) | 模型、源码、数据溯源、结果、图件、配置及环境 |
| [支撑材料 ZIP](Bapmcm26314736fj.zip) | 已验收快照 `e9d43d7` 的打包件 |
| [打包验收收据](SUPPORT_PACKAGE_RECEIPT.json) · [SHA-256](SUPPORT_PACKAGE_SHA256.txt) | 核对 ZIP 的来源提交、字节数、文件数和摘要 |
| [英文论文](Bapmcm26314736.pdf) · [阅读版](Reading_copy.pdf) · [LaTeX 源稿](Paper_source.zip) · [原论文图件](Figures/) | 研究快照 `7eb12ef`，等待按现行时基和证据口径更新 |
| [AI 使用记录](AI工具使用详情.pdf) | 由队员核实及确认文件名后提交 |

Q2.3 的[最终口径](Supporting_Materials/Mathematical_Models/Q2_3_Final_Delivery.md)、[V2 图](Supporting_Materials/Figures/Q2_3_V2/lag_identification_v2.pdf)和[复跑结果](Supporting_Materials/Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/)已对应。Q1/Q2.1 最新附图见 [H1/H2 图件更新](Supporting_Materials/Figures/appendix/H1_H2_update_2026-11-29/README.md)。Q3 包含旧 H0/H1 实验和新 H1/四条候选 H2 轴上的集成模型核心复算。

[新增 H1/H2 科研图件](Supporting_Materials/Figures/paper/H1_H2_update_2026-11-29/README.md)包含 Q2.2、Q2.3 V2 和 Q3 的七张图及复现清单。本次图件归档独立于上次验收的 ZIP 快照。

## 支撑包验收

进入 `Supporting_Materials/` 运行：

```powershell
python -B Source_Code/scripts/verify_submission.py
python -B Source_Code/scripts/build_submission_zip.py --verify-only ../Bapmcm26314736fj.zip --receipt ../SUPPORT_PACKAGE_RECEIPT.json
```

[交接及重建说明](Supporting_Materials/SUPPORT_HANDOFF.md)列出干净环境测试和打包步骤。更正版原始数据另行取得。赛事文件名、时限和上传回执按报名系统核对，签名承诺书由队员办理。
