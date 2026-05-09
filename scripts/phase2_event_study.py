"""
Phase 2: Short-term event study (tests H1).

For each NVDA product-launch date t:
  1. Fit market model r_AMD = α + β · r_SOX + ε on a 250-day estimation window
     ending 30 trading days before t.
  2. Compute abnormal return AR_τ = r_AMD,τ - (α̂ + β̂ · r_SOX,τ) for τ in [0, +10].
  3. Cumulate to CAR over windows [0,+1], [0,+3], [0,+5], [0,+10].
  4. Test mean CAR across the 11 events with a one-sample t-test (H_0: mean=0,
     H_1 (per H1): mean<0). Also report sign-test as a non-parametric backup.

Output:
  data/clean/PHASE2_RESULTS.md      — headline tables
  data/clean/phase2_event_cars.csv  — per-event CARs across all windows
  data/clean/phase2_betas.csv       — per-event α̂, β̂, R² estimates
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"

EST_WINDOW = 250        # trading days for market-model fit
GAP = 30                # trading days between estimation window end and event
WINDOWS = [(0, 1), (0, 3), (0, 5), (0, 10)]


def market_model(r_y: pd.Series, r_x: pd.Series) -> tuple[float, float, float]:
    """OLS r_y = α + β r_x + ε. Returns (α, β, R²)."""
    mask = r_y.notna() & r_x.notna()
    y = r_y[mask].to_numpy()
    x = r_x[mask].to_numpy()
    X = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    alpha, beta = coef
    y_hat = X @ coef
    ss_res = np.sum((y - y_hat) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return float(alpha), float(beta), float(r2)


def main() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet")
    panel = panel.sort_values("Date").reset_index(drop=True)
    events = pd.read_csv(CLEAN / "event_dates_nvda.csv")
    events["Date"] = pd.to_datetime(events["Date"])
    launches = events[events["Event Type"] == "Product Launch"].sort_values("Date").reset_index(drop=True)

    car_rows = []
    beta_rows = []

    for _, ev in launches.iterrows():
        ev_date = ev["Date"]
        ev_name = ev["Event Name"]

        ev_pos_arr = panel.index[panel["Date"] == ev_date]
        if len(ev_pos_arr) == 0:
            print(f"SKIP: {ev_date.date()} {ev_name} — not in panel")
            continue
        ev_pos = int(ev_pos_arr[0])

        est_end = ev_pos - GAP
        est_start = est_end - EST_WINDOW
        if est_start < 0:
            print(f"SKIP: {ev_date.date()} {ev_name} — insufficient pre-event history ({est_end} days)")
            continue

        est = panel.iloc[est_start:est_end]
        alpha, beta, r2 = market_model(est["ret_AMD"], est["ret_SOX"])

        # Event window [0, +10]
        post = panel.iloc[ev_pos:ev_pos + 11].copy()
        post["expected"] = alpha + beta * post["ret_SOX"]
        post["AR"] = post["ret_AMD"] - post["expected"]

        beta_rows.append({
            "event_date": ev_date.date(),
            "event_name": ev_name,
            "est_start": panel.iloc[est_start]["Date"].date(),
            "est_end": panel.iloc[est_end - 1]["Date"].date(),
            "alpha": alpha,
            "beta": beta,
            "r2": r2,
        })

        row = {"event_date": ev_date.date(), "event_name": ev_name}
        for lo, hi in WINDOWS:
            window_ar = post["AR"].iloc[lo:hi + 1]
            row[f"CAR[{lo},+{hi}]"] = float(window_ar.sum())
        # Also stash AR_0 alone for inspection
        row["AR_0"] = float(post["AR"].iloc[0])
        car_rows.append(row)

    cars = pd.DataFrame(car_rows)
    betas = pd.DataFrame(beta_rows)

    cars.to_csv(CLEAN / "phase2_event_cars.csv", index=False)
    betas.to_csv(CLEAN / "phase2_betas.csv", index=False)

    # --- Hypothesis tests ---------------------------------------------------
    md = ["# Phase 2 — Short-Term Event Study Results (tests H1)", ""]
    md.append(f"Events used: **{len(cars)}** of 11 product launches.")
    md.append(f"Estimation window: {EST_WINDOW} trading days, ending {GAP} days before event.")
    md.append("")

    # Per-event table
    md.append("## Per-event CARs")
    md.append("")
    md.append("| Event | Date | β | R² | AR_0 | CAR[0,+1] | CAR[0,+3] | CAR[0,+5] | CAR[0,+10] |")
    md.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    merged = cars.merge(betas[["event_date", "beta", "r2"]], on="event_date")
    for _, r in merged.iterrows():
        md.append(
            f"| {r['event_name']} | {r['event_date']} | {r['beta']:.2f} | {r['r2']:.2f} | "
            f"{r['AR_0']*100:+.2f}% | {r['CAR[0,+1]']*100:+.2f}% | {r['CAR[0,+3]']*100:+.2f}% | "
            f"{r['CAR[0,+5]']*100:+.2f}% | {r['CAR[0,+10]']*100:+.2f}% |"
        )
    md.append("")

    # Mean / t-tests
    md.append("## Hypothesis test on mean CAR (H1: mean CAR < 0)")
    md.append("")
    md.append("| Window | N | Mean CAR | Std | t-stat | p (two-sided) | p (one-sided, < 0) | Sign test p (< 0) | Verdict @ 5% |")
    md.append("|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for lo, hi in WINDOWS:
        col = f"CAR[{lo},+{hi}]"
        x = cars[col].dropna().to_numpy()
        n = len(x)
        mean = x.mean()
        sd = x.std(ddof=1)
        t = mean / (sd / np.sqrt(n))
        p_two = 2 * (1 - stats.t.cdf(abs(t), df=n - 1))
        p_one_neg = stats.t.cdf(t, df=n - 1)  # P(T <= t) under H0
        n_neg = int((x < 0).sum())
        sign_p = stats.binomtest(n_neg, n=n, p=0.5, alternative="greater").pvalue
        verdict = "✓ reject H0 in H1's favor" if p_one_neg < 0.05 else "✗ cannot reject H0"
        md.append(
            f"| [{lo},+{hi}] | {n} | {mean*100:+.2f}% | {sd*100:.2f}% | "
            f"{t:+.2f} | {p_two:.3f} | {p_one_neg:.3f} | {sign_p:.3f} | {verdict} |"
        )
    md.append("")

    md.append("## Bonferroni adjustment")
    md.append(
        "Four overlapping windows tested → Bonferroni-adjusted α = 0.05/4 = **0.0125**. "
        "Apply this threshold when reporting the verdict for the most-significant window."
    )
    md.append("")

    md.append("## Sanity checks")
    md.append(f"- All {len(betas)}/11 launches passed the 250d+30d pre-event history requirement.")
    avg_beta = betas["beta"].mean()
    md.append(f"- Average market-model β (AMD on SOX): **{avg_beta:.2f}** "
              f"(plausible range 1.0–1.8; AMD historically high-beta).")
    avg_r2 = betas["r2"].mean()
    md.append(f"- Average estimation-window R²: **{avg_r2:.2f}** "
              f"(higher = SOX explains more of AMD daily variation).")

    out_md = CLEAN / "PHASE2_RESULTS.md"
    out_md.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nWrote: {out_md}")


if __name__ == "__main__":
    main()
