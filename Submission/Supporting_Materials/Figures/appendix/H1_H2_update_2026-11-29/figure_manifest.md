# Figure Manifest — H1/H2 Update (2026-11-29)

| Figure | Contents | Timebase / interpretation |
|---|---|---|
| `q1_anomaly_saturation_summary.pdf/.svg` | Screened anomaly candidates, approved repairs, saturation disposition across ten heats | Native frame-wavelength counts; invariant to fifth-heat H1/H2 clock assumptions |
| `q2_1_raw_reconstruction_all_heats.pdf` | 11 pages of cumulative oxygen, oxygen-increment proxy, CO2 and CO channels | Nine non-fifth heats at 0.5 s/row; fifth heat shown under both H1 and H2 |
| `q2_1_raw_reconstruction_<HEAT>.svg` | Individual non-fifth heat pages | 0.5 s/row |
| `q2_1_raw_reconstruction_6C02057_H1.svg` | Fifth heat H1 page | Approximately 1 s/row; 2-second K2 smoother on gas channels |
| `q2_1_raw_reconstruction_6C02057_H2.svg` | Fifth heat H2 page | Observed row index; no unique second-based smoother |

## Audit counts

The Q1 figure uses `q1_audit_counts.csv`, a frozen native-grid audit table. Totals: 51,236 screened anomaly candidates; 5,074 approved anomaly repairs; 14,805 saturation observations; 432 unresolved saturation observations. The Q1 chart does not rerun the underlying spectral detection pipeline.

## Interpretation constraints

1. H1 and H2 are scenario assumptions for the fifth heat, not recovered true timestamps.
2. Under H2, irregular missing-record locations are not uniquely observed; assigning an exact physical-second axis would overstate identification.
3. CO/CO2 remain native recorded channels. No absolute-flow or emissions interpretation is made because measurement semantics remain unresolved.
4. These figures are supporting diagnostics, not a replacement for the frozen research reports or the final release checklist.
