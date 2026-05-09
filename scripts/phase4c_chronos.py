"""
Phase 4c: Foundation-model zero-shot forecast (Chronos-tiny).

Tests whether a pretrained time-series foundation model can forecast
AMD daily returns over the [0, +20] event window. We don't expect
miracles — return forecasting is famously hard — but the test is:

  1. For each NVDA launch, take the 250 trading days BEFORE the event as
     the conditioning context.
  2. Ask Chronos for a 20-step probabilistic forecast.
  3. Compare to actual AMD returns over [+1, +20].
  4. Report MASE (Mean Absolute Scaled Error) and CRPS-like coverage.

If it works, we add 'foundation-model forecast' as an extra extension
panel in the report. If not, we report the negative result honestly.

Output: data/clean/PHASE4C_RESULTS.md
"""

from __future__ import annotations

import os
from pathlib import Path

# Suppress some noisy logs
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"

CONTEXT_LEN = 250
HORIZON = 20

def main() -> None:
    from chronos import ChronosPipeline

    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    events = pd.read_csv(CLEAN / "event_dates_nvda.csv")
    events["Date"] = pd.to_datetime(events["Date"])
    launches = events[events["Event Type"] == "Product Launch"].sort_values("Date").reset_index(drop=True)

    print("Loading chronos-t5-tiny (8M params, ~30 MB) ...")
    pipe = ChronosPipeline.from_pretrained(
        "amazon/chronos-t5-tiny",
        device_map="cpu",
        torch_dtype=torch.float32,
    )

    rows = []
    for _, ev in launches.iterrows():
        ev_pos_arr = panel.index[panel["Date"] == ev["Date"]]
        if len(ev_pos_arr) == 0:
            continue
        ev_pos = int(ev_pos_arr[0])
        if ev_pos < CONTEXT_LEN:
            continue
        if ev_pos + HORIZON >= len(panel):
            actual_h = len(panel) - ev_pos - 1
            if actual_h < 5:
                continue
        else:
            actual_h = HORIZON

        context = panel["ret_AMD"].iloc[ev_pos - CONTEXT_LEN:ev_pos].to_numpy()
        actual = panel["ret_AMD"].iloc[ev_pos + 1:ev_pos + 1 + actual_h].to_numpy()

        # scale by 100 because chronos quantizes; tiny daily returns can collapse
        scale = 100.0
        ctx = torch.tensor(context * scale, dtype=torch.float32)

        # 20 quantile samples
        forecast = pipe.predict(
            inputs=ctx, prediction_length=actual_h,
            num_samples=200, limit_prediction_length=False
        )
        # forecast shape: (1, num_samples, horizon)
        samples = forecast[0].numpy() / scale  # un-scale

        median = np.median(samples, axis=0)
        q05 = np.quantile(samples, 0.05, axis=0)
        q95 = np.quantile(samples, 0.95, axis=0)

        # Naive baseline: zero forecast (daily returns ~ zero-mean)
        baseline = np.zeros_like(actual)

        # MAE for chronos median vs zero baseline
        mae_chronos = float(np.mean(np.abs(actual - median)))
        mae_baseline = float(np.mean(np.abs(actual - baseline)))
        mase_ratio = mae_chronos / mae_baseline if mae_baseline > 0 else float("nan")

        # 90% interval coverage
        coverage = float(np.mean((actual >= q05) & (actual <= q95)))

        # Cumulative metrics
        cum_actual = float(np.sum(actual)) * 100
        cum_median = float(np.sum(median)) * 100
        cum_lo = float(np.sum(q05)) * 100
        cum_hi = float(np.sum(q95)) * 100

        rows.append({
            "event_date": ev["Date"].date(),
            "event_name": ev["Event Name"],
            "h_used": actual_h,
            "MAE_chronos": mae_chronos,
            "MAE_zero_baseline": mae_baseline,
            "MASE_vs_zero": mase_ratio,
            "coverage_90pct": coverage,
            "cum_actual_pct": cum_actual,
            "cum_median_pct": cum_median,
            "cum_lo_pct": cum_lo,
            "cum_hi_pct": cum_hi,
            "actual_in_band": int(cum_actual >= cum_lo and cum_actual <= cum_hi),
        })

    df = pd.DataFrame(rows)
    df.to_csv(CLEAN / "phase4c_chronos_per_event.csv", index=False)

    md = ["# Phase 4c — Chronos-T5-tiny Zero-Shot Forecast", ""]
    md.append(f"Model: amazon/chronos-t5-tiny (~8M params, CPU). Context = {CONTEXT_LEN} days, horizon = {HORIZON} days.")
    md.append(f"Forecast target: AMD daily log returns over [+1, +{HORIZON}] post each NVDA launch.")
    md.append(f"Naive baseline: zero (daily returns are roughly zero-mean).")
    md.append("")
    md.append("## Per-event forecast quality")
    md.append("")
    md.append("| Event | Date | h | MAE Chronos | MAE Zero | MASE (Chr/Zero) | 90% cover | Cum actual | Cum median | Cum 90% band |")
    md.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for _, r in df.iterrows():
        in_band = "✓" if r["actual_in_band"] else "✗"
        md.append(
            f"| {r['event_name']} | {r['event_date']} | {r['h_used']} | "
            f"{r['MAE_chronos']*100:.2f}% | {r['MAE_zero_baseline']*100:.2f}% | "
            f"{r['MASE_vs_zero']:.2f} | {r['coverage_90pct']:.0%} | "
            f"{r['cum_actual_pct']:+.1f}% | {r['cum_median_pct']:+.1f}% | "
            f"[{r['cum_lo_pct']:+.1f}, {r['cum_hi_pct']:+.1f}] {in_band} |"
        )
    md.append("")

    md.append("## Aggregate")
    md.append("")
    md.append(f"- Mean MASE (Chronos / zero baseline): **{df['MASE_vs_zero'].mean():.3f}**")
    md.append(f"  - Values < 1.0 mean Chronos beats the zero baseline; > 1.0 means it loses to it.")
    md.append(f"- Mean 90% coverage: **{df['coverage_90pct'].mean():.0%}** (target = 90%; under-coverage means too-narrow bands)")
    md.append(f"- Cumulative-return point inside 90% band: **{df['actual_in_band'].sum()}/{len(df)}** events")
    md.append("")
    md.append("## Headline")
    if df["MASE_vs_zero"].mean() < 0.95:
        md.append("- **Chronos beats the zero baseline on average** — meaningful forecast skill at the event window.")
    elif df["MASE_vs_zero"].mean() > 1.05:
        md.append("- **Chronos loses to the zero baseline** — no forecast skill on AMD daily returns at the event window. Consistent with the EMH-flavored expectation that single-stock daily returns are unforecastable.")
    else:
        md.append("- **Chronos is statistically tied with the zero baseline** — no meaningful skill on this task.")

    out = CLEAN / "PHASE4C_RESULTS.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nWrote: {out}")


if __name__ == "__main__":
    main()
