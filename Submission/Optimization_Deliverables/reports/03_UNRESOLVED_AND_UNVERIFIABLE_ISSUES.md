# Unresolved Issues and Unverifiable Conclusions Checklist

To uphold strict scientific honesty at an APMCM Grand-Prize standard, the following empirical ambiguities and physical hypotheses remain **unverifiable from the ten official workbooks alone** and are explicitly documented as open boundaries in the manuscript rather than overstated as proven facts:

---

## 1. Metrological & Data-Recording Ambiguities

1. **Exact Missing-Frame Timestamps in Fifth Heat `6C02057`**:
   - *Known*: $775$ rows deliver $3{,}536.60\,\mathrm{m^3}$ net oxygen ($9.14\,\mathrm{m^3/s}$ under $0.5\,\mathrm{s}$/row is unphysical), and $31.3\%$ zero counter increments match irregular $0.5\,\mathrm{s}$ row loss ($24.9$--$32.3\%$) rather than regular $1\,\mathrm{s}$ thinning ($6.6$--$8.6\%$).
   - *Unresolvable without plant logs*: The exact wall-clock timestamps of the missing frames cannot be uniquely recovered (best joint reconstruction position MAE $= 9.384\,\mathrm{s}$ vs. $5\,\mathrm{s}$ gate). H1 and the four H2 axes (`R711`, `R740`, `R763`, `C740`) are conditional sensitivity scenarios, **not** recovered ground-truth clocks or confidence intervals.
2. **Absolute Physical Units of the Off-Gas Analyzer Columns (`CO`, `CO2`)**:
   - *Known*: Workbook headers state `concentration` while prompt text states `m^3/s`; assuming same-basis $\mathrm{m^3/s}$ implies off-gas $\mathrm{O}_2$ equivalents $5.46$--$6.53\times$ blown lance $\mathrm{O}_2$ under H1.
   - *Unresolvable without duct flowmeter/calibration sheets*: Converting volume fractions (%) to true species volumetric flow ($\mathrm{m^3/s}$) or total mass emission requires an unrecorded hood off-gas flow series $F_{\mathrm{duct}}(t)$ and reference temperature/pressure basis.
3. **True Unclipped Spectral Peak Intensities Above Detector Ceiling (`65,535`)**:
   - *Known*: $14{,}805$ cells hit the 16-bit ADC ceiling ($65{,}535$), bounding true intensity from below under hard clipping ($I^{\mathrm{true}}_{i,j}\ge 65{,}535$).
   - *Unresolvable without dual-exposure / neutral-density channels*: Neighbor-shoulder templates ($19.6\%$ median height error in artificial censoring tests) provide only conditional reconstructions $Z_{i,j}=\max(\widehat{I}^{\mathrm{tmpl}}_{i,j},65{,}535)$, **never** verified physical peak maxima ($432$ persistently saturated core cells lack clean local neighbors altogether).
4. **Precision / False-Discovery Rate on Unlabeled Natural Spectral Spikes**:
   - *Known*: On balanced patch controls ($n_\pm=1{,}507/1{,}500$ at $\Delta z=0.12/0.40$), the formal `proposed_bilateral_gate` achieves $0.998/1.000$ precision ($1$ and $0$ false positives) with conservative recall $0.386/0.193$ (while the historical `archived_joint` temporal peak screen on $n_\pm=1{,}575/1{,}561$ pairs reaches $1.000$ precision and $0.822/0.979$ recall prior to shoulder-offset gating).
   - *Unverifiable on natural pixels*: Because the ten industrial workbooks carry no ground-truth artifact annotations, an isolated one-frame physical flash with identical spatio-temporal support to a cosmic-ray/readout spike cannot be separated with $100\%$ certainty without synchronized dual-spectrometer hardware.

---

## 2. Physical Process & Causal-Identification Limits

5. **Sub-Second Instantaneous Lance Oxygen Flow Pulses**:
   - *Known*: The nonnegative integral cubic B-spline matches cumulative counter volume analytically to $\le 1.82\times 10^{-12}\,\mathrm{m^3}$ and achieves $2.397\,\mathrm{m^3}$ mean blocked-CV counter MAE on H1.
   - *Unverifiable*: Integral accuracy on a quantized counter does **not** directly validate rapid sub-second valve transients $\hat{q}_h(t)$, which require an upstream high-frequency mass/vortex flowmeter.
6. **Pure Physical Duct Transport Time $\tau_{\mathrm{tr}}$ and Monotone Flow--Delay Law**:
   - *Known*: Apparent V2 oxygen-to-gas lags lie around $30$--$50\,\mathrm{s}$ ($\mathrm{CO}$) and $40$--$60\,\mathrm{s}$ ($\mathrm{CO}_2$), and neither tertile medians nor within-heat paired contrasts ($\Delta_{\mathrm{CO}}=-5.5\,\mathrm{s}$, $\Delta_{\mathrm{CO}_2}=-15.0\,\mathrm{s}$ on H1) confirm shorter lag at higher lance flow.
   - *Unverifiable*: By Proposition 1 ($G_g(t)=x_g(t-\tau)=\tilde{x}_g(t-\tau-c)$) and Eq. (10) (omitted-variable confounding between lance flow and blow stage, $r=0.18$--$0.85$), pure duct transport time cannot be disentangled from bath emulsion residence, hood post-combustion, and analyzer response without inert gas tracer pulses or an independent mouth-gas sensor.
7. **Analyzer Probe Hardware Wear or Maintenance Lifetime Savings**:
   - *Known*: Sparse scheduled feedback every $5\,\mathrm{s}$ ($10\%$ of native $2\,\mathrm{Hz}$ data reads) or $15\,\mathrm{s}$ ($3.3\%$ reads) achieves $0.9750 / 0.9313$ and $0.9678 / 0.9077$ macro $R^2$ on H1.
   - *Unverifiable*: Retrospective subsampling proves reduced *algorithmic data-read reliance* only; whether physical probe fouling, thermal shock, or filter replacement intervals improve requires intermittent physical suction/purge hardware and multi-month plant durability trials.

---

## 3. Statistical Generalization Boundaries

8. **Prospective Blind Multi-Campaign Generalization & End-of-Blow Shocks**:
   - *Known*: Nested outer-LOHO eliminates future and test-heat leakage within the 10-heat evaluation, yet model families and preprocessing designs were developed on the same 10-heat archive ($H=10$). Furthermore, open-loop $\mathrm{CO}_2$ degrades sharply during the final-$60\,\mathrm{s}$ end-of-blow reversal ($\text{RMSE}=4.16$--$4.36$), and abrupt post-publication drops within the $14\,\mathrm{s}$ lead window incur transient lag until the next scheduled feedback tick.
   - *Required for external proof*: Freezing the complete codebase, lead rule, and inner-CV selector *before* acquiring a new multi-grade converter campaign with logged hardware packet arrival times.
