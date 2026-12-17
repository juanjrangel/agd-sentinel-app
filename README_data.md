# Data and configuration — AGD-Sentinel (Cortinas)

## cortinas_campaign_data.csv
Measured shear-strength parameters and hydraulic conductivity of the colluvial
sliding layer at the Cortinas landslide (Toledo, Colombia). Strength values come from
consolidated-drained direct shear tests.
Source: Buenahora et al. (2026a), Bull. Eng. Geol. Environ. 85:98, Tables 4 and 5.
Documented failure: August 2021. The 2021 values were measured on already-failed
(moved) material two months after the event.

Columns:
- `year`: campaign year.
- `cohesion_kPa`: effective cohesion c' (kPa).
- `friction_deg`: effective friction angle phi' (degrees).
- `ks_m_per_s`: saturated hydraulic conductivity (m/s), from permeability tests.
- `condition`: state of the material (pre-failure / post-failure moved colluvium).
- `borehole`: borehole identifier.
- `depth_m`: SAMPLING depth interval of each specimen.

Limitation: `depth_m` is the sampling depth of each specimen (1.5-3.0 m, boreholes S1 and S2), not the
failure-surface depth used in the model (about 13 m, see config). Strength measured
at sampling depth is therefore applied to a deeper failure surface; this is a
declared limitation of the study.

## cortinas_config.json
Model configuration. `z_reference_m` (13) is the approximate depth reached by the
2021 failure surface (model geometry), sampled over `z_m` = [8, 16]; it must not be
confused with the specimen sampling depth above. `beta_reference_deg` (30) is the
maximum terrain slope, sampled over [26, 34]. The field-implied linear degradation
rates (alpha = 1.60 kPa/yr; delta = 2.375 deg/yr) derive from the measured
2017->2021 states (manuscript Section 2.3).

Monte Carlo block (`monte_carlo`):
- `N` (1000) and `rho_c_phi` (-0.62), with `rho_documented_range` = [-0.5, -0.7].
- `c0_std_kPa` (3.0) and `phi0_std_deg` (2.5): adopted standard deviations of the
  initial strength pair.
- `c0_truncation_kPa` ([10, 30]) and `phi0_truncation_deg` ([20, 40]): truncation
  bounds of the sampled strength pair.

The `seeds` block lists the seed of each script (see below).

## Seeds (reproducibility)
Each analysis script uses its own documented seed and must be run from the repository
root. Figures are reproduced by:

| Script | Seed | Figures / outputs |
|---|---|---|
| `field_evidence_figure.py` | deterministic | Fig. 1 (`fig_field_evidence.png`) |
| `master_run.py` | 42 | Fig. 3 (`fig_realcase.png`), Fig. 4 (`fig_envelopes.png`), `master_metrics.json` |
| `sensitivity_analyses.py` | 7 | Fig. 5 (`figE_rates.png`), Fig. 7 (`figA_noise.png`), Fig. 8 (`figC_convergence.png`); baselines (Table 2) |
| `deterioration_laws.py` | deterministic | Fig. 6 (`fig_laws.png`) |
| `sobol_analysis.py` | 7 | Fig. 9 (`fig_sobol.png`) |
| `verification_analyses.py` | 11 | Fig. 10 (`figPDP.png`); critical-region error, coverage, timings |
| `supplementary_analyses.py` | 2026 | Figs. S1-S3 (`figS1_degree.png`, `figS2_residuals.png`, `figS3_depth.png`) |

Fig. 2 is a schematic of the framework architecture and is not script-generated.
