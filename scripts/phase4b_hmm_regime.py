"""
Phase 4b: HMM regime detection on AMD–NVDA spread returns.

Fits a 2-state Gaussian HMM on  spread_t = ret_AMD - ret_NVDA,
which directly measures the rotation between the two stocks.

  - State 0 : "AMD-leading" / "AMD-catchup"   (positive mean spread)
  - State 1 : "NVDA-leading" / "AMD-pressure" (negative mean spread)

Then check what the dominant state is in each NVDA event window.
If our Phase 2b hand-coded split was real signal, AI/Datacenter event
windows should be disproportionately in the NVDA-leading state.

Output: data/clean/PHASE4B_RESULTS.md
        data/clean/phase4b_state_path.csv
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"

WINDOW_DAYS = 11   # [0, +10] event window — same as Phase 2

# Same regime labels as Phase 2b
REGIMES = {
    "Pascal Architecture / P100 (GTC)":     "Architecture",
    "Volta Architecture / V100 (GTC)":      "Architecture",
    "Turing Architecture (SIGGRAPH)":       "Architecture",
    "Ampere Architecture / A100":           "AI/Datacenter",
    "Hopper Architecture / H100":           "AI/Datacenter",
    "Ada Lovelace Architecture":            "Architecture",
    "Hopper H200 Refresh":                  "AI/Datacenter",
    "Blackwell B200 Architecture":          "AI/Datacenter",
    "Blackwell Ultra / GB300 (GTC)":        "AI/Datacenter",
    "Rubin Architecture Unveil (CES)":      "AI/Datacenter",
    "Vera Rubin / GTC 2026 Keynote":        "AI/Datacenter",
}


def main() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    df = panel[["Date", "ret_AMD", "ret_NVDA", "ret_SOX"]].dropna().reset_index(drop=True)
    df["spread"] = df["ret_AMD"] - df["ret_NVDA"]

    X = df["spread"].to_numpy().reshape(-1, 1)

    # Try N=2 and N=3
    md = ["# Phase 4b — HMM Regime Detection on AMD–NVDA Spread", ""]
    md.append(f"Sample: {len(df)} business days. Spread = r_AMD − r_NVDA (positive = AMD outperforming).")
    md.append("")

    results = {}
    for n_states in [2, 3]:
        hmm = GaussianHMM(n_components=n_states, covariance_type="full",
                          n_iter=200, random_state=42, tol=1e-4)
        hmm.fit(X)
        states = hmm.predict(X)
        log_lik = hmm.score(X)

        # Order states by mean spread, ascending
        means = np.array([float(hmm.means_[i, 0]) for i in range(n_states)])
        order = np.argsort(means)
        # remap state ids so 0 = lowest mean spread (NVDA-leading), highest = AMD-leading
        remap = {old: new for new, old in enumerate(order)}
        states_remapped = np.array([remap[s] for s in states])
        means_sorted = means[order] * 100      # daily %
        vols_sorted = np.sqrt([float(hmm.covars_[i, 0, 0]) for i in order]) * 100

        # State frequencies
        unique, counts = np.unique(states_remapped, return_counts=True)
        freqs = counts / counts.sum()

        results[n_states] = {
            "log_lik": log_lik,
            "n_params": n_states * 2 + n_states * (n_states - 1),  # means + vars + transitions
            "states": states_remapped,
            "means_sorted_pct": means_sorted,
            "vols_sorted_pct": vols_sorted,
            "freqs": freqs,
            "trans_mat": hmm.transmat_[order][:, order],
        }

        md.append(f"## N = {n_states} states")
        md.append("")
        md.append("| State | Mean spread (% / day) | Vol (% / day) | Frequency |")
        md.append("|---:|---:|---:|---:|")
        labels = ["NVDA-leading", "Mid", "AMD-leading"] if n_states == 3 else ["NVDA-leading", "AMD-leading"]
        for i in range(n_states):
            md.append(f"| {labels[i]} (s{i}) | {means_sorted[i]:+.3f} | {vols_sorted[i]:.3f} | {freqs[i]:.1%} |")
        md.append("")
        md.append("Transition matrix (rows = from, cols = to):")
        md.append("")
        header = "| from \\ to | " + " | ".join(labels) + " |"
        md.append(header)
        md.append("|" + "---|" * (n_states + 1))
        for i in range(n_states):
            row = f"| {labels[i]} | " + " | ".join(f"{x:.3f}" for x in results[n_states]["trans_mat"][i]) + " |"
            md.append(row)
        md.append("")
        # Persistence (diagonal)
        diag = np.diag(results[n_states]["trans_mat"])
        avg_persist = 1 / (1 - diag)
        md.append("Expected duration in each state (1/(1-self-transition)):")
        for i in range(n_states):
            md.append(f"- {labels[i]}: {avg_persist[i]:.1f} days")
        md.append("")

    # --- Use N=2 for event-window analysis --------------------------------
    df["state2"] = results[2]["states"]
    df.to_csv(CLEAN / "phase4b_state_path.csv", index=False)

    md.append("## Event-window dominant state (N=2 HMM)")
    md.append(f"Window = [0, +{WINDOW_DAYS-1}] trading days, same as Phase 2.")
    md.append("State 0 = NVDA-leading (AMD pressure); State 1 = AMD-leading.")
    md.append("If Phase 2b's hand-coded regime split is real, AI/Datacenter events should sit "
              "more often in State 0 than Architecture events.")
    md.append("")

    events = pd.read_csv(CLEAN / "event_dates_nvda.csv")
    events["Date"] = pd.to_datetime(events["Date"])
    launches = events[events["Event Type"] == "Product Launch"].sort_values("Date").reset_index(drop=True)

    rows = []
    for _, ev in launches.iterrows():
        ev_pos_arr = df.index[df["Date"] == ev["Date"]]
        if len(ev_pos_arr) == 0:
            continue
        pos = int(ev_pos_arr[0])
        win = df.iloc[pos:pos + WINDOW_DAYS]
        n_state0 = int((win["state2"] == 0).sum())
        n_state1 = int((win["state2"] == 1).sum())
        rows.append({
            "event_date": ev["Date"].date(),
            "event_name": ev["Event Name"],
            "regime_handcoded": REGIMES[ev["Event Name"]],
            "days_state0_NVDA_leading": n_state0,
            "days_state1_AMD_leading": n_state1,
            "dominant_state": "NVDA-leading" if n_state0 > n_state1 else "AMD-leading",
        })
    ev_df = pd.DataFrame(rows)

    md.append("| Event | Date | Hand-coded regime | Days State-0 (NVDA-lead) | Days State-1 (AMD-lead) | Dominant |")
    md.append("|---|---|---|---:|---:|---|")
    for _, r in ev_df.iterrows():
        md.append(
            f"| {r['event_name']} | {r['event_date']} | {r['regime_handcoded']} | "
            f"{r['days_state0_NVDA_leading']} | {r['days_state1_AMD_leading']} | {r['dominant_state']} |"
        )
    md.append("")

    # Cross-tab
    ct = pd.crosstab(ev_df["regime_handcoded"], ev_df["dominant_state"])
    md.append("## Cross-tab: hand-coded regime vs HMM dominant state")
    md.append("")
    md.append("| Hand-coded regime | NVDA-leading dominant | AMD-leading dominant |")
    md.append("|---|---:|---:|")
    for r in ct.index:
        nvda_lead = int(ct.loc[r, "NVDA-leading"]) if "NVDA-leading" in ct.columns else 0
        amd_lead = int(ct.loc[r, "AMD-leading"]) if "AMD-leading" in ct.columns else 0
        md.append(f"| {r} | {nvda_lead} | {amd_lead} |")
    md.append("")

    md.append("## Headline")
    md.append(f"- Mean event-window days in NVDA-leading state, AI/DC: "
              f"**{ev_df[ev_df['regime_handcoded']=='AI/Datacenter']['days_state0_NVDA_leading'].mean():.1f}** / {WINDOW_DAYS}")
    md.append(f"- Mean event-window days in NVDA-leading state, Architecture: "
              f"**{ev_df[ev_df['regime_handcoded']=='Architecture']['days_state0_NVDA_leading'].mean():.1f}** / {WINDOW_DAYS}")
    md.append("- Higher number → more days where AMD lagged NVDA. "
              "If AI/DC > Architecture, the HMM corroborates the hand-coded regime split.")

    out = CLEAN / "PHASE4B_RESULTS.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nWrote: {out}")


if __name__ == "__main__":
    main()
