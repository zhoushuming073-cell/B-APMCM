> **Timebase scope note (2026-11-29):** The native frame/wavelength reconstruction and its morphology are archived on the original row grid. The fifth-heat H0 physical-second labels are no longer a formal analysis timebase. Any duration, time derivative, physical-time plot or cross-heat time comparison must be reviewed under H1/H2 before final paper use. This note does not change the archived native-grid reconstruction values.

# 第一问封存记录｜2026-11-28

**状态：模型与参数冻结；十炉全量复算、输出核验和新版曲面已完成。** 本记录冻结的是可由现有数据支持的重构情景，不将人工注入或模板估值冒充真实异常标签和未截顶峰顶。

## 1. 数据版本与复算范围

- 正式输入：更正版赛事 `Data.zip`，SHA-256：`cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727`。
- 十个炉次、13,589 帧、每帧 2,047 个原生波长通道。
- 所有分析均保留炉次原生波长网格；不将两个标定族的列号直接视为同一波长。
- 2026-11-28 全量复算与既有冻结情景逐点核对：十炉 `screen`、`approved`、`saturated`、`saturation_repaired` 四类掩码，以及完整 `scenario_template` 矩阵全部一致。

## 2. 冻结模型

### 2.1 异常筛查与保守修复

在原生光谱矩阵上令 \(z_{ij}=\log(1+I_{ij})\)。使用 1、3、5 帧及 1、3、5 通道的多尺度时空残差；以每炉前 55% 帧拟合逐通道稳健尺度，并用有效校准区域的 99.9% 分位数确定候选阈值。首末 15 帧和两端各 40 个波长通道不参与候选判定。

候选点必须同时获得前向、后向肩部校正模板。两侧残差方向一致，且满足

\[
D=\min(|z-p_-|,|z-p_+|)>0.12,\qquad D>2|p_--p_+|
\]

才进入异常修复情景。任一方向缺少模板支持时保留原值。该规则是离线回顾性修复，不能直接移作实时预测算法。

### 2.2 饱和数据的三种口径

每个情景文件分别保存：

1. `raw`：不可改写的原始观测；
2. `scenario_anomaly_only`：仅对批准的异常候选进行替换；
3. `scenario_template`：再对有邻帧支持的上限读数加入模板估值，保留估值原样；
4. `scenario_hard_clip_lower_bound`：在 `scenario_template` 基础上，对上限掩码施加 \(I\ge65535\) 的条件性硬截顶下界约束。

历史键 `scenario` 保留为 `scenario_template` 的兼容别名。逐点来源由 `saturation_template_values`、`saturation_repaired`、`saturation_template_below_ceiling`、`saturation_template_above_ceiling` 和 `saturation_unresolved` 保存。

若 65,535 确为仪器硬截顶值，则顶格读数应按右删失观测处理；邻帧模板是条件估值，不是仪器测得的截顶前峰顶。尤其是模板估值低于 65,535 时，不能直接把该数值画成真实强度。即使采用下界情景，也不能据此声称恢复了真实峰顶。

### 2.3 连续曲面定义

对相邻时间节点 \(t_i,t_{i+1}\) 和波长节点 \(\lambda_j,\lambda_{j+1}\)，定义

\[
u=\frac{t-t_i}{t_{i+1}-t_i},\qquad
v=\frac{\lambda-\lambda_j}{\lambda_{j+1}-\lambda_j},
\]

\[
F_h(t,\lambda)=(1-u)(1-v)Z_{ij}+u(1-v)Z_{i+1,j}
+(1-u)vZ_{i,j+1}+uvZ_{i+1,j+1}.
\]

这里 \(Z\) 是选定的节点情景矩阵。该双线性张量积插值在网格节点处精确通过输入值，并在单元边界连续（\(C^0\)）；它不意味着节点之间存在已观测的瞬时物理信息，也不声称一阶导数跨单元连续。

## 3. 十炉复算总账

| 项目 | 数量 |
|---|---:|
| 多尺度筛查候选点 | 51,236 |
| 批准的异常修复点 | 5,074 |
| 65,535 上限读数 | 14,805 |
| 获得邻帧模板估值的上限点 | 14,373 |
| 模板估值低于 65,535 | 3,021 |
| 模板估值不低于 65,535 | 11,352 |
| 尚无模板估值的上限点 | 432 |

逐炉明细见[十炉复算总账](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/results/q1/finalization/q1_full_reconstruction_summary.csv)。逐点上限审计由 `scripts/verify_q1_outputs.py` 从十炉 NPZ 情景重建为 `q1_saturation_audit.csv`。

## 4. 验证证据及边界

- 人工注入：多尺度筛查点召回率 88.24%、事件召回率 79.86%。这是受控合成扰动检验，不是自然异常 Precision/Recall。
- 保守修复门槛：晚段注入点 MAE 平均由 1,713.1 降至 694.5；总 MAE 平均由 3.065 降至 2.217，10 炉中 7 炉改善。仍存在未修复注入点和非零 collateral 修改，不把筛查候选当作可自动删除的异常。
- 跨炉窄峰遮挡：七通道遮挡时，同标定族秩 12 基的 MAE 为 150.4，跨族九炉池化秩 12 为 175.9。峰位置来自算法筛选候选，不是人工确认的物理发射线；秩 18 只作为敏感性结果。
- 饱和模拟：邻帧模板在 50% 与 75% 人工截顶条件下的峰高相对误差中位数约 19.6%；峰面积并非在所有截顶强度下都优于其他方法。人工截顶数据不能替代真实仪器未截顶观测。
- 自然生产异常没有人工标注；真实截顶机制、噪声分布和未截顶峰顶均缺独立真值。因此本问输出应称为“异常修复情景”和“饱和条件情景”，而非唯一真实光谱。

## 5. 三维曲面交付口径

新版十炉曲面采用 `scenario_hard_clip_lower_bound`，并以红色标记全部 65,535 上限观测。波长轴保留全部 2,047 个原生通道；仅为显示与渲染效率，时间轴每 10 帧取一行（5 s）。分析、异常筛查与节点矩阵仍使用全分辨率数据。图页是显示抽样，不是新的模型拟合。

新版十炉 PDF 和 PNG 由以下命令重建：

```bash
python experiments/q1_spectral_reconstruction/run.py
python scripts/verify_q1_outputs.py
```

若需并列查看未施加硬截顶下界的邻帧模板敏感性图：

```bash
python experiments/q1_spectral_reconstruction/run.py --template-sensitivity
```

完整诊断实验（窄峰、遮挡、饱和模拟）可通过统一入口运行：

```bash
python experiments/q1_spectral_reconstruction/run.py --diagnostics
```

单元测试：

```bash
python -m pytest tests/test_q1.py -q
```

复算输出默认写入 `results/q1/rerun/finalization/`，该目录按仓库约定被 Git 忽略；可用 `--output` 指定其他目录。冻结的十炉汇总和绘图参数清单保存在 `results/q1/finalization/`。

## 6. 封存决定

第一问的主算法、参数、数据口径和结论边界冻结。后续论文写作可以压缩表述、调整图文排版，但不得把模板估值写成实测真值，不得把人工注入召回率写成自然异常识别准确率，也不得将双向邻帧离线修复直接表述为实时可用。
