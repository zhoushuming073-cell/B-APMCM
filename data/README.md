# 研究数据

正式分析基于更正版的十炉数据。原始轨迹、条件时基和加工后结果可按以下目录追溯。

| 目录 | 内容 |
| --- | --- |
| [raw/official](raw/official/) | 原始 Data.zip 和十份工作簿。Git LFS 管理的大文件可在克隆后用 `git lfs pull` 拉取。 |
| [interim](interim/) | 从工作簿提取的光谱缓存、过程数据与对齐记录。 |
| [processed](processed/) | 光谱、过程曲线和条件情景产物。 |
| [metadata](metadata/) | [附件清单](metadata/manifest.csv)、[数据审计](metadata/audit.csv)和 [SHA-256](metadata/checksums.sha256)。 |

正式分析包含 13,589 行，每行 2,047 个原生波长通道。第五炉的实际时间戳无法由原表恢复，H1/H2 是独立列示的条件时基。 [时基封存](../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md) · [独立复现的数据获取](../Submission/Supporting_Materials/DATA_ACCESS.md)
