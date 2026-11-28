# Q2.3 最终归档与远端分支审计（2026-11-28）

Q2.3 V2 已带证据限制重新封存，以 [最终复核报告](Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) 为唯一现行停止决定。不得将历史候选时滞当作确认的物理真值。Q1、Q2.1、Q2.2非时滞及Q3其他研究不改动。

本次核验 main 已有 V2 封存报告、README、RESEARCH_STATUS、最终复核 run.py/stage.py（blob 分别 fe24539738d5812f1d9b7eaaff6f2cc5fb500698、fc5d300f239f18282aab2dc40c6fd6fa1f42d894），并补归档直接工况及半合成恢复紧凑结果。未重新运行任何模型。完整会话实验包保留：
- Q2_Regime_Delay_E2.zip SHA256 fc565aa7fa47b7c5a64e81affeb459f3277692d549ac15277a24842ec6b0694f
- Q2_Regime_Delay_V2_E3_E5.zip SHA256 e6b1f29190dd49a75393a4fd5bb05e35003709d8851f474611f7753ab924612f
- Q2_Joint_Delay_Review.zip SHA256 4bd402b5ab89b1678d801df6b50e53b9d18474321c37c1787528c059597bc574
- Q2_Final_Delay_Verification.zip SHA256 bba471b1fcaec109f15b492fb69f9fdb232bc4fb91fc95eabb84d7bfa07e04a0

上述包的原始字节仍在会话交付，未声称全部二进制归档至 GitHub。

## 远端分支核验

核验基准 main b9d3ae1ce3c18ec2dbad2e992c60dd901ad134c5（随后仅追加本次封存整理）。八个相关分支的工作已经进入 main。两分支为 main 祖先；其余六个 PR 已合并到 main、合并提交均为 main 祖先、分支末端与 PR 合并时的 head SHA 一致，无后续未合并提交。因历史合并方式，部分原分支显示 diverged，不代表工作内容未合并，不再重复合并旧版文档以覆盖新版。

| 远端分支 | 已核验末端 | 集成证据 |
| --- | --- | --- |
| audit/q2-first-round-20261128 | 24ce12dfeb4a13df2321f93367131117e7d23e48 | main 祖先 |
| q2-stage-matched-lag-round3 | 0b86ece6177c49e91483ee94b46b31a87870e2f3 | [PR #5](https://github.com/zhoushuming073-cell/B-APMCM/pull/5) |
| q2-stage-matched-lag-round4 | b2b0f42eb300dd7e08105632c3a4d57595f54aaf | [PR #7](https://github.com/zhoushuming073-cell/B-APMCM/pull/7) |
| q23-final-validation-freeze | 11488c53bf1725723f01ba69bfddb2926348b550 | [PR #9](https://github.com/zhoushuming073-cell/B-APMCM/pull/9) |
| q23-final-validation-source-archive | 2688f190d9d3ff31243f05b01cf98d64511d89c5 | [PR #11](https://github.com/zhoushuming073-cell/B-APMCM/pull/11) |
| q23-literature-final-closure | 5f395d24124fd3d8ca6826bd6d0e53b01e5ad7c7 | [PR #10](https://github.com/zhoushuming073-cell/B-APMCM/pull/10) |
| q23-matching-consistency-audit | aa4bc1273e3f8777aa45fee57f728d707ff83f12 | [PR #12](https://github.com/zhoushuming073-cell/B-APMCM/pull/12) |
| q23-round2-unified-lag-20261128 | bde929049f01518419e3bdec1886ef9698aba41d | main 祖先 |

当前工具支持内容提交、PR合并与引用更新，不支持删除远端分支。未执行删除，也未新建分支。只有在再次核对远端末端与上表一致后，才可删除上述八个分支。其他 Q1/Q3/提交材料分支不在删除范围。
