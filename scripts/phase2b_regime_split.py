"""
Phase 2b: Regime-split rerun of the H1 event study.

Splits the 11 NVDA product launches into two regimes:
  - AI / Datacenter  : launches where AMD is the direct competitive loser
                       in the AI accelerator market
  - Architecture     : architecture reveals (often consumer / mixed-use)
                       where AMD often benefits from sector hype

Reads phase2_event_cars.csv (already computed) and re-runs the
mean-CAR / t-test / sign-test machinery on each subset.

Output: data/clean/PHASE2B_REGIME_RESULTS.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"

# Regime classification — see PHASE2B_RESULTS.md for justification.
REGIMES = {
    "Pascal Architecture / P100 (GTC)":     "Architecture",   # P100 was first datacenter GPU but pre-AI-boom; AMD had no competing product
    "Volta Architecture / V100 (GTC)":      "Architecture",   # V100 is technically AI but pre-ChatGPT, AMD irrelevant in AI yet
    "Turing Architecture (SIGGRAPH)":       "Architecture",   # Consumer RTX, ray-tracing reveal
    "Ampere Architecture / A100":           "AI/Datacenter",  # A100 = first true AI-boom datacenter chip
    "Hopper Architecture / H100":           "AI/Datacenter",  # H100 = the canonical AI inflection
    "Ada Lovelace Architecture":            "Architecture",   # RTX 40 series, consumer-led
    "Hopper H200 Refresh":                  "AI/Datacenter",
    "Blackwell B200 Architecture":          "AI/Datacenter",
    "Blackwell Ultra / GB300 (GTC)":        "AI/Datacenter",
    "Rubin Architecture Unveil (CES)":      "AI/Datacenter",
    "Vera Rubin / GTC 2026 Keynote":        "AI/Datacenter",
}

WINDOWS = ["CAR[0,+1]", "CAR[0,+3]", "CAR[0,+5]", "CAR[0,+10]"]


def test_subset(x: np.ndarray) -> dict:
    n = len(x)
    if n < 2:
        return {"n": n, "mean": float("nan"), "sd": float("nan"),
                "t": float("nan"), "p_two": float("nan"),
                "p_one_neg": float("nan"), "sign_p": float("nan")}
    mean = float(x.mean())
    sd = float(x.std(ddof=1))
    t = mean / (sd / np.sqrt(n))
    p_two = 2 * (1 - stats.t.cdf(abs(t), df=n - 1))
    p_one_neg = stats.t.cdf(t, df=n - 1)
    n_neg = int((x < 0).sum())
    sign_p = stats.binomtest(n_neg, n=n, p=0.5, alternative="greater").pvalue
    return {"n": n, "mean": mean, "sd": sd, "t": float(t),
            "p_two": float(p_two), "p_one_neg": float(p_one_neg),
            "sign_p": float(sign_p)}


def main() -> None:
    cars = pd.read_csv(CLEAN / "phase2_event_cars.csv")
    cars["regime"] = cars["event_name"].map(REGIMES)

    if cars["regime"].isna().any():
        unmapped = cars[cars["regime"].isna()]["event_name"].tolist()
        raise SystemExit(f"Unmapped events: {unmapped}")

    md = ["# Phase 2b — Regime-Split Event Study (refines H1)", ""]
    md.append("## Regime classification")
    md.append("")
    md.append("| Event | Date | Regime |")
    md.append("|---|---|---|")
    for _, r in cars.sort_values("event_date").iterrows():
        md.append(f"| {r['event_name']} | {r['event_date']} | {r['regime']} |")
    md.append("")
    md.append(
        "**Classification rationale:** the **AI/Datacenter** regime captures launches where "
        "AMD has a direct competing accelerator (Instinct MI series) and where the launch "
        "explicitly targets AI/HPC datacenter customers — i.e., events where NVIDIA news "
        "should plausibly hurt AMD's competitive position. The **Architecture** regime captures "
        "broader architecture reveals or consumer-focused launches that often spark "
        "sector-wide GPU enthusiasm without directly threatening AMD's revenue line."
    )
    md.append("")

    # --- Per-regime tables --------------------------------------------------
    for regime in ["AI/Datacenter", "Architecture"]:
        sub = cars[cars["regime"] == regime]
        md.append(f"## {regime}  (N = {len(sub)})")
        md.append("")
        md.append("Events:")
        for _, r in sub.sort_values("event_date").iterrows():
            md.append(f"- {r['event_date']}  {r['event_name']}")
        md.append("")
        md.append("| Window | N | Mean CAR | Std | t-stat | p (one-sided, < 0) | Sign test p (< 0) | Verdict @ 5% |")
        md.append("|---|---:|---:|---:|---:|---:|---:|---|")
        for col in WINDOWS:
            x = sub[col].dropna().to_numpy()
            res = test_subset(x)
            verdict = "✓ reject H0 in H1's favor" if res["p_one_neg"] < 0.05 else "✗ cannot reject H0"
            md.append(
                f"| {col} | {res['n']} | {res['mean']*100:+.2f}% | {res['sd']*100:.2f}% | "
                f"{res['t']:+.2f} | {res['p_one_neg']:.3f} | {res['sign_p']:.3f} | {verdict} |"
            )
        md.append("")

    # --- Two-sample test: is AI/Datacenter mean materially below Architecture mean? ---
    md.append("## Cross-regime comparison (Welch t-test, AI/DC < Architecture)")
    md.append("")
    md.append("If AI/DC events are systematically more negative than Architecture events, "
              "this is evidence that the regime split is meaningful (not just data dredging).")
    md.append("")
    md.append("| Window | Mean(AI/DC) | Mean(Arch) | Δ | Welch t | p (one-sided AI<Arch) |")
    md.append("|---|---:|---:|---:|---:|---:|")
    for col in WINDOWS:
        ai = cars[cars["regime"] == "AI/Datacenter"][col].dropna().to_numpy()
        ar = cars[cars["regime"] == "Architecture"][col].dropna().to_numpy()
        t_stat, p_two = stats.ttest_ind(ai, ar, equal_var=False)
        # one-sided: AI < Arch  →  p_two/2 if t<0 else 1-p_two/2
        p_one = p_two / 2 if t_stat < 0 else 1 - p_two / 2
        md.append(
            f"| {col} | {ai.mean()*100:+.2f}% | {ar.mean()*100:+.2f}% | "
            f"{(ai.mean() - ar.mean())*100:+.2f}% | {t_stat:+.2f} | {p_one:.3f} |"
        )
    md.append("")
    md.append("> Note: with N=7 vs N=4 the cross-regime test has very low power. "
              "Treat directional evidence as suggestive, not conclusive.")

    out = CLEAN / "PHASE2B_REGIME_RESULTS.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nWrote: {out}")


if __name__ == "__main__":
    main()
