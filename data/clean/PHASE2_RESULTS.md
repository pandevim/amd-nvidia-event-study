# Phase 2 — Short-Term Event Study Results (tests H1)

Events used: **11** of 11 product launches.
Estimation window: 250 trading days, ending 30 days before event.

## Per-event CARs

| Event | Date | β | R² | AR_0 | CAR[0,+1] | CAR[0,+3] | CAR[0,+5] | CAR[0,+10] |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Pascal Architecture / P100 (GTC) | 2016-04-05 | 1.00 | 0.18 | -1.78% | -1.23% | -2.12% | +0.89% | -4.86% |
| Volta Architecture / V100 (GTC) | 2017-05-10 | 1.69 | 0.20 | +1.93% | +3.56% | +2.96% | +5.34% | -6.52% |
| Turing Architecture (SIGGRAPH) | 2018-08-13 | 1.22 | 0.36 | +3.31% | +5.04% | +3.51% | +7.90% | +24.75% |
| Ampere Architecture / A100 | 2020-05-14 | 1.00 | 0.60 | +1.44% | +2.92% | +0.61% | -2.07% | -7.85% |
| Hopper Architecture / H100 | 2022-03-22 | 1.10 | 0.60 | -1.79% | +0.17% | -0.34% | -0.65% | -3.89% |
| Ada Lovelace Architecture | 2022-09-20 | 1.32 | 0.76 | -0.06% | +0.16% | -3.41% | -4.05% | -8.64% |
| Hopper H200 Refresh | 2023-11-13 | 1.26 | 0.69 | -0.29% | -2.16% | -3.50% | -4.81% | -1.45% |
| Blackwell B200 Architecture | 2024-03-18 | 1.29 | 0.61 | -0.32% | -4.16% | -10.86% | -10.92% | -11.28% |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 | 0.96 | 0.56 | +0.74% | +2.60% | +4.83% | +10.67% | +8.85% |
| Rubin Architecture Unveil (CES) | 2026-01-05 | 1.08 | 0.56 | -2.30% | -8.40% | -10.09% | -12.19% | -3.21% |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 | 1.11 | 0.55 | -0.59% | -1.38% | +2.55% | +2.41% | +8.08% |

## Hypothesis test on mean CAR (H1: mean CAR < 0)

| Window | N | Mean CAR | Std | t-stat | p (two-sided) | p (one-sided, < 0) | Sign test p (< 0) | Verdict @ 5% |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [0,+1] | 11 | -0.26% | 3.85% | -0.23 | 0.826 | 0.413 | 0.726 | ✗ cannot reject H0 |
| [0,+3] | 11 | -1.44% | 5.26% | -0.91 | 0.385 | 0.193 | 0.500 | ✗ cannot reject H0 |
| [0,+5] | 11 | -0.68% | 7.20% | -0.31 | 0.760 | 0.380 | 0.500 | ✗ cannot reject H0 |
| [0,+10] | 11 | -0.55% | 10.54% | -0.17 | 0.867 | 0.433 | 0.113 | ✗ cannot reject H0 |

## Bonferroni adjustment
Four overlapping windows tested → Bonferroni-adjusted α = 0.05/4 = **0.0125**. Apply this threshold when reporting the verdict for the most-significant window.

## Sanity checks
- All 11/11 launches passed the 250d+30d pre-event history requirement.
- Average market-model β (AMD on SOX): **1.18** (plausible range 1.0–1.8; AMD historically high-beta).
- Average estimation-window R²: **0.52** (higher = SOX explains more of AMD daily variation).
