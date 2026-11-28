# Submission 迁移记录

- 顶层按赛氪交付版式组织，新论文和签署控制页由队员定稿后接入。
- 旧论文、LaTeX、历史主文图、旧 ZIP 和旧收据一并保存在 Archive/Competition_Snapshot。探索性或被替代的支撑材料移入 Archive/Former_Support。
- 保留 Supporting_Materials 的核心目录名称，维持数值程序和图件生成器的相对路径。原路径、目标路径和 SHA-256 见 [迁移表](MIGRATION_MAP.csv)。
- 将历史固定机器路径改为工作目录相对引用或者输入参数。原脚本保留在 Archive/Adapter_Origins。
- 现行支撑 ZIP 通过显式白名单构建，输出确定性字节与外部验收收据。
- 本地分支 `codex/submission-delivery-2026-11-29` 的改动限于 Submission。
