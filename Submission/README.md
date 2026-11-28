# Final Submission | 最终赛事交付

本目录是 2026 APMCM B 题的正式交付准备区。**目录中存在文件，不代表这些文件已经达到最终上传状态。** 当前版本仍有研究口径更新和支撑材料重建工作，具体以 [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) 为准。

## 当前文件

- [英文论文（含 Summary Sheet）](Bapmcm26314736.pdf)
- [15 页阅读版](Reading_copy.pdf)
- [LaTeX 源稿](Paper_source.zip)
- [论文图件（历史主文图）](Figures/)
- [Q1/Q2.1 新增附录图件](Supporting_Materials/Figures/appendix/)
- [AI 使用说明](AI工具使用详情.pdf)
- [支撑材料 ZIP](Bapmcm26314736fj.zip)

论文 PDF、阅读版和 LaTeX 源稿目前均存在，但它们依据研究快照 `7eb12ef` 生成，早于 2026-11-29 的第五炉时基最终决策。受时基影响的结果完成 H1/H2 复算并更新全文之前，不应将当前论文认定为最终可上传版本。

## 新增 Q1/Q2.1 附录图件（2026-11-29）

- [Q1 异常筛查与饱和处理统计图](Supporting_Materials/Figures/appendix/q1_anomaly_saturation_summary.pdf)
- [Q2.1 十炉原始观测与平滑对照图（10页）](Supporting_Materials/Figures/appendix/q2_1_raw_reconstruction_all_heats.pdf)
- [图件说明与数据来源](Supporting_Materials/Figures/appendix/figure_manifest.md)

Q2.1 图件采用样本序号而非秒作为横轴；第五炉仅展示原始观测，未沿用旧 H0/H1 平滑结果。CO/CO2 按原始记录通道值展示，不赋予尚未核实的绝对流量或排放含义。该批图件属于附录诊断素材，不替代 H1/H2 下游模型复算。

## 赛氪上传清单

以实际提交页面和赛事正式通知为准。仓库记录的截止时间：**2026-11-30 09:00（北京时间）**。

| 交付项 | 规定命名 | 仓库当前文件 | 当前状态 |
| --- | --- | --- | --- |
| 英文论文（含 Summary Sheet） | `Bapmcm26314736.pdf` | 同名 PDF | 文件存在；须完成 H1/H2 复算、论文更新和队员审定 |
| 承诺书 | `Bapmcm26314736cns.pdf` | 未存入仓库 | 必交；打印后由全体队员手写签名，单独上传 |
| AI 使用说明 | `Bapmcm26314736ai.pdf` | `AI工具使用详情.pdf` | 文件存在；须核对实际使用记录，并按规定文件名另存/上传 |
| 支撑材料 | `Bapmcm26314736fj.zip` | 同名 ZIP | 旧版压缩包；须在材料更新后重新构建，当前版本不得直接上传 |

队伍编号为 `apmcm26314736`。承诺书包含队员签名及个人信息，不建议放入 Git 仓库；由队员自行保管并通过赛事系统提交。

## 支撑材料结构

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

当前目录已包含 Q1/Q2 模型说明、Q1/Q2/Q3 代码、紧凑结果、数据审计元数据、图件、配置和依赖文件。Q3 集成实验的七个核心 Python 脚本已经纳入 `Source_Code/experiments/q3_integrated_validation/`；当前实现支持 H0/H1，尚未实现 H2。

## 当前科学交付阻断项

2026-11-29 的 [第五炉时基最终封存决定](../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md) 优先于此前报告中的 H0/H1 口径：

- H0（第五炉 0.5 s/行、连续完整）退出正式分析，仅保留历史记录。
- H1（第五炉约 1 s/行）与 H2（原始约 0.5 s 采样、存在不规则缺帧）是正式分析的两个假设情景；H2 是优先机制解释，不是已经确认的真实时间轴。
- 受时基影响的 Q1 物理时间标注、Q2 瞬时流量/积分/关系/时滞、Q3 时间特征/预测提前量/留炉评分，必须按最终决策复核或复算。不能把旧 H0 结果直接改名为 H2。
- 当前支撑材料中的 Q2/Q3 数值表和图件仍是旧版 H0/H1 结果；Q3 集成 runner 仅支持 H0/H1。
- 当前论文 PDF 和 LaTeX 源稿尚未根据上述决策完成更新。

因此，当前 ZIP 即使通过结构检查，也不代表科学内容已达到最终提交标准。

## 原始数据与支撑包

官方更正版 `Data.zip` 的 SHA-256：

```text
cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727
```

原始 ZIP 和十个 XLSB 工作簿应由队员单独保存，不应复制进支撑材料 ZIP。支撑材料只保留必要的数据来源、炉次映射、审计和校验元数据。

当前 `Bapmcm26314736fj.zip` 是旧快照。待模型、报告、图件和复现说明更新后，从 `Supporting_Materials/` 执行：

```powershell
python -m pytest Source_Code/tests -q
python Source_Code/scripts/verify_submission.py
python Source_Code/scripts/build_submission_zip.py
```

构建后还须检查 ZIP 完整性、内容清单和 200 MB 大小限制，并确认没有原始数据或缓存文件。

**完整放行条件见 [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md)。**

## Independent replay update (2026-11-29)
The core H1/H2 driver now completes from empty output and all 25 checked archived CSVs are byte-identical. Available Q2.3 V2 scripts and primary H1/H2 lag sensitivity are validated. [Report](Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md). This does not update the manuscript, build a final ZIP or certify every historical candidate. E2/E6 complete original runners are still missing.

## E2/E6 and isolated environment update (2026-11-29)
Independent E2/E6 reimplementations and evidence are archived; original full runners remain unrecovered. 20/20 E2 event lags, 36/36 E2 median comparisons and 10/10 E6 historical compact results match. A newly installed offline Linux venv completed the core H1/H2 replay, 25/25 CSVs byte-identical; online pip installation was blocked. [Detailed report](Supporting_Materials/Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md). The manuscript and final ZIP are not updated.

## Support-only handoff (current priority)
Paper and AI declaration are deferred by team direction; signed commitment is a manual team item. The selected H1/H2 core workflow and E2/E6 independent reimplementations have been executed and isolated core replay passed (see [SUPPORT_HANDOFF.md](Supporting_Materials/SUPPORT_HANDOFF.md)). Earlier statements that no H2 code or replay exists are superseded. H0 and earlier experiments remain historical, not current paper evidence. The ZIP must be rebuilt and independently verified from the complete tracked support tree; only a verified receipt certifies packaging. This does not approve the deferred paper or AI declaration.


## Q2.3 正式交付口径
[V2 唯一正式版本](Supporting_Materials/Mathematical_Models/Q2_3_Final_Delivery.md)；[V1 历史说明](Supporting_Materials/Mathematical_Models/Q2_3_V1_Historical_Note.md)。V1 专属独立文件移出交付副本，根研究仓库完整保留。论文、AI 声明及旧 ZIP 未修改。
