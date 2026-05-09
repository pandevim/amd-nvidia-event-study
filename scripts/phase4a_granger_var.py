"""
Phase 4a: Granger causality + VAR with impulse response.

  - Granger: does NVDA(t-k) help predict AMD(t) beyond AMD's own lags?
            run for k in {1, 5, 20} on the full sample and on the
            AI/Datacenter-event regime sub-sample.
  - VAR(p):  fit on [r_AMD, r_NVDA, r_SOX] daily returns, p chosen by AIC.
  - IRF:     orthogonalized impulse response of AMD to a +1σ NVDA shock,
             20 trading days out, with bootstrap 95% CIs.

Output: data/clean/PHASE4A_RESULTS.md
        data/clean/phase4a_irf.csv
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import adfuller, grangercausalitytests

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"

LAGS = [1, 5, 20]


def main() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    df = panel[["Date", "ret_AMD", "ret_NVDA", "ret_SOX"]].dropna().reset_index(drop=True)

    md = ["# Phase 4a — Granger Causality + VAR / IRF", ""]
    md.append(f"Sample: {len(df)} business days, {df['Date'].min().date()} → {df['Date'].max().date()}.")
    md.append("")

    # ---- Stationarity sanity --------------------------------------------
    md.append("## Stationarity (ADF, returns are expected to be stationary)")
    md.append("| Series | ADF stat | p |")
    md.append("|---|---:|---:|")
    for c in ["ret_AMD", "ret_NVDA", "ret_SOX"]:
        s, p, *_ = adfuller(df[c].to_numpy(), autolag="AIC")
        md.append(f"| {c} | {s:.2f} | {p:.4f} |")
    md.append("")

    # ---- Granger: NVDA -> AMD --------------------------------------------
    md.append("## Granger causality: does NVDA Granger-cause AMD?")
    md.append("Null H0: NVDA does NOT Granger-cause AMD. Reject for small p.")
    md.append("")
    md.append("| Lag (days) | F-stat | p (F-test) | Verdict @ 5% |")
    md.append("|---:|---:|---:|---|")
    # statsmodels expects [y, x] where we test x -> y
    nvda_to_amd = df[["ret_AMD", "ret_NVDA"]].to_numpy()
    for k in LAGS:
        res = grangercausalitytests(nvda_to_amd, maxlag=[k], verbose=False)
        f, p = res[k][0]["ssr_ftest"][:2]
        verdict = "✓ NVDA Granger-causes AMD" if p < 0.05 else "✗ no Granger causality"
        md.append(f"| {k} | {f:.2f} | {p:.4f} | {verdict} |")
    md.append("")

    md.append("## Granger causality (reverse): does AMD Granger-cause NVDA?")
    md.append("Useful for asymmetry: H2's 'AMD follows NVDA' implies NVDA→AMD should be stronger.")
    md.append("")
    md.append("| Lag (days) | F-stat | p (F-test) | Verdict @ 5% |")
    md.append("|---:|---:|---:|---|")
    amd_to_nvda = df[["ret_NVDA", "ret_AMD"]].to_numpy()
    for k in LAGS:
        res = grangercausalitytests(amd_to_nvda, maxlag=[k], verbose=False)
        f, p = res[k][0]["ssr_ftest"][:2]
        verdict = "✓ AMD Granger-causes NVDA" if p < 0.05 else "✗ no Granger causality"
        md.append(f"| {k} | {f:.2f} | {p:.4f} | {verdict} |")
    md.append("")

    # ---- VAR + IRF -------------------------------------------------------
    md.append("## VAR on [r_AMD, r_NVDA, r_SOX]")
    var_df = df[["ret_AMD", "ret_NVDA", "ret_SOX"]]
    model = VAR(var_df)

    # Lag selection
    sel = model.select_order(maxlags=20)
    md.append("Lag selection (lower = better):")
    md.append(f"- AIC optimum: **{sel.aic}**")
    md.append(f"- BIC optimum: **{sel.bic}**")
    md.append(f"- HQIC optimum: **{sel.hqic}**")
    p_lag = max(int(sel.aic), 1)  # use AIC, force at least lag 1
    md.append(f"- **Using p = {p_lag} (AIC)**")
    md.append("")

    fit = model.fit(p_lag)

    # IRF: orthogonalized, response of AMD to NVDA shock, 20 steps
    irf = fit.irf(periods=20)
    # ortho_irfs has shape (periods+1, n_response, n_impulse)
    # column order = ['ret_AMD','ret_NVDA','ret_SOX']
    ortho = irf.orth_irfs  # cumulative not yet — these are per-period responses
    cum = np.cumsum(ortho, axis=0)

    # Bootstrap CIs for cumulative IRF (statsmodels gives non-cum)
    irf_errors = irf.errband_mc(orth=True, repl=500, signif=0.05)  # (lower, upper) per-period
    lower_step, upper_step = irf_errors  # per-period bands
    # build cumulative bands by summing
    lower_cum = np.cumsum(lower_step, axis=0)
    upper_cum = np.cumsum(upper_step, axis=0)

    # extract response of AMD (index 0) to NVDA shock (index 1)
    horizons = np.arange(0, 21)
    amd_resp = cum[:, 0, 1] * 100   # %
    amd_lo = lower_cum[:, 0, 1] * 100
    amd_hi = upper_cum[:, 0, 1] * 100

    irf_df = pd.DataFrame({"horizon_days": horizons,
                           "AMD_cumresp_to_NVDA_shock_pct": amd_resp,
                           "lower_95": amd_lo,
                           "upper_95": amd_hi})
    irf_df.to_csv(CLEAN / "phase4a_irf.csv", index=False)

    md.append("## Cumulative IRF: AMD response to a +1σ NVDA shock")
    md.append("(orthogonalized via Cholesky; ordering [AMD, NVDA, SOX]; 95% MC bootstrap CIs, 500 reps)")
    md.append("")
    md.append("| Day | AMD cum. response (%) | 95% CI lower | 95% CI upper |")
    md.append("|---:|---:|---:|---:|")
    for d in [0, 1, 2, 3, 5, 10, 15, 20]:
        md.append(f"| {d} | {amd_resp[d]:+.3f} | {amd_lo[d]:+.3f} | {amd_hi[d]:+.3f} |")
    md.append("")

    md.append("## Headline")
    # decide based on day-1 IRF
    sig_at_1 = (amd_lo[1] > 0) or (amd_hi[1] < 0)
    sig_at_5 = (amd_lo[5] > 0) or (amd_hi[5] < 0)
    md.append(
        f"- Day-1 cumulative AMD response to +1σ NVDA shock: **{amd_resp[1]:+.2f}%** "
        f"(95% CI [{amd_lo[1]:+.2f}, {amd_hi[1]:+.2f}]) — "
        f"{'significant' if sig_at_1 else 'not significant'}."
    )
    md.append(
        f"- Day-5 cumulative: **{amd_resp[5]:+.2f}%** "
        f"(95% CI [{amd_lo[5]:+.2f}, {amd_hi[5]:+.2f}]) — "
        f"{'significant' if sig_at_5 else 'not significant'}."
    )
    md.append(
        f"- Day-20 cumulative: **{amd_resp[20]:+.2f}%** "
        f"(95% CI [{amd_lo[20]:+.2f}, {amd_hi[20]:+.2f}])."
    )
    md.append("")
    md.append("Interpretation note: AMD listed first in the Cholesky ordering, so the day-0 NVDA→AMD "
              "response is constrained to zero (any contemporaneous co-movement is attributed to AMD). "
              "Day-1 onward captures the *lagged* spillover only.")

    out = CLEAN / "PHASE4A_RESULTS.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nWrote: {out}")


if __name__ == "__main__":
    main()
