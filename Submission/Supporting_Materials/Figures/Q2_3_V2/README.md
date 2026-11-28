# Q2.3 V2 lag figure

[Published PDF](lag_identification_v2.pdf). Panel A uses the `main` row per gas from [summary.csv](../../Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check/summary.csv). Panel B uses [simulation_summary.csv](../../Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check/simulation_summary.csv) to show semisynthetic recovery within ±6 s at SNR 1. See the [H1/H2 sensitivity results](../../Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/h1_h2/) and [formal V2 scope](../../Mathematical_Models/Q2_3_Final_Delivery.md).

From `Supporting_Materials/`, run `python -B Source_Code/scripts/build_figures.py --v2-lags-only --output-dir ../verified_figures`.
