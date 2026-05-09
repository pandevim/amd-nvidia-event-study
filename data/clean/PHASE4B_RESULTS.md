# Phase 4b — HMM Regime Detection on AMD–NVDA Spread

Sample: 4111 business days. Spread = r_AMD − r_NVDA (positive = AMD outperforming).

## N = 2 states

| State | Mean spread (% / day) | Vol (% / day) | Frequency |
|---:|---:|---:|---:|
| NVDA-leading (s0) | -0.110 | 1.918 | 90.6% |
| AMD-leading (s1) | +0.208 | 6.110 | 9.4% |

Transition matrix (rows = from, cols = to):

| from \ to | NVDA-leading | AMD-leading |
|---|---|---|
| NVDA-leading | 0.919 | 0.081 |
| AMD-leading | 0.412 | 0.588 |

Expected duration in each state (1/(1-self-transition)):
- NVDA-leading: 12.3 days
- AMD-leading: 2.4 days

## N = 3 states

| State | Mean spread (% / day) | Vol (% / day) | Frequency |
|---:|---:|---:|---:|
| NVDA-leading (s0) | -0.210 | 1.634 | 47.1% |
| Mid (s1) | +0.062 | 6.441 | 9.4% |
| AMD-leading (s2) | +0.122 | 2.564 | 43.6% |

Transition matrix (rows = from, cols = to):

| from \ to | NVDA-leading | Mid | AMD-leading |
|---|---|---|---|
| NVDA-leading | 0.319 | 0.078 | 0.603 |
| Mid | 0.071 | 0.673 | 0.256 |
| AMD-leading | 0.986 | 0.010 | 0.005 |

Expected duration in each state (1/(1-self-transition)):
- NVDA-leading: 1.5 days
- Mid: 3.1 days
- AMD-leading: 1.0 days

## Event-window dominant state (N=2 HMM)
Window = [0, +10] trading days, same as Phase 2.
State 0 = NVDA-leading (AMD pressure); State 1 = AMD-leading.
If Phase 2b's hand-coded regime split is real, AI/Datacenter events should sit more often in State 0 than Architecture events.

| Event | Date | Hand-coded regime | Days State-0 (NVDA-lead) | Days State-1 (AMD-lead) | Dominant |
|---|---|---|---:|---:|---|
| Pascal Architecture / P100 (GTC) | 2016-04-05 | Architecture | 11 | 0 | NVDA-leading |
| Volta Architecture / V100 (GTC) | 2017-05-10 | Architecture | 8 | 3 | NVDA-leading |
| Turing Architecture (SIGGRAPH) | 2018-08-13 | Architecture | 7 | 4 | NVDA-leading |
| Ampere Architecture / A100 | 2020-05-14 | AI/Datacenter | 10 | 1 | NVDA-leading |
| Hopper Architecture / H100 | 2022-03-22 | AI/Datacenter | 10 | 1 | NVDA-leading |
| Ada Lovelace Architecture | 2022-09-20 | Architecture | 11 | 0 | NVDA-leading |
| Hopper H200 Refresh | 2023-11-13 | AI/Datacenter | 11 | 0 | NVDA-leading |
| Blackwell B200 Architecture | 2024-03-18 | AI/Datacenter | 11 | 0 | NVDA-leading |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 | AI/Datacenter | 11 | 0 | NVDA-leading |
| Rubin Architecture Unveil (CES) | 2026-01-05 | AI/Datacenter | 11 | 0 | NVDA-leading |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 | AI/Datacenter | 11 | 0 | NVDA-leading |

## Cross-tab: hand-coded regime vs HMM dominant state

| Hand-coded regime | NVDA-leading dominant | AMD-leading dominant |
|---|---:|---:|
| AI/Datacenter | 7 | 0 |
| Architecture | 4 | 0 |

## Headline
- Mean event-window days in NVDA-leading state, AI/DC: **10.7** / 11
- Mean event-window days in NVDA-leading state, Architecture: **9.2** / 11
- Higher number → more days where AMD lagged NVDA. If AI/DC > Architecture, the HMM corroborates the hand-coded regime split.
