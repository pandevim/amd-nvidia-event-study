# Phase 4d — Tiny SSM (S4-style) Forecast

Architecture: 1-layer linear-recurrent SSM (diagonal A, learned B, C, head). Hidden = 16. Context = 250 days, horizon = 20.
Train/val/test split: 70/15/15 chronological, no shuffling. Same return-forecast task as Phase 4c so MASE numbers are comparable.

## Results

| Model | Params | Test MAE | Zero MAE | MASE | RMSE | Test windows |
|---|---:|---:|---:|---:|---:|---:|
| SSM_AMD | 65 | 2.574% | 2.572% | 1.001 | 3.756% | 349 |
| SSM_AMD_NVDA | 81 | 2.575% | 2.572% | 1.001 | 3.758% | 349 |

## Headline
- SSM_AMD       MASE: **1.0006**
- SSM_AMD_NVDA  MASE: **1.0010**
- Adding NVDA as input changes MASE by **+0.0004** (NVDA neutral).
- Both models are at-or-near the zero baseline. Consistent with Phase 4a (no Granger causality NVDA→AMD) and Phase 4c (Chronos = zero baseline). The lead-lag relationship is genuinely absent.
