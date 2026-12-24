# AMD–NVIDIA Event Study

How does AMD's stock react when NVIDIA launches a new product? This project tests that across 11 NVIDIA launches from 2016 to 2026, using Bloomberg data. It was my final project for FE 511 (Introduction to Bloomberg, LSEG and Capital IQ) at Stevens Institute of Technology, May 2026.

**Report:** [report.pdf](report.pdf) (9 pages)

## Findings

- **Short term (H1):** there is no uniform dip in AMD after every NVIDIA launch (pooled p = 0.19 to 0.43 across four windows). Split by launch type, AMD's mean abnormal return is −1.5% to −2.5% after AI/datacenter launches (N = 7) and +0.2% to +2.5% after broader architecture launches (N = 4).
- **Long term (H2):** AMD does not catch up to NVIDIA. Over 6 months it tracks the semiconductor index (correlation 0.79 with SOX vs 0.64 with NVDA), and by 12 months the AMD–NVIDIA link has decayed to R² = 0.03.
- **Lead–lag:** Granger causality, VAR impulse response, a 2-state hidden Markov model, Chronos (8M), a 65-parameter S4 state-space model and TimesFM (500M) all agree that NVIDIA's daily returns carry no usable signal for predicting AMD's.

## Layout

| Path | What it is |
| --- | --- |
| `scripts/phase1_data_prep.py` | Cleans the Bloomberg exports into one analysis panel |
| `scripts/phase2_event_study.py`, `phase2b_regime_split.py` | Market-model event study (abnormal returns, t-tests), split by launch type |
| `scripts/phase3_catchup.py` | Long-horizon catch-up regressions (robust OLS) |
| `scripts/phase4a_granger_var.py` | Granger causality and VAR impulse response |
| `scripts/phase4b_hmm_regime.py` | 2-state hidden Markov regime model |
| `scripts/phase4c_chronos.py`, `phase4d_ssm.py`, `colab/` | Chronos, custom S4 SSM and TimesFM forecasts |
| `scripts/phase5_visualizations.py` | Figures in `figures/` |
| `data/clean/*.md`, `data/clean/*.csv` | Results notes and result tables for each phase |
| `bloomberg_data_collection_walkthrough.md` | How the data was pulled from the Bloomberg Terminal |
| `report.tex`, `final_report.tex` | LaTeX sources of the report |

## Data

The raw Bloomberg exports (prices, fundamentals, options, macro, news sentiment) and the Terminal screenshots are not in this repo, because Bloomberg's terms don't allow sharing them publicly. They are in a [Google Drive folder](https://drive.google.com/drive/folders/1BXGI00S8Y0SmsZJMnfEPJOTi6PlvXNZU), which needs a sign-in and an access request. Unzip them into the repo root, then run the scripts in order from `phase1` to `phase5`.
