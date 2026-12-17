# AGD-Sentinel: Geotechnical Degradation Prediction Framework ⛰️

AGD-Sentinel is an open-source hybrid deterministic-statistical software framework designed to project the temporal degradation of infinite slopes. The framework integrates pseudo-static Limit Equilibrium Methods (LEM) with polynomial regression machine learning algorithms to estimate the temporal decline of the Factor of Safety (FS).

This repository contains the source code, predictive models, and deployment configurations referenced in our manuscript submitted to *Geotechnical and Geological Engineering* (Springer).

## 🌐 1. Cloud Deployment (Online Version)

To ensure universal accessibility, rapid testing, and peer-review evaluation, the application is deployed through Streamlit Cloud. No local installation is required.

* **Live application:** https://agd-sentinel.streamlit.app/

## 💻 2. Local Execution (For Users with Python Installed)

If Python 3.9 or higher is already installed on your system, the source code can be executed directly from this lightweight repository.

**Step-by-step instructions:**

1. Clone or download this repository and extract it to your local machine.

2. Open a terminal or command prompt and navigate to the extracted folder.

3. Install the required mathematical and visualization dependencies by running:

   ```text
   pip install -r requirements.txt
   ```

4. The application can be launched using either of the following methods:

   * **Option A:** Double-click the `run_AGD_Sentinel.bat` file included in the repository.

   * **Option B:** Execute the command `streamlit run app.py` directly from the terminal.

## 📊 3. Reproducing the manuscript figures

Each script is self-contained and must be executed from the root of the repository (`python <script>.py`), because outputs (PNG, JSON) are written to the current directory. Each script reproduces specific figures and metrics from the manuscript with a fixed seed.

| Figure | Script | Output file | Seed |
|---|---|---|---|
| Fig. 1 | `field_evidence_figure.py` | `fig_field_evidence.png` | deterministic |
| Fig. 2 | Schematic (architecture), not script-generated | n/a | n/a |
| Fig. 3 | `master_run.py` | `fig_realcase.png` | 42 |
| Fig. 4 | `master_run.py` | `fig_envelopes.png` (+ `master_metrics.json`) | 42 |
| Fig. 5 | `sensitivity_analyses.py` | `figE_rates.png` | 7 |
| Fig. 6 | `deterioration_laws.py` | `fig_laws.png` | deterministic |
| Fig. 7 | `sensitivity_analyses.py` | `figA_noise.png` | 7 |
| Fig. 8 | `sensitivity_analyses.py` | `figC_convergence.png` | 7 |
| Fig. 9 | `sobol_analysis.py` | `fig_sobol.png` | 7 |
| Fig. 10 | `verification_analyses.py` | `figPDP.png` | 11 |
| Figs. S1-S3 (Online Resource 1) | `supplementary_analyses.py` | `figS1_degree.png`, `figS2_residuals.png`, `figS3_depth.png` | 2026 |

Table 2 (baseline comparison) and the numerical values quoted in the text are printed to the console by the scripts. `master_metrics.json` is the consolidated output of `master_run.py`.

For detailed data configuration and literature sources, please refer to the `README_data.md` file included in this repository.

## 📥 4. Portable Offline Version (No Python Required)

For field applications in environments without internet connectivity, a fully isolated and preconfigured offline environment has been packaged (approximately 700 MB).

1. Download the complete offline package: https://www.dropbox.com/scl/fo/jmno52o6nv2f3ujq7prfq/AD9Serks9dcd2FZe9MAW9To?rlkey=lw9hajcv47s6wdxkrk0gkllcx&e=1&dl=0

2. Extract the downloaded `.zip` folder.

3. Double-click the `run_AGD_Sentinel.bat` script.

## 🔬 Scientific Framework

**AGD-Sentinel combines:**

* Pseudo-static infinite slope stability analysis
* Time-dependent geotechnical degradation functions
* Low-order polynomial regression (quadratic, *n = 2*, retained for parsimony; degree selected by cross-validation, see Online Resource 1)
* Correlated Monte Carlo uncertainty propagation and Sobol global sensitivity analysis (Rosenblatt space)
* Interactive visualization through Streamlit and Plotly

## 📂 Repository Structure

```text
/.devcontainer                 Codespace configuration
LICENSE                        Software license (MIT)
README.md                      Main project documentation
README_data.md                 Data and configuration details
app.py                         Main Streamlit application
cortinas_campaign_data.csv     Geotechnical campaign data
cortinas_config.json           Model configuration and seeds
deterioration_laws.py          Alternative deterioration laws (Fig. 6)
field_evidence_figure.py       Field-evidence figure (Fig. 1)
fig_envelopes.png              FS envelopes under uncertainty (Fig. 4)
fig_field_evidence.png         Field evidence (Fig. 1)
fig_laws.png                   Alternative laws figure (Fig. 6)
fig_realcase.png               Real-case FS sequence (Fig. 3)
fig_sobol.png                  Global sensitivity figure (Fig. 9)
figA_noise.png                 Observation-noise sensitivity (Fig. 7)
figC_convergence.png           Monte Carlo convergence (Fig. 8)
figE_rates.png                 Sensitivity to degradation rates (Fig. 5)
figPDP.png                     Partial-dependence curves (Fig. 10)
figS1_degree.png               Degree selection (Fig. S1)
figS2_residuals.png            Surrogate-to-engine residuals (Fig. S2)
figS3_depth.png                Depth sweep (Fig. S3)
master_metrics.json            Consolidated outputs of master_run.py
master_run.py                  Main figures and metrics (Figs. 3-4)
requirements.txt               Python dependencies
run_AGD_Sentinel.bat           Windows execution script
sensitivity_analyses.py        Rates, noise, baselines, convergence (Figs. 5, 7, 8)
sobol_analysis.py              Sobol sensitivity analysis (Fig. 9)
supplementary_analyses.py      Online Resource 1 analyses (Figs. S1-S3)
verification_analyses.py       Verification checks and PDP (Fig. 10)
```

## ⚠️ Disclaimer

**AGD-Sentinel provides conditional temporal projections based on assumed geotechnical degradation rates and boundary conditions.** Results should be interpreted as engineering support scenarios rather than deterministic forecasts of landslide occurrence.

## 📖 Citation

If you use AGD-Sentinel in academic work, please cite:

> Buenahora Ballesteros, C.A., 2026.
>
> **AGD-Sentinel v1.0: Physics-guided temporal slope-stability projection framework.**

If you refer to the associated study, please also cite:

> Buenahora Ballesteros CA, Yenes M, Rangel JJ, Martínez-Graña AM (2026) Temporal projection of slope stability through Accumulated Geotechnical Deterioration (AGD): an eight-year longitudinal study of the Cortinas landslide. Submitted to *Geotechnical and Geological Engineering*.

## 📄 License

This project is open-source and distributed under the **MIT License**.
