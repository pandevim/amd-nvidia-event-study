# Phase 3 — Long-Term Catch-Up Regression (tests H2)

Events: **11** product launches × 3 horizons.

## Cumulative log returns by event and horizon

| Event | Date | H | h_actual | r_AMD | r_NVDA | r_SOX | Truncated? |
|---|---|---|---:|---:|---:|---:|---|
| Pascal Architecture / P100 (GTC) | 2016-04-05 | 3M | 63 | +58.6% | +28.4% | +0.2% |  |
| Pascal Architecture / P100 (GTC) | 2016-04-05 | 6M | 126 | +92.4% | +65.4% | +21.2% |  |
| Pascal Architecture / P100 (GTC) | 2016-04-05 | 12M | 252 | +163.5% | +104.4% | +39.9% |  |
| Volta Architecture / V100 (GTC) | 2017-05-10 | 3M | 63 | +17.3% | +35.1% | +4.8% |  |
| Volta Architecture / V100 (GTC) | 2017-05-10 | 6M | 126 | +11.0% | +56.0% | +23.7% |  |
| Volta Architecture / V100 (GTC) | 2017-05-10 | 12M | 252 | +11.7% | +76.6% | +27.0% |  |
| Turing Architecture (SIGGRAPH) | 2018-08-13 | 3M | 63 | +6.4% | -21.9% | -9.9% |  |
| Turing Architecture (SIGGRAPH) | 2018-08-13 | 6M | 126 | +14.7% | -51.4% | -1.2% |  |
| Turing Architecture (SIGGRAPH) | 2018-08-13 | 12M | 252 | +42.7% | -53.1% | +6.1% |  |
| Ampere Architecture / A100 | 2020-05-14 | 3M | 63 | +40.6% | +35.5% | +23.6% |  |
| Ampere Architecture / A100 | 2020-05-14 | 6M | 126 | +40.0% | +51.4% | +36.7% |  |
| Ampere Architecture / A100 | 2020-05-14 | 12M | 252 | +31.4% | +57.4% | +53.9% |  |
| Hopper Architecture / H100 | 2022-03-22 | 3M | 63 | -31.5% | -48.3% | -27.4% |  |
| Hopper Architecture / H100 | 2022-03-22 | 6M | 126 | -43.2% | -69.3% | -31.5% |  |
| Hopper Architecture / H100 | 2022-03-22 | 12M | 252 | -13.5% | +2.6% | -8.2% |  |
| Ada Lovelace Architecture | 2022-09-20 | 3M | 63 | -15.3% | +21.0% | +2.3% |  |
| Ada Lovelace Architecture | 2022-09-20 | 6M | 126 | +26.0% | +69.8% | +19.7% |  |
| Ada Lovelace Architecture | 2022-09-20 | 12M | 252 | +24.5% | +113.6% | +27.4% |  |
| Hopper H200 Refresh | 2023-11-13 | 3M | 63 | +42.5% | +41.9% | +25.0% |  |
| Hopper H200 Refresh | 2023-11-13 | 6M | 126 | +31.3% | +66.6% | +35.0% |  |
| Hopper H200 Refresh | 2023-11-13 | 12M | 252 | +17.6% | +110.2% | +34.2% |  |
| Blackwell B200 Architecture | 2024-03-18 | 3M | 63 | -18.5% | +39.3% | +17.9% |  |
| Blackwell B200 Architecture | 2024-03-18 | 6M | 126 | -23.4% | +26.8% | +3.2% |  |
| Blackwell B200 Architecture | 2024-03-18 | 12M | 252 | -57.6% | +29.3% | -3.3% |  |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 | 3M | 63 | +20.5% | +22.2% | +13.0% |  |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 | 6M | 126 | +43.0% | +38.9% | +27.8% |  |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 | 12M | 252 | +68.5% | +43.6% | +53.9% |  |
| Rubin Architecture Unveil (CES) | 2026-01-05 | 3M | 63 | +0.2% | -5.5% | +7.2% |  |
| Rubin Architecture Unveil (CES) | 2026-01-05 | 6M | 86 | +72.2% | +13.5% | +45.8% | yes |
| Rubin Architecture Unveil (CES) | 2026-01-05 | 12M | 86 | +72.2% | +13.5% | +45.8% | yes |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 | 3M | 38 | +84.0% | +16.1% | +41.2% | yes |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 | 6M | 38 | +84.0% | +16.1% | +41.2% | yes |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 | 12M | 38 | +84.0% | +16.1% | +41.2% | yes |

## OLS:  r_AMD = α + β·r_NVDA + γ·r_SOX  (HC3 robust SEs)

| Horizon | N | β (NVDA) | SE | t | p | γ (SOX) | SE | t | p | α | R² | Adj R² |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3M | 11 | -0.091 | 0.767 | -0.12 | 0.908 | +1.402 | 1.450 | +0.97 | 0.362 | +7.50% | 0.468 | 0.334 |
| 6M | 11 | -0.129 | 0.301 | -0.43 | 0.678 | +1.665 | 0.486 | +3.43 | 0.009 | +1.41% | 0.641 | 0.552 |
| 12M | 11 | -0.112 | 0.373 | -0.30 | 0.772 | +1.775 | 0.643 | +2.76 | 0.025 | -5.61% | 0.411 | 0.264 |

## Bivariate (for the report scatter plot):  r_AMD = α + β·r_NVDA

| Horizon | N | β (NVDA) | SE | t | p | α | R² |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3M | 11 | +0.560 | 0.342 | +1.64 | 0.136 | +10.29% | 0.206 |
| 6M | 11 | +0.417 | 0.340 | +1.23 | 0.251 | +20.86% | 0.218 |
| 12M | 11 | +0.185 | 0.392 | +0.47 | 0.649 | +31.81% | 0.028 |

## Truncation note
5 event×horizon cells truncated (panel ends 2026-05-08):
- 2026-01-05  Rubin Architecture Unveil (CES)  (6M: used 86 of 126 days)
- 2026-01-05  Rubin Architecture Unveil (CES)  (12M: used 86 of 252 days)
- 2026-03-16  Vera Rubin / GTC 2026 Keynote  (3M: used 38 of 63 days)
- 2026-03-16  Vera Rubin / GTC 2026 Keynote  (6M: used 38 of 126 days)
- 2026-03-16  Vera Rubin / GTC 2026 Keynote  (12M: used 38 of 252 days)

## Headline
- **12M multivariate**: β_NVDA = **-0.112** (p = 0.772), R² = 0.41 → H2 ✗ contradicted.
- **12M bivariate** (NVDA only): β = **+0.185** (p = 0.649), R² = 0.03.
