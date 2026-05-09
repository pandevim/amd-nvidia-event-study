# Phase 2b — Regime-Split Event Study (refines H1)

## Regime classification

| Event | Date | Regime |
|---|---|---|
| Pascal Architecture / P100 (GTC) | 2016-04-05 | Architecture |
| Volta Architecture / V100 (GTC) | 2017-05-10 | Architecture |
| Turing Architecture (SIGGRAPH) | 2018-08-13 | Architecture |
| Ampere Architecture / A100 | 2020-05-14 | AI/Datacenter |
| Hopper Architecture / H100 | 2022-03-22 | AI/Datacenter |
| Ada Lovelace Architecture | 2022-09-20 | Architecture |
| Hopper H200 Refresh | 2023-11-13 | AI/Datacenter |
| Blackwell B200 Architecture | 2024-03-18 | AI/Datacenter |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 | AI/Datacenter |
| Rubin Architecture Unveil (CES) | 2026-01-05 | AI/Datacenter |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 | AI/Datacenter |

**Classification rationale:** the **AI/Datacenter** regime captures launches where AMD has a direct competing accelerator (Instinct MI series) and where the launch explicitly targets AI/HPC datacenter customers — i.e., events where NVIDIA news should plausibly hurt AMD's competitive position. The **Architecture** regime captures broader architecture reveals or consumer-focused launches that often spark sector-wide GPU enthusiasm without directly threatening AMD's revenue line.

## AI/Datacenter  (N = 7)

Events:
- 2020-05-14  Ampere Architecture / A100
- 2022-03-22  Hopper Architecture / H100
- 2023-11-13  Hopper H200 Refresh
- 2024-03-18  Blackwell B200 Architecture
- 2025-03-18  Blackwell Ultra / GB300 (GTC)
- 2026-01-05  Rubin Architecture Unveil (CES)
- 2026-03-16  Vera Rubin / GTC 2026 Keynote

| Window | N | Mean CAR | Std | t-stat | p (one-sided, < 0) | Sign test p (< 0) | Verdict @ 5% |
|---|---:|---:|---:|---:|---:|---:|---|
| CAR[0,+1] | 7 | -1.49% | 3.96% | -0.99 | 0.179 | 0.500 | ✗ cannot reject H0 |
| CAR[0,+3] | 7 | -2.40% | 6.08% | -1.04 | 0.168 | 0.500 | ✗ cannot reject H0 |
| CAR[0,+5] | 7 | -2.51% | 7.87% | -0.84 | 0.215 | 0.227 | ✗ cannot reject H0 |
| CAR[0,+10] | 7 | -1.54% | 7.56% | -0.54 | 0.305 | 0.227 | ✗ cannot reject H0 |

## Architecture  (N = 4)

Events:
- 2016-04-05  Pascal Architecture / P100 (GTC)
- 2017-05-10  Volta Architecture / V100 (GTC)
- 2018-08-13  Turing Architecture (SIGGRAPH)
- 2022-09-20  Ada Lovelace Architecture

| Window | N | Mean CAR | Std | t-stat | p (one-sided, < 0) | Sign test p (< 0) | Verdict @ 5% |
|---|---:|---:|---:|---:|---:|---:|---|
| CAR[0,+1] | 4 | +1.88% | 2.91% | +1.29 | 0.857 | 0.938 | ✗ cannot reject H0 |
| CAR[0,+3] | 4 | +0.24% | 3.51% | +0.13 | 0.549 | 0.688 | ✗ cannot reject H0 |
| CAR[0,+5] | 4 | +2.52% | 5.25% | +0.96 | 0.796 | 0.938 | ✗ cannot reject H0 |
| CAR[0,+10] | 4 | +1.18% | 15.79% | +0.15 | 0.555 | 0.312 | ✗ cannot reject H0 |

## Cross-regime comparison (Welch t-test, AI/DC < Architecture)

If AI/DC events are systematically more negative than Architecture events, this is evidence that the regime split is meaningful (not just data dredging).

| Window | Mean(AI/DC) | Mean(Arch) | Δ | Welch t | p (one-sided AI<Arch) |
|---|---:|---:|---:|---:|---:|
| CAR[0,+1] | -1.49% | +1.88% | -3.37% | -1.61 | 0.072 |
| CAR[0,+3] | -2.40% | +0.24% | -2.64% | -0.91 | 0.193 |
| CAR[0,+5] | -2.51% | +2.52% | -5.03% | -1.27 | 0.119 |
| CAR[0,+10] | -1.54% | +1.18% | -2.72% | -0.32 | 0.382 |

> Note: with N=7 vs N=4 the cross-regime test has very low power. Treat directional evidence as suggestive, not conclusive.
