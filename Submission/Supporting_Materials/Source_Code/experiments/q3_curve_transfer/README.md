# 第三问曲线迁移、残差树与神经网络

在 Supporting_Materials 根目录安装项目依赖、设置 `PYTHONPATH=Source_Code` 并准备官方数据后运行。

    python Source_Code/experiments/q3_curve_transfer/run.py

复算写入 Results/Q3/curve_transfer/rerun。需要官方 Data.zip；先运行 `Source_Code/scripts/prepare_data.py`，本地生成 process.csv 与 raw_*.npz 缓存。缓存不纳入提交 ZIP。入口核对官方原文件哈希并核对缓存的过程通道。本次冻结实验另曾逐一核对十炉光谱与原始工作簿。

七种模型、三个情景、两种气体，共 420 个逐炉评分。模型超参数固定，主情景提前量在训练炉内选择。每个外层测试炉完整留出。独立炉次数为十。

[研究报告](../../../Mathematical_Models/Q3_Spectral_Gas_Model_Candidate.md)。完整逐点预测与方差表未纳入本提交包；这里只保留紧凑结果与方法说明。
