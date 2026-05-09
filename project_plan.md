# Final Project Plan: AMD–NVIDIA Event-Driven Stock Relationship

**Course:** FE511-B (Introduction to Bloomberg, LSEG, and Capital IQ)  
**Student:** Aniruddha Pandey  

---

## 1. Hypothesis

**Formal statement:**

> *When NVIDIA announces a major new product or technological advancement, AMD's stock experiences a short-term negative price reaction (3–10 trading days) due to perceived competitive disadvantage. However, over a longer horizon (6–12 months), AMD's stock performance "catches up" and positively co-moves with NVIDIA's growth as the overall market for the new technology expands.*

**Two testable sub-hypotheses:**

- **H1 (Short-term dip):** In the [0, +5] trading-day event window around major NVIDIA product launches, AMD's abnormal return (return minus SOX benchmark return) is negative and statistically significant.
- **H2 (Long-term catch-up):** In the [0, +252] trading-day window after the same events, AMD's cumulative return is positively correlated with NVIDIA's, with regression slope > 0 and statistically significant R².

---

## 2. Literature Review — Prior Work on AMD vs NVDA

Four publicly available analyses cover the AMD–NVDA relationship. None tests the specific event-driven dip/catch-up hypothesis above, which is the gap this project fills.

### 2.1 Seeking Alpha — "Nvidia Vs. Advanced Micro Devices: Determining The True AI Alpha-OLS Model" (Dec 2025)
URL: https://seekingalpha.com/article/4853192-nvidia-vs-advanced-micro-devices-determining-the-true-ai-alpha-ols-model

- **Method:** Parallel OLS regression on monthly returns vs. the SOX semiconductor index and 10Y Treasury yield as macro factor.
- **Findings:** NVDA reportedly delivered roughly twice the annualized alpha of AMD; NVDA had higher R² and lower sensitivity to sector and macro headwinds; AMD presented as a higher-volatility, value-rerating play at a P/S near 10.75x.
- **What I'll do differently:** Use *daily* returns and a wider macro factor set (full Treasury curve, VIX, DXY, oil), and add an event-study layer on top of the static factor model.

### 2.2 InsiderFinance Wire — "NVDA vs AMD Stock: A Correlation Analysis" by Niko_Analysis (Jul 2024)
URL: https://wire.insiderfinance.io/nvda-vs-amd-stock-a-correlation-analysis-491434e1de70

- **Method:** Five years of daily closing prices (~1,260 observations); Pearson correlation on daily percentage changes.
- **Findings:** Strong positive daily-return correlation between AMD and NVDA.
- **What I'll do differently:** Decompose the correlation by regime (around vs. away from NVDA product launches) to test whether the relationship breaks down in event windows — a question the static correlation cannot answer.

### 2.3 PortfoliosLab — Stock Comparison Pages (NVDA vs AMD)
URL: https://portfolioslab.com/tools/stock-comparison/NVDA/AMD

- **Reported metrics:** Correlation ranges from ~0.54 (all-time) to ~0.70 (5-year). 10-year annualized returns: NVDA ~72.5% vs AMD ~57.7%. NVDA has lower realized volatility (~10% vs ~19%) and shallower max drawdown (-89.7% vs -96.6%).
- **What I'll do differently:** Use these as baseline summary statistics in the report's introduction, then test whether the correlation widens *during* and narrows *after* NVIDIA product cycles.

### 2.4 GitHub — LastAncientOne/AMD-vs-NVDA (Master Analyst Program project)
URL: https://github.com/LastAncientOne/AMD-vs-NVDA

- **Method:** Yahoo Finance data; Linear Regression, Monthly Data analysis, Ratio Analysis, Risk Analysis, Forecast Plot, all in Python (Jupyter), R, and Excel. Compared against SPX. Includes a Balanced Scorecard and Investment Process Mapping.
- **Files of interest:** `Linear_Regression.ipynb`, `Risk_Analysis.ipynb`, `Ratio_Analysis.ipynb`, `Forecast_Plot.R`, `Financial_Ratio_Analysis.xlsx`. Useful as a structural template for the report layout.
- **What I'll do differently:** Use Bloomberg as the primary data source (rubric requirement), benchmark against SOX (semi index) rather than only SPX, and add the event-study methodology that the repo lacks.

### 2.5 Where this project sits
The four prior analyses establish that AMD and NVDA are *positively correlated* and that NVDA delivers *higher risk-adjusted returns over long horizons*. None of them isolates the **causal asymmetric reaction** of AMD's price to NVDA's product launches. That is the contribution this project makes.

---

## 3. Rubric Alignment Checklist

- [x] **Formulate a hypothesis** → Section 1 *(H1 short-term dip + H2 long-term catch-up specified)*
- [x] **Identify data sources & document Bloomberg procedures** → Sections 4 and 5 *(BDH/BDP/BDS workflow, FLDS verification, screenshot list, fallback path in §4.13 all documented)*
- [ ] **Analyze data to test hypothesis** → Section 6 *(methodology specified; execution pending May 9–10)*
- [ ] **Use linear regression / time series / ML** → Section 6 *(all three planned: market-model regression, OLS catch-up, optional VAR/Granger/SSM extension — execution pending)*
- [ ] **Summarize findings with tables, graphs, charts** → Section 7 *(9 visualizations specified; production pending after analysis)*
- [x] **Use Bloomberg or WRDS as primary source** → Section 4 *(Bloomberg Excel Add-In primary; yfinance documented as fallback per §4.13 for fields the Add-In failed to materialize; raw Bloomberg files preserved as evidence)*
- [ ] **3–5 page report** → Section 8 *(structure outlined; drafting May 10)*

---

## 4. Data Collection Plan (Bloomberg, today)

> **Critical reminder:** Pull formulas, then `Ctrl+A → Ctrl+C → Paste Special → Values` immediately. Save `.xlsx` AND `.csv`. Also take screenshots from the Bloomberg terminal alongsize for the final report proof.

### 4.1 Primary tool: Bloomberg Excel Add-In (BDH / BDP / BDS)

I have access to the Bloomberg Excel Add-In on the terminal machine, which is **dramatically faster than exporting from `HP <GO>` ticker by ticker**. Plan is to drive ~90% of the extraction through the Add-In:

- **`BDH`** (Bloomberg Data History) — daily/weekly/monthly time series for any ticker × any field × any date range. Used for the bulk of price, volume, market-cap, fundamental, and macro pulls.
- **`BDP`** (Bloomberg Data Point) — current single-point values. Used for sanity checks (current shares outstanding, sector classification).
- **`BDS`** (Bloomberg Data Set) — bulk reference data (e.g., earnings dates, dividend history, index members).

**Generic formula skeleton** I will use:

```excel
=BDH("AMD US Equity", "PX_LAST", "01/01/2010", "05/08/2026")
=BDH("AMD US Equity", "CUR_MKT_CAP", "01/01/2010", "05/08/2026")
=BDH("AMD US Equity", "BEST_TARGET_PRICE", "01/01/2010", "05/08/2026", "BEST_FPERIOD_OVERRIDE=1BF")
=BDS("NVDA US Equity", "ERN_ANN_DT_TIME_HIST_WITH_EPS")
```

Workflow today:

1. Build one master "ticker × field" matrix in a single workbook so that `BDH` calls fan out automatically (use one row per ticker, one column per field, drag-fill).
2. After every block runs, immediately `Paste Special → Values` to detach from the Add-In. Otherwise the file is empty when opened off-terminal.
3. Verify each field name with `FLDS <GO>` *before* spending time on the Add-In — wrong field names return blanks silently.
4. Cross-check a handful of pulls against `HP <GO>` output for sanity.

### 4.1.1 Bloomberg-native function screenshots

In addition to the Excel Add-In pulls, I will run the following functions directly on the terminal for AMD and NVDA today and save a screenshot of each. These produce ready-made Bloomberg charts and reference outputs that can drop straight into the final report — no Python work needed — and provide visible methodology evidence that the analysis was actually run on a Bloomberg terminal.

- `DES <GO>` — Security Description (company overview, basic stats)
- `CCB <GO>` — Company Classification Browser (revenue breakdown by segment)
- `SPLC <GO>` — Supply Chain Analysis (suppliers and customers, with overlap between AMD and NVDA — both buy from TSMC and SK Hynix, both sell to hyperscalers)
- `EM <GO>` — Earnings Model (consensus revenue and EPS projections, quarterly)
- `TRA <GO>` — Total Return Analysis (cumulative return chart with dividend reinvestment, AMD vs NVDA vs SPX vs SOX, 2010–2026)
- `WACC <GO>` — Weighted Average Cost of Capital (capital structure comparison)
- `GF <GO>` — Graph Fundamentals (multi-security overlay of Revenue, EPS, FCF, R&D for AMD/NVDA/SOX/SPX)

Each screenshot will be labeled with the ticker and function name and stored alongside the workbook screenshots in the methodology folder.

### 4.2 Core time series (essential)

| Ticker | Bloomberg Code | Role |
|---|---|---|
| AMD | `AMD US Equity` | Target |
| NVIDIA | `NVDA US Equity` | Catalyst |
| Intel | `INTC US Equity` | Competitor control |
| PHLX Semi Index | `SOX Index` | Sector benchmark |
| S&P 500 | `SPX Index` | Market benchmark |

**Fields:** `PX_LAST`, `PX_VOLUME`, `CUR_MKT_CAP`, `EQY_SH_OUT`
**Range:** 2010-01-01 → 2026-05-08 (daily)

### 4.3 Comparables & supply chain (for ML covariates)

Pull `PX_LAST` and `PX_VOLUME` daily, same date range:

- `TSM US Equity` — TSMC (foundry for both AMD and NVDA)
- `ASML US Equity` — lithography monopoly
- `MU US Equity` — Micron (HBM memory)
- `AVGO US Equity` — Broadcom (custom AI silicon)
- `QCOM US Equity` — Qualcomm
- `MRVL US Equity` — Marvell
- `ARM US Equity` — ARM Holdings (post-2023)

### 4.4 Sector & factor ETFs

- `SOXX US Equity`, `SMH US Equity` — semi ETFs
- `QQQ US Equity` — Nasdaq-100
- `XLK US Equity` — tech sector
- `IWM US Equity` — small caps (risk-on proxy)

### 4.5 Hyperscaler / GPU customers (demand-side signal)

- `MSFT US Equity`, `GOOGL US Equity`, `META US Equity`, `AMZN US Equity`
- `ORCL US Equity`, `CRM US Equity`

### 4.6 Macro & cross-asset

- `USGG2YR Index`, `USGG5YR Index`, `USGG10YR Index`, `USGG30YR Index` — full Treasury curve
- `USGGT10Y Index` — 10Y TIPS / real rate
- `VIX Index` — equity volatility
- `MOVE Index` — Treasury volatility
- `DXY Curncy` — dollar index
- `CL1 Comdty` — WTI oil
- `GC1 Comdty` — gold
- `XBT Curncy` — Bitcoin (risk-on proxy)

### 4.7 Options & sentiment (AMD and NVDA)

Verify exact field names with `FLDS <GO>` first:

- 1M / 3M / 6M implied vol (calls and puts, ATM)
- `PUT_CALL_VOLUME_RATIO_CUR_DAY` historical
- `VOLATILITY_30D` realized vol
- `SHORT_INT_RATIO`, short % of float

### 4.8 Fundamentals (quarterly, 10+ years)

Pull as quarterly time series — *not* current snapshots:

- `SALES_REV_TURN` — quarterly revenue
- `IS_OPER_INC` — operating income
- `IS_EPS` and `BEST_EPS` — actual vs estimate (the surprise is signal)
- `IS_RD_EXPEND` — R&D
- `BS_CASH_NEAR_CASH_ITEM` — cash position
- `GROSS_MARGIN`, `OPER_MARGIN`
- `BEST_PE_NXT_YR`, `BEST_PX_SALES_RATIO` — forward valuation (point-in-time)
- `BEST_TARGET_PRICE` — historical 12M consensus target
- `EARN_ANN_DT_TIME_HIST_WITH_EPS` — earnings dates with actual & estimate

> **Point-in-time warning:** Most ratio fields like `PE_RATIO` show *current* TTM values, not historical. For historical ratios, pull components (price, EPS, revenue) separately and compute yourself.

### 4.9 Bloomberg-exclusive sentiment

- `NEWS_HEAT_READ_DMAX` — Bloomberg news heat score
- `NEWS_SENTIMENT_DAILY_AVG` — daily aggregate sentiment
- `TWITTER_SENTIMENT_DAILY_AVG` — if available

### 4.10 Intraday data (only if time permits, for event-day precision)

5-minute or 30-minute bars for AMD and NVDA on event dates only:

- Function: `GIP <GO>` or Excel formula `BDIB`
- Example: `=BDH("AMD US Equity", "PX_LAST", "3/18/2024 09:30:00", "3/19/2024 16:00:00", "BarTp=T", "BarSz=5")`
- Verify exact syntax in `XLTP <GO>` first

### 4.11 Event dates (NVIDIA product launches)

Pulled from `EVT <GO>` and `CN <GO>` for `NVDA US Equity`. Final list in `data/clean/event_dates_nvda.csv` (15 events: 11 product launches + 4 earnings):

| Architecture / Product | Confirmed Date |
|---|---|
| Pascal / P100 (GTC) | 2016-04-05 |
| Volta / V100 (GTC) | 2017-05-10 |
| Turing (SIGGRAPH) | 2018-08-13 |
| Ampere / A100 | 2020-05-14 |
| Hopper / H100 | 2022-03-22 |
| Ada Lovelace | 2022-09-20 |
| Hopper H200 Refresh | 2023-11-13 |
| Blackwell B200 | 2024-03-18 |
| Blackwell Ultra / GB300 (GTC) | 2025-03-18 |
| Rubin Architecture Unveil (CES) | 2026-01-05 |
| Vera Rubin / GTC 2026 Keynote | 2026-03-16 |

Plus 4 NVDA quarterly earnings dates (Q1–Q4 FY26) as secondary event set. Note: the Ampere RTX 30 consumer launch (Sept 2020) was deliberately not added — the May 2020 A100 datacenter launch is the more relevant catalyst for AMD competitive pressure.

### 4.12 Cross-check sources (per rubric — supportive only)

- Yahoo Finance for AMD/NVDA daily prices — used to spot-check Bloomberg pulls and as a documented fallback for fields the Bloomberg Add-In failed to materialize (see §4.13)
- PortfoliosLab summary stats — used in Section 2 of report as published reference points

### 4.13 Bloomberg pull failures and yfinance fallback (post-extraction, May 9)

After leaving the terminal, an audit (`data_audit_report.md`) found that several BDH formula blocks did not Paste-Special'd in time and lost their values when the Add-In disconnected. Specifically:

- `core_prices_2010_2026.csv` retained only `EQY_SH_OUT` for AMD/NVDA/INTC; all PX_LAST, PX_VOLUME, MKT_CAP and the SOX/SPX benchmark series were blank.
- `comparables_prices.csv` retained only PX_VOLUME for the seven comparables.
- `sector_etfs_hyperscalers.csv` lost the entire hyperscaler sheet.
- `macro_crossasset.csv` had a corrupted VIX column (Mar 16, 2020 reading was ~24 instead of the actual 82.69 — verified against three dates after the fix).
- `options_impliedvol.csv` had the AMD 1M ATM IV column corrupted by Excel's date-serial coercion (4,009 cells), all-NaN `Short % of Float`, and a stray separator column.
- `macro_crossasset.csv` also had 810 orphaned NaN-date rows from misaligned Bitcoin extraction, plus fabricated pre-July-2010 Bitcoin values.

To recover without a second terminal session, [scripts/fetch_yfinance_fallback.py](scripts/fetch_yfinance_fallback.py) re-pulls the missing fields from yfinance (Yahoo Finance Python library) and writes cleaned files to `data/clean/`. yfinance matches Bloomberg `PX_LAST` to the cent for liquid US large-caps, so the substitution is materially equivalent to a Bloomberg pull for the H1/H2 regressions.

What the script does:
- Pulls AMD, NVDA, INTC, ^GSPC (SPX), ^SOX daily OHLCV 2010-2026 and merges into `core_prices_2010_2026.csv` (preserving the original Bloomberg `EQY_SH_OUT` columns).
- Pulls `PX_LAST` for TSM, ASML, MU, AVGO, QCOM, MRVL, ARM (correctly captures the 2023-09-14 IPO onward, fixing the legacy ticker mapping issue).
- Pulls `PX_LAST` and `PX_VOLUME` for the six hyperscalers; drops SMH (corrupted post-2024 split, redundant with SOXX).
- Re-pulls `^VIX` and replaces the corrupted Bloomberg column; the original is kept as `VIX_bloomberg_suspect` for transparency.
- Decodes the AMD 1M ATM IV date-string corruption back to integer IV values.
- Drops `Unnamed:` separator columns, NaN-date orphan rows, and pre-IPO Bitcoin values; replaces Bloomberg's `#N/A N/A` tokens with NaN.

Both adjusted (`PX_LAST_ADJ`) and raw (`PX_LAST`) closes are preserved. **Use `PX_LAST_ADJ` for return computations** (handles splits and dividends).

The cleaned files in `data/clean/` are the analysis inputs going forward; the raw files in `data/` remain as the original Bloomberg evidence for the methodology section. A line-by-line summary of every change is in `data/clean/AUDIT.md`.

> **Note for the report's data section:** Forward P/E (`BEST_PE_NXT_YR`) is sparse for early years (AMD: 16/49 quarters, NVDA: 24/49) because AMD wasn't profitable in 2014–2017 so the field has no positive denominator. Use the fully-populated Forward P/S (`BEST_PX_SALES_RATIO`) as the substitute valuation multiple for those periods and disclose the substitution.

---

## 5. Bloomberg Execution Checklist (May 8 status, audited May 9)

- [~] Workbook 1: Core tickers (AMD, NVDA, INTC, SOX, SPX) — daily PX_LAST, VOLUME, MKT_CAP via `BDH` *(only EQY_SH_OUT survived the Add-In disconnect; PX_LAST/VOLUME/MKT_CAP recovered via yfinance fallback in §4.13)*
- [~] Workbook 2: Comparables (TSM, ASML, MU, AVGO, QCOM, MRVL, ARM) — daily PX_LAST, VOLUME *(only PX_VOLUME survived; PX_LAST recovered via yfinance)*
- [~] Workbook 3: Sector ETFs and hyperscalers *(ETFs survived; hyperscalers and SMH recovered/replaced via yfinance)*
- [x] Workbook 4: Macro & cross-asset *(VIX column was corrupted — replaced via yfinance; Bloomberg original retained as `VIX_bloomberg_suspect`)*
- [x] Workbook 5: Options & implied vol for AMD/NVDA *(AMD 1M IV decoded from Excel-date corruption; Short % of Float dropped as 100% NaN)*
- [x] Workbook 6: Fundamentals (quarterly) for AMD/NVDA *(`#N/A N/A` tokens cleaned; Forward P/E sparse for AMD pre-2018 — substitute Forward P/S)*
- [x] Workbook 7: News sentiment scores *(audit clean)*
- [x] Workbook 8: Event date list (NVDA launches via `BDS` + earnings dates) *(15 events, all 11 launches captured — see §4.11)*
- [x] Workbook 9 / Screenshots folder: `DES`, `CCB`, `SPLC`, `EM`, `TRA`, `WACC`, `GF` for AMD and NVDA *(screenshots in `bloomberg_screenshots/`)*
- [~] **Paste Special → Values on every workbook** *(missed on the price/volume/mkt-cap blocks — the gap that drove the §4.13 fallback)*
- [x] Save each as both `.xlsx` and `.csv` *(CSVs in `data/`, cleaned versions in `data/clean/`)*
- [x] Screenshot Bloomberg functions used (CN, EVT, HP, FLDS, the Add-In Ribbon) for methodology section

Legend: `[x]` complete, `[~]` partial (Bloomberg pull failed, recovered via fallback), `[ ]` outstanding.

---

## 6. Analysis Methodology

### 6.1 Phase 1 — Data preparation (at home, May 9+)

- Load all CSVs from `data/clean/` (post-fallback, see §4.13) into Python (pandas)
- Use the `PX_LAST_ADJ` (split/dividend-adjusted) columns for return computations; keep raw `PX_LAST` for chart axes only
- Compute log returns: `r_t = ln(P_t / P_{t-1})`
- Align all series on a common business-day calendar
- Handle missing data (forward-fill macro, drop equity NaNs)
- Create event-window dummy variables
- **Stationarity warning:** prior comparable student work (Arora 2022) regressed price *levels* on price *levels* and reported R² = 0.91 — this is potentially a spurious regression because price series are non-stationary. This project will run regressions on log-returns instead, and will note this distinction explicitly in the methodology section to demonstrate the difference.

### 6.2 Phase 2 — Short-term event study (tests H1)

For each NVIDIA launch date *t*:

- Estimate AMD's "normal" return using market model on a 250-day estimation window ending 30 days before event:
  `r_AMD = α + β · r_SOX + ε`
- Compute abnormal return: `AR_t = r_AMD,t − (α̂ + β̂ · r_SOX,t)`
- Compute cumulative abnormal return (CAR) over windows [0, +1], [0, +3], [0, +5], [0, +10]
- Test whether mean CAR across events is significantly negative (t-test)

### 6.3 Phase 3 — Long-term catch-up (tests H2)

- Compute 3M, 6M, 12M cumulative returns for AMD and NVDA after each event
- Run OLS: `r_AMD,long = α + β · r_NVDA,long + γ · r_SOX,long + ε`
- Report R², β, p-values
- Scatter plot with line of best fit

### 6.4 Phase 4 — Time-series & ML extensions (above-and-beyond)

Optional layers depending on time available:

- **Granger causality**: does NVDA return at *t* predict AMD return at *t+k* for *k* ∈ {1, 5, 20}?
- **Vector Autoregression (VAR)** on AMD/NVDA/SOX returns with macro exogenous variables
- **State Space Model (Mamba/S4)**: train on AMD returns using all features except NVDA, then add NVDA and measure forecast improvement around event windows
- **Time-series foundation models** (TimesFM, Chronos, Moirai, Lag-Llama): zero-shot or few-shot forecasts of AMD returns conditional on NVDA + macro covariates
- **Regime detection**: hidden-state SSM to endogenously identify "dip" vs "catch-up" regimes

> **ML modeling rules of thumb:**
> - Always use returns, not prices (stationarity)
> - Strict chronological train/val/test splits — no shuffling
> - Walk-forward cross-validation for any hyperparameter tuning
> - Beware lookahead in fundamental data

---

## 7. Visualizations to Produce

1. **Event Window Table** — rows = NVDA launch dates, columns = AMD CAR over [0,+1], [0,+3], [0,+5], [0, +6mo], [0, +12mo]
2. **Catch-Up Line Chart** — pick the H100 launch (March 2022); plot AMD and NVDA cumulative returns over the following 252 trading days, both indexed to 100 on event day
3. **Regression Scatter Plot** — AMD long-term returns vs NVDA long-term returns across all events, with line of best fit and R² annotated
4. **Heatmap of correlations** — AMD returns vs every other ticker/macro variable across different time horizons (1D, 5D, 20D, 60D, 252D)
5. **Market cap time series overlay** — AMD vs NVDA market cap over 2016–2026, log scale, with vertical lines marking NVDA launches
6. *(Optional, ML)* — forecast vs actual chart for AMD returns from SSM/foundation model, with confidence bands
7. **Bloomberg `TRA` chart** — Total return AMD vs NVDA vs SPX vs SOX, 2010–2026, lifted directly from terminal
8. **Bloomberg `SPLC` diagram** — Supply chain overlap between AMD and NVDA showing common suppliers (TSMC, SK Hynix) and customers (hyperscalers) — visually justifies why their stocks co-move
9. **Bloomberg `GF` overlay** — Revenue and EPS panels for AMD/NVDA/SOX from 2017–2026, quarterly

---

## 8. Report Structure (3–5 pages)

| Section | Pages | Content |
|---|---|---|
| 1. Executive Summary & Hypothesis | 0.5 | "What is New" lead paragraph (one dense paragraph stating findings up front), formal hypothesis statement, position vs prior work |
| 2. Data & Methodology | 1.0–1.5 | Bloomberg procedures (with screenshots of Add-In, FLDS, EVT), tickers, fields, date ranges, cleaning |
| 3. Short-Term Event Study Results | 0.75 | Event window table, t-tests, interpretation |
| 4. Long-Term Catch-Up Results | 0.75 | Regression output, scatter plot, R², coefficient interpretation |
| 5. Extension (ML / Time Series) | 0.5–1.0 | Whichever method chosen; brief results |
| 6. Conclusion & Limitations | 0.25 | Did H1 and H2 hold? Caveats (sample size, confounding events, etc.) |
| 7. Risks & Limitations | 0.25 | Numbered list of confounders, sample-size caveats, model assumptions |
| Appendix | (extra) | Additional charts, full regression tables |

---

## 9. Risks & Gotchas

- **Confounding events**: NVDA launches sometimes coincide with broader market moves. The SOX-adjusted abnormal returns help, but call this out as a limitation.
- **Survivorship & selection bias**: pre-2017 NVDA was a different company; consider whether to weight pre/post differently.
- **Multiple testing**: testing 7+ event windows means some will look "significant" by chance. Use Bonferroni or report raw and adjusted p-values.
- **Earnings announcements vs product launches**: don't confuse them. Separate the two event sets.
- **Bloomberg Add-In disconnection**: BDH/BDP/BDS formulas return `#N/A Requesting Data...` and then go blank if the file is opened off-terminal. Paste Special → Values is non-negotiable.
- **Bloomberg field naming**: always verify with `FLDS <GO>` before exporting. Wrong field names return blanks silently.
- **Point-in-time data**: most ratio fields are current, not historical. Rebuild from components.
- **Lost terminal access tomorrow**: anything not pulled today is gone. When in doubt, pull it.

---

## 10. Timeline

| Date | Task |
|---|---|
| May 8 | Bloomberg data extraction — everything in Section 4 |
| **May 9 (today)** | Audit Bloomberg pulls, run yfinance fallback (`scripts/fetch_yfinance_fallback.py`) to fix gaps and corruption per §4.13. Begin data alignment, return computation, short-term event study (Phase 2), long-term regression (Phase 3), ML / time-series extension (Phase 4) — pick one method |
| May 10 | Generate visualizations, Draft report, Edit, format, proofread, submit |

---

## 11. Files (state as of May 9 post-fallback)

Raw Bloomberg pulls (preserved as evidence in `data/`):
- `core_prices_2010_2026.csv` *(Bloomberg PX_LAST/VOLUME/MKT_CAP failed; only EQY_SH_OUT survived — see §4.13)*
- `comparables_prices.csv` *(only PX_VOLUME survived)*
- `sector_etfs_hyperscalers.csv` *(only ETFs survived; hyperscalers lost)*
- `macro_crossasset.csv` *(VIX corrupted; orphan rows; pre-IPO BTC)*
- `options_impliedvol.csv` *(AMD 1M IV corrupted; Short % of Float empty)*
- `fundamentals_quarterly.csv`
- `news_sentiment.csv`
- `event_dates_nvda.csv`

Cleaned analysis-ready files (in `data/clean/` — these are the inputs to Section 6):
- All eight CSVs above, with the audit issues fixed via `scripts/fetch_yfinance_fallback.py`
- `data/clean/AUDIT.md` — log of every change applied

Other artifacts:
- `bloomberg_screenshots/` (folder with terminal screenshots, including Add-In ribbon and DES/CCB/SPLC/EM/TRA/WACC/GF for AMD and NVDA)
- `scripts/fetch_yfinance_fallback.py` — re-runnable fallback extractor
- `data_audit_report.md` — post-extraction audit that drove the cleanup

---

## 12. References

1. Fade The Market. *Nvidia Vs. Advanced Micro Devices: Determining The True AI Alpha-OLS Model.* Seeking Alpha, December 14, 2025. https://seekingalpha.com/article/4853192-nvidia-vs-advanced-micro-devices-determining-the-true-ai-alpha-ols-model
2. Niko_Analysis. *NVDA vs AMD Stock: A Correlation Analysis.* InsiderFinance Wire, July 23, 2024. https://wire.insiderfinance.io/nvda-vs-amd-stock-a-correlation-analysis-491434e1de70
3. PortfoliosLab. *NVDA vs AMD: Performance Charts & Full Comparison.* https://portfolioslab.com/tools/stock-comparison/NVDA/AMD
4. Tin Hang (LastAncientOne). *AMD-vs-NVDA: Analyzing 2 technology stocks using Master Analyst Program (MAP).* GitHub, 2023–2024. https://github.com/LastAncientOne/AMD-vs-NVDA
