# Phase 1 — Data Preparation Results

## Run notes
- core: 4112 rows, 2010-01-04 → 2026-05-08
- sector_etfs_hyperscalers: 4112 rows
- comparables: 4112 rows
- macro: 4264 rows
- options: 4111 rows
- sentiment: 3164 rows
- events: 15 rows
- calendar: 4112 business days anchored to AMD PX_LAST_ADJ
- log returns computed for: AMD, NVDA, INTC, SOX, SPX, SOXX
- macro VIX: NaN before ffill=0, after (limit=3)=0
- macro MOVE: NaN before ffill=82, after (limit=3)=79
- macro 10Y Yield: NaN before ffill=0, after (limit=3)=0
- macro USD Index: NaN before ffill=9, after (limit=3)=6
- product launches: 11 (used for H1/H2)
- dropped 1 rows missing AMD/NVDA/SOX returns
- wrote analysis_panel.parquet: 4111 rows × 24 cols

## Summary statistics

| Metric | Value |
|---|---|
| panel_rows | 4111 |
| panel_cols | 24 |
| date_min | 2010-01-05 |
| date_max | 2026-05-08 |
| AMD_ret_mean_bp | 9.3617 |
| AMD_ret_std_pct | 3.5236 |
| NVDA_ret_mean_bp | 15.1547 |
| NVDA_ret_std_pct | 2.8500 |
| AMD_NVDA_corr | 0.5662 |
| AMD_SOX_corr | 0.6495 |
| SOX_SOXX_corr | 0.9974 |
| n_launches_in_panel | 11 |

## Sanity checks
- AMD–NVDA daily return correlation: **0.566** (audit/PortfoliosLab reported ~0.54–0.70 — this is in range)
- SOX vs SOXX return correlation: **0.9974** (expected ~0.99 per audit; confirms SOXX is a valid benchmark substitute if needed)
- Product launches present in panel: **11/11** (gap = launches that fell on non-trading days; check)
