"""
Fallback data extraction to plug holes in the Bloomberg pulls.

Reads:  data/*.csv  (raw Bloomberg exports)
Writes: data/clean/*.csv  (cleaned + yfinance-filled)
        data/clean/AUDIT.md  (line-by-line summary of what changed)

See data_audit_report.md for the issues this script addresses.
"""

from __future__ import annotations

import sys
from pathlib import Path
from textwrap import dedent

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

START = "2010-01-01"
END = "2026-05-09"

audit_lines: list[str] = []


def log(msg: str) -> None:
    print(msg)
    audit_lines.append(msg)


def yf_history(ticker: str) -> pd.DataFrame:
    """Daily OHLCV with adjusted close. Returns empty DataFrame on failure."""
    df = yf.download(
        ticker, start=START, end=END, auto_adjust=False, progress=False, threads=False
    )
    if df.empty:
        log(f"  ! {ticker}: yfinance returned empty")
        return df
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None).dt.normalize()
    return df


def read_bloomberg_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    # Strip BOM from first column if present
    df.columns = [c.lstrip("﻿") for c in df.columns]
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    return df


# ---------------------------------------------------------------------------
# Tier 1: blockers
# ---------------------------------------------------------------------------

def fix_core_prices() -> None:
    log("\n## core_prices_2010_2026.csv")
    raw = read_bloomberg_csv(RAW / "core_prices_2010_2026.csv")
    log(f"  raw columns: {list(raw.columns)}")

    out = raw.copy()  # keep EQY_SH_OUT columns

    yf_map = {
        "AMD": "AMD",
        "NVDA": "NVDA",
        "INTC": "INTC",
        "SOX Index": "^SOX",
        "SPX Index": "^GSPC",
    }
    for label, tkr in yf_map.items():
        log(f"  fetching {tkr} for {label} ...")
        h = yf_history(tkr)
        if h.empty:
            continue
        block = h[["Date", "Adj Close", "Close", "Volume"]].rename(
            columns={
                "Adj Close": f"{label} PX_LAST_ADJ",
                "Close": f"{label} PX_LAST",
                "Volume": f"{label} PX_VOLUME",
            }
        )
        out = out.merge(block, on="Date", how="outer")

    out = out.sort_values("Date").reset_index(drop=True)
    target = CLEAN / "core_prices_2010_2026.csv"
    out.to_csv(target, index=False)
    log(f"  -> wrote {target.name}  ({len(out)} rows, {len(out.columns)} cols)")


def fix_comparables() -> None:
    log("\n## comparables_prices.csv")
    raw = read_bloomberg_csv(RAW / "comparables_prices.csv")
    out = raw.copy()  # keep PX_VOLUME columns from Bloomberg

    tickers = ["TSM", "ASML", "MU", "AVGO", "QCOM", "MRVL", "ARM"]
    for t in tickers:
        log(f"  fetching {t} ...")
        h = yf_history(t)
        if h.empty:
            continue
        block = h[["Date", "Adj Close", "Close"]].rename(
            columns={"Adj Close": f"{t} PX_LAST_ADJ", "Close": f"{t} PX_LAST"}
        )
        out = out.merge(block, on="Date", how="outer")

    out = out.sort_values("Date").reset_index(drop=True)
    target = CLEAN / "comparables_prices.csv"
    out.to_csv(target, index=False)
    log(f"  -> wrote {target.name}  ({len(out)} rows, {len(out.columns)} cols)")


def fix_sector_etfs_hyperscalers() -> None:
    log("\n## sector_etfs_hyperscalers.csv")
    raw = read_bloomberg_csv(RAW / "sector_etfs_hyperscalers.csv")
    out = raw.copy()

    # Drop SMH (split corruption since 2024-05-15 per audit)
    if "SMH PX_LAST" in out.columns:
        out = out.drop(columns=["SMH PX_LAST"])
        log("  dropped SMH PX_LAST (split-related NaN since 2024-05-15)")

    hyperscalers = ["MSFT", "GOOGL", "META", "AMZN", "ORCL", "CRM"]
    for t in hyperscalers:
        log(f"  fetching {t} ...")
        h = yf_history(t)
        if h.empty:
            continue
        block = h[["Date", "Adj Close", "Close", "Volume"]].rename(
            columns={
                "Adj Close": f"{t} PX_LAST_ADJ",
                "Close": f"{t} PX_LAST",
                "Volume": f"{t} PX_VOLUME",
            }
        )
        out = out.merge(block, on="Date", how="outer")

    out = out.sort_values("Date").reset_index(drop=True)
    target = CLEAN / "sector_etfs_hyperscalers.csv"
    out.to_csv(target, index=False)
    log(f"  -> wrote {target.name}  ({len(out)} rows, {len(out.columns)} cols)")


# ---------------------------------------------------------------------------
# Tier 2: code-only fixes
# ---------------------------------------------------------------------------

def fix_options_impliedvol() -> None:
    log("\n## options_impliedvol.csv")
    raw = read_bloomberg_csv(RAW / "options_impliedvol.csv")

    # Drop unnamed separator columns
    drop_cols = [c for c in raw.columns if c.startswith("Unnamed")]
    if drop_cols:
        raw = raw.drop(columns=drop_cols)
        log(f"  dropped separator columns: {drop_cols}")

    # Decode AMD 1M ATM IV from Excel-date corruption
    col = "AMD 1M ATM IV"
    if col in raw.columns:
        coerced = pd.to_datetime(raw[col], errors="coerce")
        # Excel serial date base used by openpyxl-style date strings
        decoded = (coerced - pd.Timestamp("1899-12-30")).dt.days.astype("Float64")
        # Where coerce failed, fall back to numeric parse
        numeric = pd.to_numeric(raw[col], errors="coerce")
        raw[col] = decoded.fillna(numeric)
        n_fixed = decoded.notna().sum()
        log(f"  decoded {n_fixed} corrupted date-string values in '{col}'")

    # Drop the all-NaN Short % of Float columns (audit confirmed 100% NaN)
    for c in ["AMD Short % of Float", "NVDA Short % of Float"]:
        if c in raw.columns and raw[c].isna().all():
            raw = raw.drop(columns=[c])
            log(f"  dropped all-NaN column: {c}")

    target = CLEAN / "options_impliedvol.csv"
    raw.to_csv(target, index=False)
    log(f"  -> wrote {target.name}  ({len(raw)} rows, {len(raw.columns)} cols)")


def fix_macro_crossasset() -> None:
    log("\n## macro_crossasset.csv")
    raw = read_bloomberg_csv(RAW / "macro_crossasset.csv")

    n0 = len(raw)
    raw = raw.dropna(subset=["Date"]).copy()
    log(f"  dropped {n0 - len(raw)} rows with NaN dates")

    if "Bitcoin" in raw.columns:
        mask = raw["Date"] < pd.Timestamp("2010-07-17")
        n_mask = int(mask.sum())
        raw.loc[mask, "Bitcoin"] = pd.NA
        log(f"  masked {n_mask} pre-2010-07-17 Bitcoin values to NaN")

    # Re-pull VIX from yfinance (audit flagged the Bloomberg series as wrong)
    log("  fetching ^VIX from yfinance to replace suspect Bloomberg VIX ...")
    vix = yf_history("^VIX")
    if not vix.empty:
        vix_block = vix[["Date", "Close"]].rename(columns={"Close": "VIX_yf"})
        raw = raw.merge(vix_block, on="Date", how="left")
        # Spot-check: March 16, 2020 should be ~82.69
        sample = raw[raw["Date"] == pd.Timestamp("2020-03-16")]
        if not sample.empty:
            old = sample["VIX"].iloc[0] if "VIX" in sample.columns else None
            new = sample["VIX_yf"].iloc[0]
            log(f"  VIX sanity 2020-03-16: bloomberg={old}  yfinance={new}  (expect ~82.69)")
        # Replace if the Bloomberg series is clearly off
        if "VIX" in raw.columns:
            raw = raw.rename(columns={"VIX": "VIX_bloomberg_suspect"})
        raw = raw.rename(columns={"VIX_yf": "VIX"})
        log("  replaced VIX column (kept original as VIX_bloomberg_suspect for comparison)")

    raw = raw.sort_values("Date").reset_index(drop=True)
    target = CLEAN / "macro_crossasset.csv"
    raw.to_csv(target, index=False)
    log(f"  -> wrote {target.name}  ({len(raw)} rows, {len(raw.columns)} cols)")


def fix_fundamentals() -> None:
    log("\n## fundamentals_quarterly.csv")
    raw = read_bloomberg_csv(RAW / "fundamentals_quarterly.csv")

    drop_cols = [c for c in raw.columns if c.startswith("Unnamed")]
    if drop_cols:
        raw = raw.drop(columns=drop_cols)
        log(f"  dropped separator columns: {drop_cols}")

    # Replace Bloomberg "#N/A N/A" tokens with NaN throughout
    raw = raw.replace({"#N/A N/A": pd.NA, "#N/A Field Not Applicable": pd.NA})

    target = CLEAN / "fundamentals_quarterly.csv"
    raw.to_csv(target, index=False)
    log(f"  -> wrote {target.name}  ({len(raw)} rows, {len(raw.columns)} cols)")


def passthrough(name: str) -> None:
    """Files that look clean per audit — copy to clean/ unchanged for one source of truth."""
    log(f"\n## {name}  (passthrough — audit clean)")
    raw = read_bloomberg_csv(RAW / name)
    target = CLEAN / name
    raw.to_csv(target, index=False)
    log(f"  -> wrote {target.name}  ({len(raw)} rows, {len(raw.columns)} cols)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    log(f"# Fallback extraction run — {pd.Timestamp.now():%Y-%m-%d %H:%M:%S}")
    log(f"raw dir:   {RAW}")
    log(f"clean dir: {CLEAN}")

    fix_core_prices()
    fix_comparables()
    fix_sector_etfs_hyperscalers()
    fix_options_impliedvol()
    fix_macro_crossasset()
    fix_fundamentals()
    passthrough("news_sentiment.csv")
    passthrough("event_dates_nvda.csv")

    audit_path = CLEAN / "AUDIT.md"
    audit_path.write_text("\n".join(audit_lines) + "\n")
    print(f"\nAudit log written to {audit_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
