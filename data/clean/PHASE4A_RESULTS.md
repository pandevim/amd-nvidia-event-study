# Phase 4a — Granger Causality + VAR / IRF

Sample: 4111 business days, 2010-01-05 → 2026-05-08.

## Stationarity (ADF, returns are expected to be stationary)
| Series | ADF stat | p |
|---|---:|---:|
| ret_AMD | -37.30 | 0.0000 |
| ret_NVDA | -21.20 | 0.0000 |
| ret_SOX | -13.48 | 0.0000 |

## Granger causality: does NVDA Granger-cause AMD?
Null H0: NVDA does NOT Granger-cause AMD. Reject for small p.

| Lag (days) | F-stat | p (F-test) | Verdict @ 5% |
|---:|---:|---:|---|
| 1 | 0.09 | 0.7609 | ✗ no Granger causality |
| 5 | 0.09 | 0.9944 | ✗ no Granger causality |
| 20 | 0.50 | 0.9694 | ✗ no Granger causality |

## Granger causality (reverse): does AMD Granger-cause NVDA?
Useful for asymmetry: H2's 'AMD follows NVDA' implies NVDA→AMD should be stronger.

| Lag (days) | F-stat | p (F-test) | Verdict @ 5% |
|---:|---:|---:|---|
| 1 | 0.40 | 0.5278 | ✗ no Granger causality |
| 5 | 0.82 | 0.5366 | ✗ no Granger causality |
| 20 | 0.80 | 0.7148 | ✗ no Granger causality |

## VAR on [r_AMD, r_NVDA, r_SOX]
Lag selection (lower = better):
- AIC optimum: **2**
- BIC optimum: **0**
- HQIC optimum: **1**
- **Using p = 2 (AIC)**

## Cumulative IRF: AMD response to a +1σ NVDA shock
(orthogonalized via Cholesky; ordering [AMD, NVDA, SOX]; 95% MC bootstrap CIs, 500 reps)

| Day | AMD cum. response (%) | 95% CI lower | 95% CI upper |
|---:|---:|---:|---:|
| 0 | +0.000 | +0.000 | +0.000 |
| 1 | +0.024 | -0.081 | +0.135 |
| 2 | +0.008 | -0.204 | +0.227 |
| 3 | +0.006 | -0.219 | +0.241 |
| 5 | +0.006 | -0.233 | +0.253 |
| 10 | +0.006 | -0.234 | +0.254 |
| 15 | +0.006 | -0.234 | +0.254 |
| 20 | +0.006 | -0.234 | +0.254 |

## Headline
- Day-1 cumulative AMD response to +1σ NVDA shock: **+0.02%** (95% CI [-0.08, +0.14]) — not significant.
- Day-5 cumulative: **+0.01%** (95% CI [-0.23, +0.25]) — not significant.
- Day-20 cumulative: **+0.01%** (95% CI [-0.23, +0.25]).

Interpretation note: AMD listed first in the Cholesky ordering, so the day-0 NVDA→AMD response is constrained to zero (any contemporaneous co-movement is attributed to AMD). Day-1 onward captures the *lagged* spillover only.
