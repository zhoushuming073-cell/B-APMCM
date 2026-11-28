# Model and claim register

The table identifies the models used for candidate evidence. The paper section column in the [result register](../FINAL_RESULTS_REGISTER.csv) refers to proposed sections. Page numbers will be assigned after the manuscript is reconciled. [Symbols and units](SYMBOLS_AND_UNITS.md) · [Figure register](../Figures/FIGURE_MANIFEST.csv)

## Q1 · Native-grid spectral reconstruction

**Input and target.** Use each heat's observed frame order and native wavelengths (nm). The target is a continuous interpolant between observed grid nodes. In the fifth heat a physical-second axis is conditional. Use frame coordinates for its clock-independent displays.

**Estimator.** Screen \(z=\log(1+I)\) with the frozen multiscale residual detector. The detector compares temporal neighborhoods with local wavelength context. Per-heat robust thresholds and bilateral agreement govern the approved repairs. Repair only approved runs. Retain raw intensity, anomaly-only, template and hard-ceiling lower-bound scenarios. A 65,535 reading marks a recorded ceiling. With \(u,v\in[0,1]\) the local time/frame and wavelength fractions, interpolate the selected intensities \(Z\) on a cell by
\[
(1-u)(1-v)Z_{ij}+u(1-v)Z_{i+1,j}+uvZ_{i+1,j+1}+(1-u)vZ_{i,j+1}.
\]
Here \(i\) indexes time and \(j\) indexes wavelength. This is tensor-product linear interpolation with exact grid-node agreement. Detection and repair occur before interpolation.

**Evidence.** The full replay summary enumerates ten heats. The controlled injection benchmark compares the retained detector against prior-soft and Hampel baselines. Point recall uses injected cells as denominator. An event is recovered if a detector flag intersects its injected region. The archived injection program combines short time spans, varied wavelength widths and amplitudes on reserved frames. Read the full-grid counts and separate injection results in the register. Neither injection recall nor template agreement establishes natural-anomaly identification or true saturated peak tops. The two-sided repair is offline.

[Detailed model](Q1_Spectral_Reconstruction.md) · [Executable](../Source_Code/src/apmcm/q1/reconstruct.py) · [Native-grid result](../Results/Delivery_Validation_H1_H2/Q1/q1_full_reconstruction_summary.csv) · [Injection evidence](../Results/Q1/diagnostics/q1_anomaly_allheat.csv) · Q1-F01.

## Q2.1 · Process channel reconstruction

**Oxygen.** Let \(B_j\) be clamped cubic B-spline basis functions on the scenario clock and \(A_{ij}=\int_{t_0}^{t_i}B_j(s)\,ds\). Fit
\[
\min_{c\geq0}\ \|W^{1/2}(Ac-(O-O_0))\|_2^2+\lambda\|D_2c\|_2^2,
\quad \widehat q(t)=\sum_jc_jB_j(t),
\quad \widehat O(t)=O_0+\int_{t_0}^t\widehat q(s)\,ds.
\]
The fixed per-heat knot spacings and penalties are taken from the archived V4 summary. The replay applies two robust reweighting iterations. Nonnegative coefficients give nonnegative flow and a nondecreasing cumulative curve. The comparison with raw differencing, blocked cross-validation, and frozen selection are in the original Q2.1 report.

**Gas signals.** Reconstruct k2 channel curves with local means and PCHIP, then integrate the interpolant. Here \(E_g\) is a recorded-channel integral. The raw trapezoidal integral serves as a numerical baseline. Its difference from the interpolant integral is a check on numerical treatment.

**Validation.** Use the four original blocked folds for cumulative oxygen MAE. The current input contains ten H1 runs and four fifth-heat H2 sensitivity fits. Preserve the distinction between analytic integral consistency, the independent observed-grid trapezoid discrepancy, and held-out MAE against observed oxygen. The old observed-grid check fails for all four H2 cases. The candidate report preserves those failures and the evidence about discretization.

[Detailed model](Q2_1_Gas_Curve_Reconstruction.md) · [Replay source](../Source_Code/experiments/delivery_validation_h1_h2/validate_q2_core.py) · [Fixed parameters](../Results/Q2/instantaneous_flow/v4/flow_summary.csv) · [Clock-specific QA](../Results/Delivery_Validation_H1_H2/Q2/core_validation.csv) · Q2.1-F01.

## Q2.2 · Oxygen-dose relationships

Define \(Q(t)=\widehat O(t)-\widehat O(t_0)\). For each scenario let \(Q^\star=\min_h Q_h(t_{\rm last})\). The four equal-width dose bands use edges \(jQ^\star/4\). Find crossing times on the monotone fitted oxygen curve. For each heat and band plot
\[
\frac{E_g(t_{j+1})-E_g(t_j)}{t_{j+1}-t_j}
\quad\text{and}\quad
\frac{E_g(t_{j+1})-E_g(t_j)}{Q^\star/4}.
\]
Average ten heats equally. The historical row mean is an alternate column for comparison. The current plot uses elapsed-time weighting. This is a stage summary without a fitted causal dose-response law. CO shows a late high plateau and CO₂ peaks in the second stage in the five clock cases. The second ratio has units of recorded channel units times seconds per m³ of oxygen. It needs channel calibration for a physical emissions interpretation.

[Replay analysis](H1_H2_Delivery_Validation.md) · [Historical baseline method](Q2_2_Oxygen_Dose_Relationships.md) · [Current result](../Results/Delivery_Validation_H1_H2/Q2/relationships_summary.csv) · Q2.2-F01 and Q2.2-F02.
## Q2.3 · V2 apparent lags

Use the frozen V2 oxygen-only regime audit and positive-peak correlation on a 2 s grid. The primary long-window run uses 180 s windows, 60 s detrending and nonnegative lags up to 90 s. The representative flow for a window defines its low/mid/high tertile within the analysis. The direct-stage branch separately compares matched low and high regime windows, with 60 s windows and the same detrending scale. The statistic is
\[
\Delta\tau=\operatorname{median}_{h\in\text{matched}}
(\tau_{h,\mathrm{low}}-\tau_{h,\mathrm{high}}),
\]
after aggregating within each heat and stage. Positive values support shorter shifts at higher flow. The direct-stage CO sign varies across conditional clocks and the CO₂ differences remain negative. The 180 s V2 tertile patterns are nonmonotone across the five clock cases. The peak may combine reaction dynamics, transport, instrument and timing effects. Circular shifts and injected-lag recovery diagnose estimator behavior. The archive includes independent E2/E6 implementations and comparison results. The complete original E2/E6 runners were unrecovered.

[V2 scope and limitations](Q2_3_Final_Delivery.md) · [Source](../Source_Code/experiments/q2_regime_delay_v2/README.md) · [Results](../Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/h1_h2/) · Q2.3-F01 and Q2.3-F02.

## Q3 · Integrated forecasts with optional feedback

The held-out heat supplies only data available by publication. Use current/past one-sided spectral features, first-frame descriptors, and trailing oxygen-flow and dose features. Use training heats to estimate the rounded median apparent lag and set a gas-specific lead \(d\). The base candidate repertoire includes a shared oxygen-dose template, initial-feature adaptation of the template, an equal-heat ridge model and averaged per-heat ridge coefficients. For residual candidates with a training cross-fitted baseline \(b_i\), fit the ridge objective
\[
\min_\beta\frac{1}{H}\sum_{h=1}^{H}\frac{1}{n_h}\sum_{i\in h}
    (y_i-b_i-x_i^\top\beta)^2+\alpha\|\beta_{\mathrm{slope}}\|_2^2 .
\]
The frozen candidates vary penalty and residual strength. The model scaling and candidate/gain selection are inside training folds. For the enabled feedback protocol the forecast has the form
\[
\widehat G(t+d)=\max\{0,v(t+d)+\gamma[G(s)-v(s)]\},\qquad s\leq t ,
\]
where \(v\) denotes the base forecast indexed by detector target and \(s\) the latest eligible recorded feedback sample. If none exists, apply no residual. Scoring uses detector timestamps at or after 60 s. Under a candidate H2 clock select observed rows at or before the relevant clocks. This is a conditional experiment, with no recovery of a real missing timestamp grid.

Compare fusion, process, prior, ongoing spectra and persistence at matched targets/leads within each fold/scenario. Feedback off, 5 s and 15 s are explicit information protocols. Compute \(R_h^2=1-\operatorname{SSE}_h/\operatorname{SST}_h\) and MAE/RMSE on the recorded analyzer channel; macro scores average the ten heat-level metrics. Do not pool the target values to reconstruct macro R². The register checks 1,400 fold scores against aggregate R² and RMSE and preserves separate CO/CO₂ results. The initial spectrum prior has the higher CO₂ macro R² at 5 s across the five cases. Independent target and feedback-clock checks are available. Deployment benefits depend on availability of analyzer readings, and these ten heats provide retrospective rather than external validation.

[Underlying model](Q3_Integrated_Validation.md) · [H1/H2 replay and QA](H1_H2_Delivery_Replay_and_Q2_3_V2.md) · [Outcome tables](../Results/Delivery_Validation_H1_H2/Q3/) · Q3-F01–F04.
