"""
Phase 3: Long-term catch-up regression (tests H2).

For each NVDA product launch t:
  1. Compute cumulative log returns for AMD, NVDA, SOX from t to t+H,
     for H in {63 trading days (~3M), 126 (~6M), 252 (~12M)}.
  2. Truncate H to available data for late-2025/2026 events.
  3. OLS per horizon:  r_AMD = α + β · r_NVDA + γ · r_SOX + ε
     - HC3 robust SEs (cross-event heteroskedasticity)
  4. Also report bivariate r_AMD ~ r_NVDA for interpretability.

H2 prediction: β > 0 and statistically significant — AMD catches up,
co-moving positively with NVDA over the long horizon.

Outputs:
  data/clean/PHASE3_RESULTS.md
  data/clean/phase3_long_returns.csv
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"

HORIZONS = {"3M": 63, "6M": 126, "12M": 252}


def cum_log_return(panel: pd.DataFrame, ev_pos: int, h: int, ret_col: str) -> tuple[float, int]:
    """Cumulative log return from t (inclusive of post-event drift) to t+h.

    Returns (cum_return, actual_horizon_used). actual_horizon may be < h
    if the panel runs out before t+h.
    """
    end = min(ev_pos + h, len(panel) - 1)
    actual = end - ev_pos
    if actual <= 0:
        return float("nan"), 0
    # cumulative log return = sum of daily log returns from t+1 to t+actual
    seg = panel[ret_col].iloc[ev_pos + 1:ev_pos + 1 + actual]
    return float(seg.sum()), actual


def ols_robust(y: np.ndarray, X: np.ndarray) -> dict:
    """OLS with HC3 robust standard errors. X must include intercept column."""
    n, k = X.shape
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    resid = y - X @ beta

    # HC3 (Davidson-MacKinnon): h_i = X_i (X'X)^-1 X_i'
    H = X @ XtX_inv @ X.T
    h = np.diag(H)
    # avoid divide-by-zero on small samples
    h = np.minimum(h, 0.999)
    omega = np.diag((resid / (1 - h)) ** 2)
    cov_hc3 = XtX_inv @ X.T @ omega @ X @ XtX_inv
    se = np.sqrt(np.diag(cov_hc3))

    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    adj_r2 = 1 - (1 - r2) * (n - 1) / (n - k) if n > k else float("nan")

    t_stats = beta / se
    p_two = 2 * (1 - stats.t.cdf(np.abs(t_stats), df=n - k))
    return {
        "beta": beta, "se": se, "t": t_stats, "p_two": p_two,
        "r2": r2, "adj_r2": adj_r2, "n": n, "df": n - k,
    }


def main() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    events = pd.read_csv(CLEAN / "event_dates_nvda.csv")
    events["Date"] = pd.to_datetime(events["Date"])
    launches = events[events["Event Type"] == "Product Launch"].sort_values("Date").reset_index(drop=True)

    rows = []
    for _, ev in launches.iterrows():
        ev_pos_arr = panel.index[panel["Date"] == ev["Date"]]
        if len(ev_pos_arr) == 0:
            continue
        ev_pos = int(ev_pos_arr[0])
        for h_name, h in HORIZONS.items():
            r_amd, used_amd = cum_log_return(panel, ev_pos, h, "ret_AMD")
            r_nvda, used_nvda = cum_log_return(panel, ev_pos, h, "ret_NVDA")
            r_sox, used_sox = cum_log_return(panel, ev_pos, h, "ret_SOX")
            assert used_amd == used_nvda == used_sox
            rows.append({
                "event_date": ev["Date"].date(),
                "event_name": ev["Event Name"],
                "horizon": h_name,
                "h_target": h,
                "h_actual": used_amd,
                "truncated": used_amd < h,
                "r_AMD": r_amd,
                "r_NVDA": r_nvda,
                "r_SOX": r_sox,
            })

    df = pd.DataFrame(rows)
    df.to_csv(CLEAN / "phase3_long_returns.csv", index=False)

    md = ["# Phase 3 — Long-Term Catch-Up Regression (tests H2)", ""]
    md.append(f"Events: **{df['event_name'].nunique()}** product launches × {len(HORIZONS)} horizons.")
    md.append("")

    # --- Per-event long returns table --------------------------------------
    md.append("## Cumulative log returns by event and horizon")
    md.append("")
    md.append("| Event | Date | H | h_actual | r_AMD | r_NVDA | r_SOX | Truncated? |")
    md.append("|---|---|---|---:|---:|---:|---:|---|")
    for _, r in df.iterrows():
        trunc = "yes" if r["truncated"] else ""
        md.append(
            f"| {r['event_name']} | {r['event_date']} | {r['horizon']} | {r['h_actual']} | "
            f"{r['r_AMD']*100:+.1f}% | {r['r_NVDA']*100:+.1f}% | {r['r_SOX']*100:+.1f}% | {trunc} |"
        )
    md.append("")

    # --- Regression per horizon --------------------------------------------
    md.append("## OLS:  r_AMD = α + β·r_NVDA + γ·r_SOX  (HC3 robust SEs)")
    md.append("")
    md.append("| Horizon | N | β (NVDA) | SE | t | p | γ (SOX) | SE | t | p | α | R² | Adj R² |")
    md.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    multi_results = {}
    for h_name in HORIZONS:
        sub = df[(df["horizon"] == h_name) & df["r_AMD"].notna() & (df["h_actual"] > 0)]
        if len(sub) < 4:
            md.append(f"| {h_name} | {len(sub)} | _insufficient_ |||||||||||")
            continue
        y = sub["r_AMD"].to_numpy()
        X = np.column_stack([np.ones(len(sub)), sub["r_NVDA"].to_numpy(), sub["r_SOX"].to_numpy()])
        res = ols_robust(y, X)
        multi_results[h_name] = res
        b = res["beta"]; se = res["se"]; t = res["t"]; p = res["p_two"]
        md.append(
            f"| {h_name} | {res['n']} | {b[1]:+.3f} | {se[1]:.3f} | {t[1]:+.2f} | {p[1]:.3f} | "
            f"{b[2]:+.3f} | {se[2]:.3f} | {t[2]:+.2f} | {p[2]:.3f} | {b[0]*100:+.2f}% | "
            f"{res['r2']:.3f} | {res['adj_r2']:.3f} |"
        )
    md.append("")

    # --- Bivariate for visual / scatter -----------------------------------
    md.append("## Bivariate (for the report scatter plot):  r_AMD = α + β·r_NVDA")
    md.append("")
    md.append("| Horizon | N | β (NVDA) | SE | t | p | α | R² |")
    md.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    bivariate = {}
    for h_name in HORIZONS:
        sub = df[(df["horizon"] == h_name) & df["r_AMD"].notna() & (df["h_actual"] > 0)]
        if len(sub) < 3:
            continue
        y = sub["r_AMD"].to_numpy()
        X = np.column_stack([np.ones(len(sub)), sub["r_NVDA"].to_numpy()])
        res = ols_robust(y, X)
        bivariate[h_name] = res
        b = res["beta"]; se = res["se"]; t = res["t"]; p = res["p_two"]
        md.append(
            f"| {h_name} | {res['n']} | {b[1]:+.3f} | {se[1]:.3f} | {t[1]:+.2f} | {p[1]:.3f} | "
            f"{b[0]*100:+.2f}% | {res['r2']:.3f} |"
        )
    md.append("")

    # --- Truncation note ---------------------------------------------------
    trunc = df[df["truncated"]]
    md.append("## Truncation note")
    if len(trunc):
        md.append(f"{len(trunc)} event×horizon cells truncated (panel ends 2026-05-08):")
        for _, r in trunc.iterrows():
            md.append(f"- {r['event_date']}  {r['event_name']}  ({r['horizon']}: used {r['h_actual']} of {r['h_target']} days)")
    else:
        md.append("None.")
    md.append("")

    # --- Headline ----------------------------------------------------------
    md.append("## Headline")
    if multi_results:
        h = "12M" if "12M" in multi_results else list(multi_results)[-1]
        r = multi_results[h]
        beta_nvda = r["beta"][1]
        p_nvda = r["p_two"][1]
        verdict = "✓ supported" if (beta_nvda > 0 and p_nvda < 0.05) else (
            "directional only" if beta_nvda > 0 else "✗ contradicted"
        )
        md.append(f"- **{h} multivariate**: β_NVDA = **{beta_nvda:+.3f}** (p = {p_nvda:.3f}), R² = {r['r2']:.2f} → H2 {verdict}.")
    if bivariate:
        h = "12M" if "12M" in bivariate else list(bivariate)[-1]
        r = bivariate[h]
        beta_nvda = r["beta"][1]
        p_nvda = r["p_two"][1]
        md.append(f"- **{h} bivariate** (NVDA only): β = **{beta_nvda:+.3f}** (p = {p_nvda:.3f}), R² = {r['r2']:.2f}.")

    out = CLEAN / "PHASE3_RESULTS.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nWrote: {out}")


if __name__ == "__main__":
    main()
