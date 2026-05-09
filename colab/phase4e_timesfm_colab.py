"""
Phase 4e: TimesFM zero-shot forecast on AMD daily returns.
RUN ON COLAB (T4 GPU is enough, set python version to <3.12 (2025.07, https://research.google.com/colaboratory/runtime-version-faq.html)). Save the upload cell input as
`analysis_panel.parquet` from your local data/clean/ folder.

Setup cells (run once at the top of the Colab notebook):

    !pip install -q timesfm[torch] pandas pyarrow scipy
    from google.colab import files
    files.upload()  # upload analysis_panel.parquet and event_dates_nvda.csv

Then paste the code below into a single Colab cell and run.
Save the printed PHASE4E_RESULTS.md text and copy it back into
your local data/clean/ directory.
"""

import os
import numpy as np
import pandas as pd
import torch

CONTEXT_LEN = 512
HORIZON = 20

# --- Load TimesFM 2.0 -----------------------------------------------------
# IMPORTANT: num_layers must match the checkpoint:
#   google/timesfm-2.0-500m-pytorch -> num_layers=50
#   google/timesfm-1.0-200m-pytorch -> num_layers=20
import timesfm

tfm = timesfm.TimesFm(
    hparams=timesfm.TimesFmHparams(
        backend="gpu",
        per_core_batch_size=32,
        horizon_len=HORIZON,
        context_len=CONTEXT_LEN,
        num_layers=50,                     # <-- matches the 500M checkpoint
        use_positional_embedding=False,
    ),
    checkpoint=timesfm.TimesFmCheckpoint(
        huggingface_repo_id="google/timesfm-2.0-500m-pytorch"
    ),
)

# --- Load data -------------------------------------------------------------
panel = pd.read_parquet("analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
events = pd.read_csv("event_dates_nvda.csv")
events["Date"] = pd.to_datetime(events["Date"])
launches = events[events["Event Type"] == "Product Launch"].sort_values("Date").reset_index(drop=True)

rows = []
contexts = []
actuals_per_event = []
metadata = []
for _, ev in launches.iterrows():
    ev_pos_arr = panel.index[panel["Date"] == pd.Timestamp(ev["Date"])]
    if len(ev_pos_arr) == 0:
        continue
    ev_pos = int(ev_pos_arr[0])
    if ev_pos < CONTEXT_LEN:
        continue
    actual_h = min(HORIZON, len(panel) - ev_pos - 1)
    if actual_h < 5:
        continue

    context = panel["ret_AMD"].iloc[ev_pos - CONTEXT_LEN:ev_pos].to_numpy()
    actual = panel["ret_AMD"].iloc[ev_pos + 1:ev_pos + 1 + actual_h].to_numpy()

    contexts.append(context.astype(np.float32))
    actuals_per_event.append(actual)
    metadata.append({"event_date": str(ev["Date"].date()), "event_name": ev["Event Name"], "h_used": actual_h})

# --- Forecast all events in one batch -------------------------------------
forecast_input = contexts
freq_input = [0] * len(contexts)  # 0 = high frequency

point_forecasts, experimental_quantile_forecasts = tfm.forecast(
    forecast_input,
    freq=freq_input,
)
# point_forecasts: list of (HORIZON,) arrays
# experimental_quantile_forecasts: (n_series, HORIZON, n_quantiles) — quantiles include 0.1, 0.2, ..., 0.9

# --- Score per event ------------------------------------------------------
# Saves two CSVs:
#   phase4e_timesfm_per_event.csv    — one row per event with summary metrics (unchanged)
#   phase4e_timesfm_per_step.csv     — one row per (event, step) with per-step
#                                       quantiles for the expanding-cone fan chart
per_step_rows = []
for i, meta in enumerate(metadata):
    pred = np.asarray(point_forecasts[i])[:meta["h_used"]]
    q = np.asarray(experimental_quantile_forecasts[i])[:meta["h_used"]]  # (h, 9)
    # quantiles default ordering: [0.1, 0.2, ..., 0.9]
    q05_idx = 0  # 0.1 (closest available to 0.05)
    q95_idx = 8  # 0.9
    q05 = q[:, q05_idx]
    q95 = q[:, q95_idx]
    actual = actuals_per_event[i]

    mae = float(np.mean(np.abs(actual - pred)))
    mae_zero = float(np.mean(np.abs(actual)))
    mase = mae / mae_zero if mae_zero > 0 else float("nan")
    coverage = float(np.mean((actual >= q05) & (actual <= q95)))

    cum_actual = float(np.sum(actual)) * 100
    cum_median = float(np.sum(pred)) * 100
    cum_lo = float(np.sum(q05)) * 100
    cum_hi = float(np.sum(q95)) * 100

    rows.append({**meta,
                 "MAE_timesfm": mae, "MAE_zero": mae_zero, "MASE_vs_zero": mase,
                 "coverage_80pct": coverage,
                 "cum_actual_pct": cum_actual, "cum_median_pct": cum_median,
                 "cum_lo_pct": cum_lo, "cum_hi_pct": cum_hi,
                 "actual_in_band": int(cum_actual >= cum_lo and cum_actual <= cum_hi)})

    # Per-step series for the fan chart. Cumulate the per-step quantiles
    # (this approximates an expanding cone — true joint cumulative quantiles
    # would require sample paths, which the API doesn't expose here).
    cum_actual_path = np.cumsum(actual) * 100
    cum_pred_path = np.cumsum(pred) * 100
    cum_q05_path = np.cumsum(q05) * 100
    cum_q95_path = np.cumsum(q95) * 100
    for t in range(meta["h_used"]):
        per_step_rows.append({
            "event_date": meta["event_date"],
            "event_name": meta["event_name"],
            "step": t + 1,
            "actual_cum_pct": float(cum_actual_path[t]),
            "median_cum_pct": float(cum_pred_path[t]),
            "q05_cum_pct": float(cum_q05_path[t]),
            "q95_cum_pct": float(cum_q95_path[t]),
        })

df = pd.DataFrame(rows)
df.to_csv("phase4e_timesfm_per_event.csv", index=False)

per_step_df = pd.DataFrame(per_step_rows)
per_step_df.to_csv("phase4e_timesfm_per_step.csv", index=False)

print("# Phase 4e — TimesFM Zero-Shot Forecast")
print()
print(f"Model: google/timesfm-2.0-500m-pytorch (Colab GPU). Context = {CONTEXT_LEN}, horizon = {HORIZON}.")
print(f"Forecast target: AMD daily log returns over [+1, +20] post each NVDA launch.")
print()
print("## Per-event forecast quality")
print()
print("| Event | Date | h | MAE TimesFM | MAE Zero | MASE | 80% coverage | Cum actual | Cum median | Cum 80% band |")
print("|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
for _, r in df.iterrows():
    in_band = "✓" if r["actual_in_band"] else "✗"
    print(f"| {r['event_name']} | {r['event_date']} | {r['h_used']} | "
          f"{r['MAE_timesfm']*100:.2f}% | {r['MAE_zero']*100:.2f}% | "
          f"{r['MASE_vs_zero']:.2f} | {r['coverage_80pct']:.0%} | "
          f"{r['cum_actual_pct']:+.1f}% | {r['cum_median_pct']:+.1f}% | "
          f"[{r['cum_lo_pct']:+.1f}, {r['cum_hi_pct']:+.1f}] {in_band} |")
print()
print("## Aggregate")
print(f"- Mean MASE: **{df['MASE_vs_zero'].mean():.3f}**")
print(f"- Mean 80% coverage: **{df['coverage_80pct'].mean():.0%}**")
print(f"- Cumulative-return point inside 80% band: **{df['actual_in_band'].sum()}/{len(df)}**")

# Download both CSVs back to local
from google.colab import files
files.download("phase4e_timesfm_per_event.csv")
files.download("phase4e_timesfm_per_step.csv")
