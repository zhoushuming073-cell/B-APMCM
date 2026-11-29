# Submission 技术验收

**支撑包技术验收通过。赛事整套材料状态 `BLOCKED_PENDING_HUMAN_INPUT`。** 新版英文论文已编排，待队员确认科学内容和完整 AI 使用声明。

## 可复核成果

- 基线 `f8403ec3e3a2c454f19c179cfa21656ba0948bd3`。679 个原路径均有去向，655 个原件字节一致。其余 24 个现行 Markdown 和 Python 文件更新了索引、相对路径或验收入口。冻结数值、图件和旧提交包字节保持原样。 [盘点](INVENTORY_SUMMARY.md) · [迁移清单](MIGRATION_MAP.csv)
- 正式支撑 ZIP 来自提交 `97937967f6b9810ffc6f73ccd46042890939e120`，使用显式白名单。302 个载荷文件（含新增特等奖优化实验脚本、灵敏度结果 CSV、16 组矢量图及 LaTeX 源码）及 1 份内嵌清单，共 9,012,309 字节（SHA-256 `47f1c6a7339a817f08d5ca9b6391bdbb6d37c0e8ecac3f0e8b165b7d86e75617`）。执行了 CRC、干净解压、逐文件 SHA-256、白名单和外部收据检查。连续两次构建 ZIP 的 SHA-256 一致。 [白名单](../Supporting_Materials/release_manifest.json) · [验收收据](../SUPPORT_PACKAGE_RECEIPT.json)
- [特等奖优化版论文](../Bapmcm26314736.pdf)共 178 页：第 1 页摘要、第 2 页目录、第 3–23 页正文与参考文献（共 23 页 $\le 25$ 页上限）、第 24–26 页附录 A–D、第 27–178 页完整匿名 Python 源码附录。PDF SHA-256 为 `eb26093306ff4fa93e450d037ee3faaff75cf70280cf906b8801f1bf6716f7c0`；全本 178 页经逐页检索确认零中文字符、零仓库账号及本地路径片段泄漏。[AI工具使用详情.pdf](../AI工具使用详情.pdf) 完整覆盖 2026-11-26 至 2026-11-29 的 OpenAI Codex 与 Google Antigravity (Gemini) 工作记录。

## 运行记录

| 检查 | 环境与结果 |
| --- | --- |
| Windows / Linux 环境 | Windows CPython 3.13.7 与 Ubuntu 24.04 CPython 3.12.16 环境锁定依赖校验通过。 |
| ZIP 脱离仓库复核 | 从独立临时目录干净解压，验证全部 302 个文件 SHA-256、科学总账及包内 Markdown 链接。 |
| 原始数据 | 官方更正版 SHA-256 匹配，ZIP CRC 通过，10 个工作簿重建成 13,589 行后逐一校验。 |
| 科学总账 | `audit_results.py` 核对 576 条候选结果、1,400 条 Q3 留炉记录及 10 个逻辑图件条目。 |
| 图件重建 | 两个脚本重绘 7 张 H1/H2 图和 V2 诊断 PDF，22 个文件逐字节匹配。 |
| 自动化测试 | `python -B -m pytest Source_Code/tests -q -p no:cacheprovider` 共 17 项通过。 |
| Q2 核心复跑 | `run_validation.py --part q2` 从更正数据输出 4 张表，键与字段一致，最大绝对数值差 (6.56×10^{-12})。其中候选轴和描述性时滞表逐数值一致。 |
| V2 运行入口 | 从解压源码成功执行 E1，使用新复跑的过程输入和冻结 V4 校准摘要。 |
| 赛事放行 | `validate_delivery.py --ready --zip ...` 按当前状态返回 2，等候人工材料。 |

Q2.1 原观测网格积分阈值在四个 H2 候选上未通过，相关行保留在候选包。Q3 核查覆盖已归档逐炉统计和独立时间审计，完整 H1/H2 训练依赖原 Linux/fork 环境，留作单独的科研复跑。查阅 [人工待办](RELEASE_BLOCKERS.md) 和 [复现命令](../Supporting_Materials/REPRODUCIBILITY.md)。
