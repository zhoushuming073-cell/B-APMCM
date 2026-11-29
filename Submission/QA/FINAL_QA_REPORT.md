# Submission 技术验收

**支撑包技术验收通过。赛事整套材料状态 `BLOCKED_PENDING_HUMAN_INPUT`。** 新版英文论文已编排，待队员确认科学内容和完整 AI 使用声明。

## 可复核成果

- 基线 `f8403ec3e3a2c454f19c179cfa21656ba0948bd3`。679 个原路径均有去向，655 个原件字节一致。其余 24 个现行 Markdown 和 Python 文件更新了索引、相对路径或验收入口。冻结数值、图件和旧提交包字节保持原样。 [盘点](INVENTORY_SUMMARY.md) · [迁移清单](MIGRATION_MAP.csv)
- 候选 ZIP 来自提交 `cdfe70e1f149c746d37835c356f2da8cb1f5172c`，使用显式白名单。219 个载荷文件及 1 份内嵌清单，共 3,095,129 字节。执行了 CRC、干净解压、逐文件 SHA-256、白名单和外部收据检查。连续两次构建 ZIP 的 SHA-256 一致。 [白名单](../Supporting_Materials/release_manifest.json) · [验收收据](../SUPPORT_PACKAGE_RECEIPT.json)
- [新版论文](../Bapmcm26314736.pdf)共 117 页。摘要第 1 页、目录第 2 页、正文和参考文献至第 13 页。解压[排版源包](../Manuscript_Source/Paper_source.zip)后重新编译，117 页文本和半尺度像素渲染均与交付 PDF 一致。PDF SHA-256 为 `742e64b991bbbdbc6d219c0663869be07fcd60ff03464e445beee052750c77a7`。刊印版源码匿名处理了一处仓库账号。

## 运行记录

| 检查 | 环境与结果 |
| --- | --- |
| Windows 环境 | 新建 Windows CPython 3.13.7 venv，安装锁定依赖，`pip check` 通过。 |
| ZIP 脱离仓库复核 | 从新目录解压，验证 219 个文件及包内 Markdown 链接。 |
| 原始数据 | 官方更正版 SHA-256 匹配，ZIP CRC 通过，10 个工作簿重建成 13,589 行后逐一校验。 |
| 科学总账 | `audit_results.py` 核对 576 条候选结果、1,400 条 Q3 留炉记录及 10 个逻辑图件条目。 |
| 图件重建 | 两个脚本重绘 7 张 H1/H2 图和 V2 诊断 PDF，22 个文件逐字节匹配。 |
| 自动化测试 | `python -B -m pytest Source_Code/tests -q -p no:cacheprovider` 共 17 项通过。 |
| Q2 核心复跑 | `run_validation.py --part q2` 从更正数据输出 4 张表，键与字段一致，最大绝对数值差 (6.56×10^{-12})。其中候选轴和描述性时滞表逐数值一致。 |
| V2 运行入口 | 从解压源码成功执行 E1，使用新复跑的过程输入和冻结 V4 校准摘要。 |
| 赛事放行 | `validate_delivery.py --ready --zip ...` 按当前状态返回 2，等候人工材料。 |

Q2.1 原观测网格积分阈值在四个 H2 候选上未通过，相关行保留在候选包。Q3 核查覆盖已归档逐炉统计和独立时间审计，完整 H1/H2 训练依赖原 Linux/fork 环境，留作单独的科研复跑。查阅 [人工待办](RELEASE_BLOCKERS.md) 和 [复现命令](../Supporting_Materials/REPRODUCIBILITY.md)。
