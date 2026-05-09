# Bloomberg Data Collection — Step-by-Step Walkthrough
**Project:** AMD–NVDA Event-Driven Stock Relationship
**Session date:** Friday, May 8, 2026 (today — last day of terminal access)
**Goal:** Leave the lab with every workbook in Section 11 of the project plan saved as both `.xlsx` and `.csv`, fully detached from the live Add-In.

> **Read this first:** every formula in this guide returns `#N/A Requesting Data...` for a few seconds before populating. If you save and walk away during that window, the file is empty when reopened off-terminal. **Paste Special → Values is non-negotiable**, and it must happen *before* you log out, not after.

---

## Phase 0 — Sit down, before you touch Excel (≈10 minutes)

### 0.1 Confirm you're logged in

On the Bloomberg keyboard:
1. Press the red **`<CONN DEFAULT>`** key (top-right area on the Bloomberg keyboard, near `<CANCEL>` and `<HELP>`). You'll be prompted for username and password.
2. After login, the four panels at the bottom of the screen should show a market dashboard, not a login prompt.

If you don't have a Bloomberg keyboard and are using a regular keyboard:
- **`<GO>`** = `Enter`
- **`<HELP>`** = `F1`
- **`<CANCEL>`** = `Esc`
- **`<EQUITY>`** = `F8` (or just type `Equity` after the ticker)

### 0.2 Verify your tickers exist before you spend time on formulas

In the command line at the top of any panel, type:
```
AMD US Equity <GO>
```
You should land on AMD's main page (yellow ticker bar at top, blue function strip below). Repeat for `NVDA US Equity`, `INTC US Equity`, `SOX Index`, `SPX Index`, `TSM US Equity`, `ASML US Equity`. If any of these don't resolve, it's a typo or a delisted/renamed security — fix before proceeding.

### 0.3 Open the field directory (`FLDS`) in a side panel

Type:
```
AMD US Equity FLDS <GO>
```
This is the field dictionary. **Keep this panel open in the corner for the whole session** — every time you're unsure whether a field name is right (`SALES_REV_TURN` vs `SALES_GROWTH`?), search it here. Wrong field names return blanks silently in the Add-In, which is the single biggest time-waster.

To search inside FLDS: type a keyword in the search box (top of the FLDS panel) — e.g. `revenue`, `implied vol`, `target price`. The matching fields appear with their mnemonic (the string you actually use in `BDH`).

### 0.4 Pin the methodology screenshots you'll grab anyway

You're going to need terminal screenshots later for the methodology section. Doing them now while you're already navigating saves a return trip.

**Screenshot tool:** the standard Windows Snip & Sketch shortcut **`Win + Shift + S`** works inside the Bloomberg launcher. Save into a single folder named `bloomberg_screenshots/`.

**Single-security screens (one screenshot per ticker, both AMD and NVDA):**
```
DES <GO>     → screenshot
CCB <GO>     → screenshot
SPLC <GO>    → screenshot (for NVDA, ensure the Customers view is toggled on — that's the half that justifies why hyperscaler demand drives the co-movement)
EM <GO>     → screenshot (earnings model)
WACC <GO>    → screenshot
```

**For `TRA <GO>` — use the power-user shortcut, don't menu-hunt:**

Adding benchmarks through the menu inside TRA is stubborn and the dropdown sometimes silently drops the second ticker. The shortcut bakes the comparison into the function call itself:

```
AMD US Equity SPX Index SOX Index TRA <GO>
NVDA US Equity SPX Index SOX Index TRA <GO>
```

Then in the chart:
- Change **Buy Date** to `01/01/2010` (the field is on the toolbar above the chart, near the time-period buttons).
- **Pro-tip:** uncheck **"Show Dividend Events"** if the "D" icons clutter the price line. The setting is in the chart's right-click context menu or the gear/settings icon at the top-right of the chart.
- Screenshot. Save as `AMD_TRA.png` and `NVDA_TRA.png`.

**For `GF <GO>` — the comparison narrative (this is the one that does work for the report):**

Without normalization, the four lines (AMD, NVDA, SPX, SOX) start at wildly different absolute values and the chart looks like noise. Factor 100 rebases everything to 100 on the start date, so all four lines tell a clean relative-performance story.

Steps:
1. Type `GF <GO>` (any starting ticker is fine — you're going to overwrite the security list).
2. Add all 4 tickers: **AMD US Equity, NVDA US Equity, SPX Index, SOX Index**. Use the "Add Security" field on the toolbar.
3. Set **Start Date** to `01/01/2010`.
4. Set **Frequency** to **Actuals: Quarters**.
5. Set **Y-Axis** to **Factor 100** (this is the critical one — usually a dropdown labeled "Y-Axis" or "Scaling" near the top-right of the chart). All four lines now start at 100 on `01/01/2010` and diverge from there.
6. Use the **"Eye" icons** next to each fundamental metric in the side panel to isolate metrics one at a time. Screenshot each isolation:
   - `AMD_NVDA_Revenue_Base100.png`
   - `AMD_NVDA_EPS_Base100.png`
   - `AMD_NVDA_FCF_Base100.png`
   - `AMD_NVDA_RD_Base100.png`

### 0.5 Pull the NVDA event date list before you forget

You need the NVIDIA product launch and earnings dates *as data*, not just from memory. Two routes:

**Route A — Earnings (clean and easy):**
```
NVDA US Equity ERN <GO>
```
This shows the earnings history. Right-click the table → **Export to Excel**, or use the **Output** button (often top-right of the table — looks like a small spreadsheet icon).

**Route B — Product launches (messier, especially in 2026):**

The volume of NVDA news in 2026 is enormous — every analyst note, partnership rumor, and reposted commentary clutters the feed. To find the original press releases (the dates that actually matter for the event study), filter aggressively:

```
NVDA US Equity CN <GO>
```

- **Set the topic toggle to "Match All"** (not "Match Any" — that's the default and it floods the panel). The Match All / Match Any switch is usually a radio-style toggle near the search/filter row at the top of the news panel.
- **Use the "Between" date filter** (not "Last 30 days" or similar relative ranges) to isolate each event's original announcement window. The Between selector is in the date filter dropdown at the top of the panel.
- Recommended windows for the 2026 events specifically:
  - **Jan 4–8, 2026** — search keyword `Rubin` for the CES reveal
  - **Mar 15–20, 2026** — search keyword `GTC` for the technical-spec announcement
- For pre-2026 launches (Pascal through Blackwell B200), use Between windows of roughly ±3 days around the dates in your project plan §4.11, and search the architecture name (`Hopper`, `Ada`, `Blackwell`, etc.).

The first item that shows up under Match All + a tight Between window is almost always the original press release. Copy that date.

**Add an event-type column** to the spreadsheet (`product_launch` vs `earnings`) so you can filter cleanly when running the event study.

Save as `event_dates_nvda.xlsx`.

---

## Phase 1 — Excel Add-In setup (≈5 minutes)

### 1.1 Open Excel and find the Bloomberg ribbon

Open Excel. Along the top, the standard tabs are: `File | Home | Insert | Page Layout | Formulas | Data | Review | View`. After the Add-In is registered, you'll see one more tab on the right end: **`Bloomberg`** (sometimes labeled `Bloomberg Data` or `Bloomberg Anywhere`).

Click it. The ribbon underneath rearranges into Bloomberg-specific groups. Roughly left-to-right these groups are:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  IMPORT DATA  │  REAL-TIME  │  ANALYTICS  │  TOOLS  │  WORKSHEET  │  HELP   │
└──────────────────────────────────────────────────────────────────────────────┘
```

Group names vary slightly by version — what you're looking for in any version is the **`Import Data`** dropdown on the far left of this tab. Click it. The submenu has entries like:

- **Historical End of Day** ← this is the BDH wizard, your main weapon today
- **Real-Time / Historical**
- **Reference / Static** ← BDP wizard
- **Bulk / Set Data** ← BDS wizard
- **Field Search** ← same as `FLDS <GO>` but in Excel

You'll mostly use **Historical End of Day** and type formulas by hand. The wizard is fine for one-off pulls but slow for the matrix-style pulls in this project.

### 1.2 Confirm the connection

Anywhere in a blank workbook, in cell A1, type:
```excel
=BDP("AMD US Equity","PX_LAST")
```
Press Enter. After 1–3 seconds, A1 should populate with AMD's last price (a number around recent levels). If it stays as `#N/A Requesting Data...` for more than ~10 seconds, the Add-In isn't talking to the terminal — go to the `Bloomberg` ribbon → far right group → **`Help`** or **`Settings`** dropdown → click **`Login`** or **`Reconnect`**.

If A1 returns `#N/A N/A` (note: different from "Requesting Data"), the field is wrong or the security is unrecognized. Recheck spelling.

### 1.3 The Paste Special → Values muscle memory

This is the single most important keystroke combination today. After **every** block of formulas finishes loading:

1. Select the block of cells (or the entire sheet with **`Ctrl+A`**).
2. **`Ctrl+C`** to copy.
3. **`Ctrl+Alt+V`** opens the Paste Special dialog.
4. In the dialog, click the **`Values`** radio button (top-left of the radio group), then **OK**.

Or, faster: **`Alt+E, S, V, Enter`** (the legacy keystroke chain — works in current Excel and is what most Bloomberg users use because it's pure keyboard).

Visual location of the Paste Special dialog:
```
┌─ Paste Special ───────────────────────────┐
│  Paste                                    │
│   ○ All                                   │
│   ● Values            ← click this        │
│   ○ Formulas                              │
│   ○ Formats                               │
│   ...                                     │
│  Operation                                │
│   ● None                                  │
│   ○ Add  ○ Subtract  ○ Multiply  ○ Divide │
│                          [ OK ]  [ Cancel ]│
└───────────────────────────────────────────┘
```

After Paste Special → Values, the formula bar should show a number (or text), not `=BDH(...)`. That's how you know the data is now static and survives off-terminal.

---

## Phase 2 — Workbook-by-workbook execution

For every workbook below, the routine is:
1. Open a new Excel file. Rename Sheet1 to something sensible (e.g. `prices_daily`).
2. Type the formulas exactly as shown.
3. Wait until **all** cells finish loading (no more `#N/A Requesting Data...` anywhere on the sheet).
4. **`Ctrl+A`, `Ctrl+C`, `Ctrl+Alt+V`, click `Values`, OK.**
5. Save as `.xlsx` (`File → Save As`).
6. Save again as `.csv` (`File → Save As → Save As Type dropdown → CSV (Comma delimited)`). Excel will warn that some features can't be saved in CSV — that's fine, click **`Yes, keep this format`**.

The end-date `05/08/2026` below is today. Adjust if you read this on a different day.

### Workbook 1 — `core_prices_2010_2026.xlsx`

Sheet `prices`:
| | A | B | C |
|---|---|---|---|
| 1 | Date | AMD PX_LAST | NVDA PX_LAST |
| 2 | `=BDH("AMD US Equity","PX_LAST","01/01/2010","05/08/2026")` | (auto-fills) | |

The `BDH` formula in A2 will spill **two** columns (date in A, value in B) and ~4,000 rows down. To get NVDA next to it, put the second BDH in column C — but use `BDH` with the parameter `Dts=H` to **hide the date column**, since you already have it from the first formula:

```excel
C2: =BDH("NVDA US Equity","PX_LAST","01/01/2010","05/08/2026","Dts=H")
```

Repeat the pattern across columns:
- **D:** INTC US Equity, PX_LAST, `Dts=H`
- **E:** SOX Index, PX_LAST, `Dts=H`
- **F:** SPX Index, PX_LAST, `Dts=H`

Now repeat the whole thing on a new sheet `volume`, but replace `PX_LAST` with `PX_VOLUME`. And again on sheet `mktcap` with `CUR_MKT_CAP`. And `shares` with `EQY_SH_OUT`.

> **Tip:** if you don't want four sheets, you can stack them horizontally on one sheet — just leave a blank column between blocks so future-you can tell where each starts.

Wait for everything to populate (this one takes 20–60 seconds because there are ~16 years × 5 tickers × 4 fields). Then **Paste Special → Values** the entire workbook, sheet by sheet.

### Workbook 2 — `comparables_prices.xlsx`

Same structure as Workbook 1. Tickers: `TSM US Equity`, `ASML US Equity`, `MU US Equity`, `AVGO US Equity`, `QCOM US Equity`, `MRVL US Equity`, `ARM US Equity`. Fields: `PX_LAST` and `PX_VOLUME`. Same date range.

> **Note:** ARM only IPO'd in September 2023, so its column will be blank before then. That's expected — don't waste time troubleshooting.

### Workbook 3 — `sector_etfs_hyperscalers.xlsx`

Same structure. Two sheets:

**Sheet `etfs`:** `SOXX US Equity`, `SMH US Equity`, `QQQ US Equity`, `XLK US Equity`, `IWM US Equity` — `PX_LAST`, daily, 2010–today.

**Sheet `hyperscalers`:** `MSFT US Equity`, `GOOGL US Equity`, `META US Equity`, `AMZN US Equity`, `ORCL US Equity`, `CRM US Equity` — `PX_LAST`, daily, 2010–today. (META was FB before June 2022, but the ticker `META US Equity` resolves to the full history; Bloomberg handles the rename internally.)

### Workbook 4 — `macro_crossasset.xlsx`

Important: macro tickers use **`Index`** or **`Curncy`** or **`Comdty`** as the asset class, not `Equity`. Be precise.

| Series | Ticker |
|---|---|
| 2Y Treasury yield | `USGG2YR Index` |
| 5Y Treasury yield | `USGG5YR Index` |
| 10Y Treasury yield | `USGG10YR Index` |
| 30Y Treasury yield | `USGG30YR Index` |
| 10Y TIPS / real | `USGGT10Y Index` |
| VIX | `VIX Index` |
| MOVE (Treasury vol) | `MOVE Index` |
| Dollar index | `DXY Curncy` |
| WTI oil | `CL1 Comdty` |
| Gold | `GC1 Comdty` |
| Bitcoin | `XBT Curncy` |

Field: `PX_LAST`. Date range: 2010–today. (Bitcoin will only have data from ~2014 onward.)

### Workbook 5 — `options_impliedvol.xlsx`

Implied vol field names are the most error-prone in the project. **Open `FLDS <GO>` and search "implied vol"** before typing anything. The exact mnemonics that have worked recently:

- `IVOL_MONEYNESS` — but this needs override parameters
- `30DAY_IMPVOL_100.0%MNY_DF` — 1M ATM
- `3MTH_IMPVOL_100.0%MNY_DF` — 3M ATM
- `6MTH_IMPVOL_100.0%MNY_DF` — 6M ATM
- `PUT_CALL_VOLUME_RATIO_CUR_DAY`
- `VOLATILITY_30D` — realized vol
- `SHORT_INT_RATIO`
- `SHORT_INT_PCT_OF_FLOAT`

Pull each as a daily series for `AMD US Equity` and `NVDA US Equity`, 2010–today. **If the field returns blanks, copy the exact mnemonic out of FLDS — don't retype from memory.**

### Workbook 6 — `fundamentals_quarterly.xlsx`

For quarterly fundamentals you add a periodicity override to BDH. The parameter is `Per=cq` (calendar quarterly) or `Per=fq` (fiscal quarterly). Use `fq` so AMD's and NVDA's fiscal calendars are respected.

Example:
```excel
=BDH("AMD US Equity","SALES_REV_TURN","01/01/2014","05/08/2026","Per=fq")
```

Repeat for both tickers across these fields:
- `SALES_REV_TURN` (revenue)
- `IS_OPER_INC` (operating income)
- `IS_EPS` (actual EPS)
- `BEST_EPS` (estimated EPS — the surprise is the difference)
- `IS_RD_EXPEND` (R&D)
- `BS_CASH_NEAR_CASH_ITEM` (cash)
- `GROSS_MARGIN`
- `OPER_MARGIN`
- `BEST_PE_NXT_YR` (forward P/E)
- `BEST_PX_SALES_RATIO` (forward P/S)
- `BEST_TARGET_PRICE` (12M consensus target)

> **Point-in-time gotcha:** `PE_RATIO`, `PX_TO_SALES_RATIO` (without the `BEST_` prefix) return *current* values applied across all dates — that's the spurious-history problem from your project plan §4.8. Always use the `BEST_` prefix or compute manually from price ÷ EPS.

### Workbook 7 — `news_sentiment.xlsx`

Bloomberg-exclusive sentiment fields (verify in FLDS first):
- `NEWS_HEAT_READ_DMAX` — daily max heat
- `NEWS_SENTIMENT_DAILY_AVG` — daily average sentiment (-1 to +1)
- `TWITTER_SENTIMENT_DAILY_AVG` — if licensed at your terminal

For both `AMD US Equity` and `NVDA US Equity`, daily, 2014–today (sentiment data sparse before that).

If any of the fields return blank for the entire range, your terminal license doesn't include them. Don't burn time trying to make them work — note it and move on.

### Workbook 8 — `event_dates_nvda.xlsx`

You already started this in Phase 0.5. Add a column for "event type" (`product_launch` vs `earnings`) so you can filter cleanly later. Include at least:

- Pascal (April 2016)
- Volta (May 2017)
- Turing (August 2018)
- Ampere — RTX 30 series (May 2020 / September 2020)
- Hopper H100 (March 2022)
- Ada Lovelace — RTX 40 (September 2022)
- Hopper H200 (November 2023)
- Blackwell B200 (March 2024)
- Blackwell Ultra / Rubin (verify the exact 2025–2026 dates from `CN <GO>` since these post-date most secondary sources)

**Verify each date on the terminal** by typing `NVDA US Equity CN <GO>`, then filtering to the relevant month — the press release date is the event date.

Also append all NVDA quarterly earnings dates from the `ERN <GO>` export.

### Workbook 9 — Intraday on event days only (optional, do last)

Only attempt this if Workbooks 1–8 are fully saved and you have time left. The formula for 5-minute bars is:
```excel
=BDH("AMD US Equity","PX_LAST","3/18/2024 09:30:00","3/19/2024 16:00:00","BarTp=T","BarSz=5")
```
- `BarTp=T` means trade ticks
- `BarSz=5` means 5-minute bars

**Verify the exact intraday syntax** in `XLTP <GO>` (Excel Template library) → search "intraday" → open one of the templates and copy a working formula. Bloomberg's intraday parameters change between versions more than the daily ones.

Pull AMD and NVDA bars for the day before, day of, and day after each major event date from Workbook 8.

---

## Phase 3 — Pre-flight checklist before you log out

Before you stand up from the terminal, walk through this list:

- [ ] Every workbook saved as **both** `.xlsx` and `.csv`
- [ ] Open each `.xlsx`, click into a random data cell, look at the formula bar — should show a **number, not a `=BDH(...)` formula**. If you see a formula, you forgot Paste Special on that sheet.
- [ ] Open each `.csv` in Notepad to confirm it's actually got data, not just headers
- [ ] `bloomberg_screenshots/` folder has all of:
  - Per-ticker (both AMD and NVDA): `DES`, `CCB`, `SPLC`, `EM`, `WACC`, `TRA` = 12 files
  - Comparison overlays (one set, all 4 tickers on each chart): `AMD_NVDA_Revenue_Base100.png`, `AMD_NVDA_EPS_Base100.png`, `AMD_NVDA_FCF_Base100.png`, `AMD_NVDA_RD_Base100.png` = 4 files
  - **Total: 16 screenshots minimum**
- [ ] Plus screenshots of: the Excel `Bloomberg` ribbon, the Add-In login dialog, `FLDS <GO>` for AMD, `EVT <GO>` or `CN <GO>` showing event dates, and one example `BDH` formula visible in the formula bar with data filled in
- [ ] Everything copied to **two** locations: the lab machine *and* a USB stick or cloud drive. Lab machines get reimaged.

If any item above is unchecked, fix it before logging out. After logout, the `.xlsx` files with live formulas become useless and you cannot recover them remotely.

---

## Quick reference — formulas you'll type 50 times today

```excel
# Daily price, full history
=BDH("TICKER US Equity","PX_LAST","01/01/2010","05/08/2026")

# Daily price, hide date column (use after the first BDH in a row)
=BDH("TICKER US Equity","PX_LAST","01/01/2010","05/08/2026","Dts=H")

# Quarterly fundamental
=BDH("TICKER US Equity","SALES_REV_TURN","01/01/2014","05/08/2026","Per=fq")

# Single current value (sanity check)
=BDP("TICKER US Equity","PX_LAST")

# Bulk reference data (e.g. earnings dates)
=BDS("TICKER US Equity","ERN_ANN_DT_TIME_HIST_WITH_EPS")

# Intraday bars (verify syntax in XLTP first)
=BDH("TICKER US Equity","PX_LAST","3/18/2024 09:30:00","3/19/2024 16:00:00","BarTp=T","BarSz=5")
```

Common BDH override parameters (after the date range):
- `Dts=H` — hide date column
- `Per=fq` — fiscal quarterly
- `Per=cm` — calendar monthly
- `Days=W` — weekdays only (default; use `A` for all calendar days)
- `Fill=P` — forward-fill missing values with previous (use sparingly)
- `BEST_FPERIOD_OVERRIDE=1BF` — use 1-year forward estimates for `BEST_*` fields

---

## If something goes wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| `#N/A Requesting Data...` doesn't resolve | Add-In disconnected | Bloomberg ribbon → Help/Settings → Login/Reconnect |
| `#N/A N/A` | Bad field name or bad ticker | Check FLDS, check spelling, check asset class (Equity vs Index vs Curncy) |
| `#N/A Invalid Security` | Ticker not on your license | Try without exchange code, e.g. `AMD Equity` instead of `AMD US Equity` |
| Formula returns 1 cell instead of a series | Missing date range, or BDP used instead of BDH | BDP = single value, BDH = series. Use BDH for history. |
| All values are the same number across dates | Pulled a current snapshot field as if historical | Use BEST_* prefix or rebuild from components — see project plan §4.8 |
| Excel feels frozen | Add-In is queueing thousands of cells | Wait. Don't kill Excel mid-load — partial loads corrupt the workbook. |
| Saved file is empty when opened at home | Forgot Paste Special → Values | Unrecoverable. Re-pull next session. |

---

Good luck. The single biggest mistake on day-of-extraction is **trusting that formulas are still alive when they aren't**. Paste Values after every block, not at the end.
