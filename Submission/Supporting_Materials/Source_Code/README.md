# Source code

- [H1/H2 replay driver](experiments/delivery_validation_h1_h2/README.md) extracts corrected inputs into new outputs and calls frozen numerical kernels. Legacy machine paths are archived with the original adapters.
- [Q2.3 V2](experiments/q2_regime_delay_v2/README.md) includes its frozen E1 dependency, final-check scripts, H1/H2 sensitivity and independent E2/E6 implementations.
- [Q3 implementation](experiments/q3_integrated_validation/README.md) retains the H1 runner and model core used by the current replay. The H2 adapter lives alongside the replay driver.
- [Candidate figure generator](scripts/build_h1_h2_remaining_figures.py), [result register checker](scripts/audit_results.py) and [package validator](scripts/verify_submission.py) run against archived results.
- See [Reproducibility](../REPRODUCIBILITY.md) for runnable commands and validation scope.
