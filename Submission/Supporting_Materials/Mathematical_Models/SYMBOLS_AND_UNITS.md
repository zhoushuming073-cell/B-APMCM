# Symbols and units

| Symbol | 中文 | English | Unit | Scope and provenance |
| --- | --- | --- | --- | --- |
| \(h\) | 炉次 | Heat index | 1 | Observed workbook identity |
| \(i,j\) | 网格索引 | Local frame/wavelength indexes | 1 | Q1 observed rows and calibrated grid |
| \(t\) | 秒轴或发布时间 | Scenario time or Q3 forecast publication time | s | Clock convention; H2 tested conditionally |
| \(\lambda_{\rm wave}\) | 波长 | Calibrated wavelength | nm | Q1 workbook header |
| \(I,Z,z\) | 光强、情景光强、对数光强 | Recorded intensity, reconstruction node, log transform | instrument scale; \(z=\log(1+I)\) | Q1 observed and derived |
| \(u,v\) | 插值局部坐标 | Bilinear local coordinates | 1 | Q1 interpolation inputs |
| \(O,\widehat O,Q\) | 累计耗氧、拟合、净耗氧进度 | Measured cumulative oxygen, fit, fitted net dose | m³ oxygen | Q2 observation and estimates |
| \(q,\widehat q\) | 供氧流量 | Oxygen flow and spline estimate | m³ oxygen/s | Q2.1 derived flow |
| \(B_j,A_{ij},c_j\) | 样条、积分基、系数 | Spline basis, integrated basis, coefficients | 1, s, m³ oxygen/s | Q2.1 terms |
| \(W,D_2,\lambda\) | 权重、二阶差分、惩罚 | Robust weights, coefficient difference, smoothing penalty | fitted conventions | Q2.1 model terms |
| \(G_g,E_g\) | 烟气观测及通道积分 | Recorded analyzer channel and its time integral | recorded channel units; channel units × s | Gas concentration versus flow unresolved |
| \(\tau,\Delta\tau\) | 表观时滞、低减高差 | Effective lag and matched low-minus-high difference | s | Q2.3 positive-peak comparisons |
| \(d\) | 提前量 | Training-fold forecast lead | s | Q3 selected from training windows |
| \(x_i,y_i,b_i\) | 输入、目标、基线 | Feature vector, target, baseline | standardized feature vector; recorded channel units | Q3, features available before publication |
| \(\beta,\alpha,\gamma\) | 回归系数、惩罚、反馈增益 | Ridge coefficients, penalty, feedback gain | channel units per scaled feature; penalty convention; dimensionless gain | Q3 fitted in training folds |
| \(R_h^2\), MAE, RMSE | 逐炉评分 | Heat-level prediction metrics | dimensionless \(R^2\); channel units otherwise | Q3, equal-heat macro average |
