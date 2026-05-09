# Phase 4c — Chronos-T5-tiny Zero-Shot Forecast

Model: amazon/chronos-t5-tiny (~8M params, CPU). Context = 250 days, horizon = 20 days.
Forecast target: AMD daily log returns over [+1, +20] post each NVDA launch.
Naive baseline: zero (daily returns are roughly zero-mean).

## Per-event forecast quality

| Event | Date | h | MAE Chronos | MAE Zero | MASE (Chr/Zero) | 90% cover | Cum actual | Cum median | Cum 90% band |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Pascal Architecture / P100 (GTC) | 2016-04-05 | 20 | 5.44% | 5.47% | 1.00 | 5% | +26.6% | +4.0% | [-6.6, +17.6] ✗ |
| Volta Architecture / V100 (GTC) | 2017-05-10 | 20 | 2.80% | 2.92% | 0.96 | 35% | +17.9% | +9.1% | [-2.7, +20.2] ✓ |
| Turing Architecture (SIGGRAPH) | 2018-08-13 | 20 | 2.89% | 3.07% | 0.94 | 10% | +42.2% | +8.8% | [+0.1, +17.7] ✗ |
| Ampere Architecture / A100 | 2020-05-14 | 20 | 2.10% | 2.00% | 1.05 | 25% | -1.9% | +10.6% | [-2.0, +23.1] ✓ |
| Hopper Architecture / H100 | 2022-03-22 | 20 | 2.78% | 2.75% | 1.01 | 10% | -20.0% | +1.6% | [-7.5, +14.5] ✗ |
| Ada Lovelace Architecture | 2022-09-20 | 20 | 3.10% | 2.89% | 1.07 | 15% | -26.2% | +13.5% | [-0.3, +27.8] ✗ |
| Hopper H200 Refresh | 2023-11-13 | 20 | 1.81% | 1.85% | 0.98 | 25% | +16.4% | -0.0% | [-8.7, +10.9] ✗ |
| Blackwell B200 Architecture | 2024-03-18 | 20 | 1.98% | 1.96% | 1.01 | 15% | -15.4% | +4.4% | [-4.6, +14.1] ✗ |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 | 20 | 4.46% | 4.39% | 1.02 | 15% | -8.3% | +5.9% | [-2.8, +15.7] ✗ |
| Rubin Architecture Unveil (CES) | 2026-01-05 | 20 | 2.43% | 2.45% | 0.99 | 15% | +9.1% | +6.1% | [-2.5, +15.0] ✓ |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 | 20 | 2.55% | 2.68% | 0.95 | 20% | +26.0% | +4.7% | [-5.5, +15.8] ✗ |

## Aggregate

- Mean MASE (Chronos / zero baseline): **0.998**
  - Values < 1.0 mean Chronos beats the zero baseline; > 1.0 means it loses to it.
- Mean 90% coverage: **17%** (target = 90%; under-coverage means too-narrow bands)
- Cumulative-return point inside 90% band: **3/11** events

## Headline
- **Chronos is statistically tied with the zero baseline** — no meaningful skill on this task.
