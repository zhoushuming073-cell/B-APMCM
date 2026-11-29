# Submission 技术验收

**技术验收通过，材料已随项目结项在 GitHub 归档。** 自动验收的 `BLOCKED_PENDING_HUMAN_INPUT` 状态仍记录人工环节，赛氪提交以平台回执为准。 [正式 Release](https://github.com/zhoushuming073-cell/B-APMCM/releases/tag/apmcm-2026-b-final)

## 可复核成果

- 基线 `f8403ec3e3a2c454f19c179cfa21656ba0948bd3`。679 个原路径均有去向，655 个原件字节一致。其余 24 个现行 Markdown 和 Python 文件更新了索引、相对路径或验收入口。冻结数值、图件和旧提交包字节保持原样。 [盘点](INVENTORY_SUMMARY.md) · [迁移清单](MIGRATION_MAP.csv)
- [正式支撑 ZIP](../Final_Release/Bapmcm26314736fj.zip)来自提交 `3ef43fe31f049b6ce1b4a5d815d42ed2a98088ab`，含 287 个载荷文件及 1 份内嵌清单，共 7,225,086 字节。已核对 CRC、干净解压后的逐文件 SHA-256、白名单和外部收据。 [白名单](../Supporting_Materials/release_manifest.json) · [SHA-256](../SUPPORT_PACKAGE_SHA256.txt) · [验收收据](../SUPPORT_PACKAGE_RECEIPT.json)
- [正式论文](../Final_Release/Bapmcm26314736.pdf)共 176 页，摘要及目录为第 1–2 页，正文及参考文献为第 3–23 页，附录自第 24 页起。PDF SHA-256 为 `93981fc79ed8f002ead9e7d0c655f046f396cb57203a30de60dae774f50d5b2d`。
- 本次重编附录 D 的说明、索引和源码页，使用统一的补充实验标签，并从源码附录移除旧披露生成脚本。逐页比对了第 1–25 页和附录 C 的渲染内容，逐项核对源码索引。
- ZIP 内仅有一份 AI 披露文件，和 [独立提交的 AI 工具使用详情](../Final_Release/AI工具使用详情.pdf)逐字节相同。正式论文参考文献和附录 C 中的三个工具版本与该披露一致。清查了 ZIP 内全部 39 份 Markdown（含 18 份 README）、文件名和可检索 PDF 文本。140 项实验数据、结果、图件或运行脚本逐字节核对通过。数值总账的变化限于状态和索引文字。

## 运行记录

| 检查 | 环境与结果 |
| --- | --- |
| Windows / Linux 环境 | Windows CPython 3.13.7 与 Ubuntu 24.04 CPython 3.12.16 环境锁定依赖校验通过。 |
| ZIP 脱离仓库复核 | 从独立临时目录解压，验证全部 287 个载荷文件的 SHA-256、科学总账和包内 Markdown 链接。 |
| 原始数据 | 官方更正版 SHA-256 匹配，ZIP CRC 通过，10 个工作簿重建成 13,589 行后逐一校验。 |
| 科学总账 | `audit_results.py` 核对 576 条候选结果、1,400 条 Q3 留炉记录及 10 个逻辑图件条目。 |
| 图件重建 | 历史验收重绘了 7 张 H1/H2 图和 V2 诊断 PDF，22 个文件逐字节匹配。此次从新 ZIP 重绘了 Q3 图 9–15 的 PDF 和 SVG，六份绘图数据表与归档一致。 |
| Q3 官方附件复跑 | 科学复现验收从官方附件运行 H1 和四种 H2 时钟，共核对 1,400 行逐炉评分和 1,742,412 条预测记录。反馈时钟违规与目标错配均为 0。本次逐字节核对了实验脚本和结果。 |
| 图 15 的 H1 网格 | 科学复现验收重算了 42 个提前量和反馈组合。4,900 行逐炉评分与归档一致，最大绝对数值差为 3.18×10⁻¹³。CO₂ 初始光谱先验在 42 个条件下均高于完整融合。 |
| 自动化测试 | `python -B -m pytest Source_Code/tests -q -p no:cacheprovider` 共 17 项通过。 |
| Q2 核心复跑 | `run_validation.py --part q2` 从更正数据输出 4 张表，键与字段一致，最大绝对数值差 (6.56×10^{-12})。其中候选轴和描述性时滞表逐数值一致。 |
| V2 运行入口 | 从解压源码成功执行 E1，使用新复跑的过程输入和冻结 V4 校准摘要。 |
| 赛事放行 | `validate_delivery.py --ready --zip ...` 按当前状态返回 2，保留人工确认标记。 |

Q2.1 原观测网格积分阈值在四个 H2 候选上未通过，相关行保留在支撑包。Q3 的本轮复跑在 Windows CPython 3.13.7 完成。查阅 [人工核对记录](RELEASE_BLOCKERS.md) 和 [Q3 复现命令](../Supporting_Materials/Supplementary_Experiments/README.md#reproduce-q3-figures-and-the-h1-lead-grid-from-the-zip)。
