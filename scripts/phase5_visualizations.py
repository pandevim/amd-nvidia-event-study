"""
Phase 5: Generate the figures for the report.

Produces 6 publication-ready figures in figures/:
  fig1_event_window_table.png       — Phase 2 CARs heatmap (table-as-figure)
  fig2_h100_catchup.png             — H100 launch + 252-day AMD vs NVDA cumulative
  fig3_h2_scatter.png               — AMD vs NVDA long-horizon returns scatter, regime-colored
  fig4_corr_heatmap.png             — AMD vs all tickers/macro across horizons
  fig5_marketcap_overlay.png        — AMD vs NVDA market cap, log scale, with launch lines
  fig6_timesfm_forecasts.png        — TimesFM forecast vs actual for the 11 events

Bloomberg-native figures (TRA, SPLC, GF) are screenshots and not produced here.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
FIGS = ROOT / "figures"
FIGS.mkdir(exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "font.family": "sans-serif",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})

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

REGIME_COLOR = {"AI/Datacenter": "#c0392b", "Architecture": "#2980b9"}


def short_name(s: str) -> str:
    """Compact event name for axis labels."""
    return (s.replace(" Architecture", "")
             .replace(" / P100 (GTC)", " (P100)")
             .replace(" / V100 (GTC)", " (V100)")
             .replace(" / A100", " (A100)")
             .replace(" / H100", " (H100)")
             .replace(" / GB300 (GTC)", " (GB300)")
             .replace(" Unveil (CES)", " (CES)")
             .replace(" Refresh", "")
             .replace(" (SIGGRAPH)", "")
             .replace(" / GTC 2026 Keynote", " (GTC26)"))


# ---------------------------------------------------------------------------
# Fig 1: Event window CAR heatmap-as-table
# ---------------------------------------------------------------------------
def fig1_event_window_table() -> None:
    cars = pd.read_csv(CLEAN / "phase2_event_cars.csv")
    cars["regime"] = cars["event_name"].map(REGIMES)
    cars["short"] = cars["event_name"].map(short_name)
    cars = cars.sort_values("event_date").reset_index(drop=True)

    cols = ["AR_0", "CAR[0,+1]", "CAR[0,+3]", "CAR[0,+5]", "CAR[0,+10]"]
    M = cars[cols].to_numpy() * 100  # %

    fig, ax = plt.subplots(figsize=(9, 5.5))
    vmax = float(np.max(np.abs(M)))
    im = ax.imshow(M, cmap="RdYlGn", vmin=-vmax, vmax=vmax, aspect="auto")
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols)
    ax.set_yticks(range(len(cars)))
    ax.set_yticklabels([f"{s}  ·  {d}" for s, d in zip(cars["short"], cars["event_date"])])
    # Color tick labels by regime
    for tick, regime in zip(ax.get_yticklabels(), cars["regime"]):
        tick.set_color(REGIME_COLOR[regime])
    ax.grid(False)
    for i in range(len(cars)):
        for j, c in enumerate(cols):
            v = M[i, j]
            ax.text(j, i, f"{v:+.1f}%", ha="center", va="center",
                    fontsize=9, color="black" if abs(v) < vmax * 0.5 else "white")
    ax.set_title("AMD abnormal returns around NVDA product launches\n"
                 "(market-model residuals; rows colored by regime: red = AI/DC, blue = Architecture)")
    plt.colorbar(im, ax=ax, label="abnormal return (%)", shrink=0.7)
    fig.savefig(FIGS / "fig1_event_window_table.png")
    plt.close(fig)
    print("✓ fig1_event_window_table.png")


# ---------------------------------------------------------------------------
# Fig 2: H100 launch — AMD vs NVDA cumulative, both indexed to 100
# ---------------------------------------------------------------------------
def fig2_h100_catchup() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    ev_date = pd.Timestamp("2022-03-22")
    pos = int(panel.index[panel["Date"] == ev_date][0])
    end = min(pos + 252, len(panel) - 1)
    sub = panel.iloc[pos:end + 1].copy()
    sub["amd_idx"] = 100 * np.exp(sub["ret_AMD"].cumsum().fillna(0))
    sub["nvda_idx"] = 100 * np.exp(sub["ret_NVDA"].cumsum().fillna(0))
    sub["sox_idx"] = 100 * np.exp(sub["ret_SOX"].cumsum().fillna(0))
    sub["t"] = range(len(sub))

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(sub["t"], sub["amd_idx"], color="#c0392b", lw=2, label="AMD")
    ax.plot(sub["t"], sub["nvda_idx"], color="#27ae60", lw=2, label="NVDA")
    ax.plot(sub["t"], sub["sox_idx"], color="#7f8c8d", lw=1.5, ls="--", label="SOX")
    ax.axhline(100, color="black", lw=0.6, alpha=0.4)
    ax.axvline(0, color="black", lw=0.6, alpha=0.4)
    for d, lbl in [(63, "+3M"), (126, "+6M"), (252, "+12M")]:
        if d <= len(sub):
            ax.axvline(d, color="black", lw=0.4, ls=":", alpha=0.5)
            ax.text(d, ax.get_ylim()[1] * 0.96, lbl, ha="center", fontsize=8, alpha=0.7)
    ax.set_xlabel("Trading days from H100 launch (2022-03-22)")
    ax.set_ylabel("Cumulative return, indexed to 100")
    ax.set_title("AMD ‘catch-up’ around the H100 launch — both stocks fall together,\n"
                 "AMD lags NVDA's recovery, but both ride the SOX curve")
    ax.legend(loc="best", frameon=False)
    fig.savefig(FIGS / "fig2_h100_catchup.png")
    plt.close(fig)
    print("✓ fig2_h100_catchup.png")


# ---------------------------------------------------------------------------
# Fig 3: H2 scatter — AMD long-horizon returns vs NVDA, regime-colored
# ---------------------------------------------------------------------------
def fig3_h2_scatter() -> None:
    df = pd.read_csv(CLEAN / "phase3_long_returns.csv")
    df["regime"] = df["event_name"].map(REGIMES)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), sharey=True)
    for ax, h in zip(axes, ["3M", "6M", "12M"]):
        sub = df[df["horizon"] == h]
        for regime, color in REGIME_COLOR.items():
            s = sub[sub["regime"] == regime]
            ax.scatter(s["r_NVDA"] * 100, s["r_AMD"] * 100,
                       c=color, s=80, alpha=0.85, edgecolors="white", linewidths=1.2, label=regime)
        # OLS line
        x = sub["r_NVDA"].to_numpy() * 100
        y = sub["r_AMD"].to_numpy() * 100
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() >= 3:
            b1, b0 = np.polyfit(x[ok], y[ok], 1)
            xs = np.linspace(x[ok].min(), x[ok].max(), 50)
            ax.plot(xs, b0 + b1 * xs, color="black", lw=1.2, alpha=0.6)
            r = np.corrcoef(x[ok], y[ok])[0, 1]
            ax.text(0.04, 0.94,
                    f"β = {b1:+.2f}\nR² = {r**2:.2f}\nn = {ok.sum()}",
                    transform=ax.transAxes, va="top", fontsize=9,
                    bbox=dict(facecolor="white", edgecolor="lightgrey", boxstyle="round,pad=0.3"))
        ax.axhline(0, color="black", lw=0.5, alpha=0.4)
        ax.axvline(0, color="black", lw=0.5, alpha=0.4)
        ax.set_title(f"{h} cumulative")
        ax.set_xlabel("NVDA cumulative return (%)")
        if h == "3M":
            ax.set_ylabel("AMD cumulative return (%)")
    axes[0].legend(loc="lower right", frameon=False, fontsize=8)
    fig.suptitle("Long-horizon AMD vs NVDA cumulative returns after each NVDA launch\n"
                 "(catch-up exists at 3-6M but fades by 12M)",
                 y=1.03, fontsize=12)
    fig.savefig(FIGS / "fig3_h2_scatter.png")
    plt.close(fig)
    print("✓ fig3_h2_scatter.png")


# ---------------------------------------------------------------------------
# Fig 4: AMD correlation heatmap across horizons
# ---------------------------------------------------------------------------
def fig4_corr_heatmap() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    sector = pd.read_csv(CLEAN / "sector_etfs_hyperscalers.csv")
    sector["Date"] = pd.to_datetime(sector["Date"])
    macro = pd.read_csv(CLEAN / "macro_crossasset.csv")
    macro["Date"] = pd.to_datetime(macro["Date"])

    keep = panel[["Date", "ret_AMD", "ret_NVDA", "ret_INTC", "ret_SOX", "ret_SPX"]]
    # Add a few hyperscalers and macro vars (compute returns for hyperscalers)
    extras = sector[["Date", "MSFT PX_LAST_ADJ", "META PX_LAST_ADJ", "GOOGL PX_LAST_ADJ"]].copy()
    for col in ["MSFT PX_LAST_ADJ", "META PX_LAST_ADJ", "GOOGL PX_LAST_ADJ"]:
        extras[f"ret_{col.split()[0]}"] = np.log(extras[col] / extras[col].shift(1))
    extras = extras.drop(columns=[c for c in extras.columns if "PX_LAST_ADJ" in c])

    macro_keep = macro[["Date", "VIX", "10Y Yield", "USD Index"]].copy()
    for c in ["VIX", "10Y Yield", "USD Index"]:
        macro_keep[f"d_{c}"] = macro_keep[c].diff()
    macro_keep = macro_keep.drop(columns=["VIX", "10Y Yield", "USD Index"])

    df = keep.merge(extras, on="Date", how="left").merge(macro_keep, on="Date", how="left")
    cols = [c for c in df.columns if c != "Date" and c != "ret_AMD"]

    horizons = [1, 5, 20, 60, 252]
    M = np.zeros((len(cols), len(horizons)))
    for j, h in enumerate(horizons):
        for i, c in enumerate(cols):
            x = df["ret_AMD"].rolling(h).sum()
            y = df[c].rolling(h).sum()
            M[i, j] = x.corr(y)

    fig, ax = plt.subplots(figsize=(7, 7))
    im = ax.imshow(M, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(horizons))); ax.set_xticklabels([f"{h}D" for h in horizons])
    ax.set_yticks(range(len(cols)))
    ax.set_yticklabels([c.replace("ret_", "").replace("d_", "Δ") for c in cols])
    ax.grid(False)
    for i in range(len(cols)):
        for j in range(len(horizons)):
            ax.text(j, i, f"{M[i, j]:+.2f}", ha="center", va="center",
                    fontsize=9, color="black" if abs(M[i, j]) < 0.5 else "white")
    plt.colorbar(im, ax=ax, label="correlation with AMD returns", shrink=0.7)
    ax.set_title("Correlation of AMD returns with peers and macro factors\n"
                 "across cumulative horizons (1D to 252D)")
    fig.savefig(FIGS / "fig4_corr_heatmap.png")
    plt.close(fig)
    print("✓ fig4_corr_heatmap.png")


# ---------------------------------------------------------------------------
# Fig 5: Market cap overlay — AMD vs NVDA, log scale, launch lines
# ---------------------------------------------------------------------------
def fig5_marketcap_overlay() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    core = pd.read_csv(CLEAN / "core_prices_2010_2026.csv")
    core["Date"] = pd.to_datetime(core["Date"])
    # market cap = shares out × price
    core["AMD MCAP"] = core["AMD EQY_SH_OUT"] * core["AMD PX_LAST"] / 1e3   # $B
    core["NVDA MCAP"] = core["NVDA EQY_SH_OUT"] * core["NVDA PX_LAST"] / 1e3

    events = pd.read_csv(CLEAN / "event_dates_nvda.csv")
    events["Date"] = pd.to_datetime(events["Date"])
    launches = events[events["Event Type"] == "Product Launch"]

    sub = core[core["Date"] >= "2016-01-01"].copy()
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(sub["Date"], sub["AMD MCAP"], color="#c0392b", lw=2.0, label="AMD market cap")
    ax.plot(sub["Date"], sub["NVDA MCAP"], color="#27ae60", lw=2.0, label="NVDA market cap")
    ax.set_yscale("log")
    ax.set_ylabel("Market cap (USD billions, log scale)")

    # Bolder, labeled launch lines. Stagger label heights so they don't collide.
    ymin, ymax = ax.get_ylim()
    label_levels = [ymax * 0.82, ymax * 0.55, ymax * 0.37]
    for idx, (_, ev) in enumerate(launches.iterrows()):
        regime = REGIMES[ev["Event Name"]]
        c = REGIME_COLOR[regime]
        ax.axvline(ev["Date"], color=c, lw=1.4, alpha=0.7, ls="--")
        # short label above the axis
        label = short_name(ev["Event Name"])
        y_label = label_levels[idx % len(label_levels)]
        ax.annotate(label, xy=(ev["Date"], y_label), xytext=(3, 0),
                    textcoords="offset points",
                    rotation=90, fontsize=7.5, color=c, va="center", alpha=0.85)

    # Two-block legend: stocks + regime key
    line_handles = ax.get_lines()[:2]
    from matplotlib.lines import Line2D
    regime_handles = [
        Line2D([0], [0], color=REGIME_COLOR["AI/Datacenter"], ls="--", lw=1.6, label="AI/Datacenter launch"),
        Line2D([0], [0], color=REGIME_COLOR["Architecture"], ls="--", lw=1.6, label="Architecture launch"),
    ]
    leg1 = ax.legend(handles=line_handles, loc="upper left", frameon=False)
    ax.add_artist(leg1)
    ax.legend(handles=regime_handles, loc="lower right", frameon=True,
              framealpha=0.92, edgecolor="lightgrey", fontsize=9)

    ax.set_title("AMD vs NVDA market capitalization, 2016–2026\n"
                 "with NVDA product launches marked by regime")
    fig.savefig(FIGS / "fig5_marketcap_overlay.png")
    plt.close(fig)
    print("✓ fig5_marketcap_overlay.png")


# ---------------------------------------------------------------------------
# Fig 6: TimesFM forecast vs actual, 11-event grid
# ---------------------------------------------------------------------------
def fig6_timesfm_forecasts() -> None:
    """Per-step expanding-cone fan chart if per-step CSV is available;
    otherwise fall back to the per-event rectangle band.
    """
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    tf = pd.read_csv(CLEAN / "phase4e_timesfm_per_event.csv")
    per_step_path = CLEAN / "phase4e_timesfm_per_step.csv"
    has_per_step = per_step_path.exists()
    per_step = pd.read_csv(per_step_path) if has_per_step else None

    events = pd.read_csv(CLEAN / "event_dates_nvda.csv")
    events["Date"] = pd.to_datetime(events["Date"])
    launches = events[events["Event Type"] == "Product Launch"].sort_values("Date").reset_index(drop=True)

    n = len(launches)
    cols = 4
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(13, 2.5 * rows), sharey=True)
    axes = axes.flatten()

    for i, (_, ev) in enumerate(launches.iterrows()):
        ax = axes[i]
        ev_date = ev["Date"]
        regime = REGIMES[ev["Event Name"]]
        ev_pos_arr = panel.index[panel["Date"] == ev_date]
        if len(ev_pos_arr) == 0:
            ax.set_visible(False); continue
        pos = int(ev_pos_arr[0])
        h_used = int(tf[tf["event_date"] == str(ev_date.date())]["h_used"].iloc[0])
        actual = panel["ret_AMD"].iloc[pos + 1:pos + 1 + h_used].cumsum().to_numpy() * 100
        x = np.arange(1, h_used + 1)
        ax.plot(x, actual, color="black", lw=1.6, label="actual")

        if has_per_step:
            sub = per_step[per_step["event_date"] == str(ev_date.date())].sort_values("step")
            ax.fill_between(sub["step"], sub["q05_cum_pct"], sub["q95_cum_pct"],
                            color=REGIME_COLOR[regime], alpha=0.20, label="TimesFM 80% band")
            ax.plot(sub["step"], sub["median_cum_pct"],
                    color=REGIME_COLOR[regime], lw=1.2, ls="--", alpha=0.85, label="TimesFM median")
        else:
            cum_med = float(tf[tf["event_date"] == str(ev_date.date())]["cum_median_pct"].iloc[0])
            cum_lo = float(tf[tf["event_date"] == str(ev_date.date())]["cum_lo_pct"].iloc[0])
            cum_hi = float(tf[tf["event_date"] == str(ev_date.date())]["cum_hi_pct"].iloc[0])
            ax.fill_between([1, h_used], [cum_lo, cum_lo], [cum_hi, cum_hi],
                            color=REGIME_COLOR[regime], alpha=0.18, label="TimesFM 80% band (cum.)")
            ax.axhline(cum_med, color=REGIME_COLOR[regime], lw=1, ls="--", alpha=0.7, label="TimesFM median (cum.)")

        ax.axhline(0, color="grey", lw=0.5, alpha=0.5)
        ax.set_title(f"{short_name(ev['Event Name'])}\n{ev_date.date()}", fontsize=9)
        ax.set_xlabel("days after event"); ax.set_ylabel("cum. return %")
    # turn off any extra axes
    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
    subtitle = "expanding-cone bands" if has_per_step else "per-event cumulative bands"
    fig.suptitle("TimesFM-2.0 (500M) zero-shot forecasts vs actual AMD cumulative returns\n"
                 f"Mean MASE = 1.006 — the model never predicts a drawdown ({subtitle})",
                 y=1.01, fontsize=12)
    plt.tight_layout()
    fig.savefig(FIGS / "fig6_timesfm_forecasts.png")
    plt.close(fig)
    print(f"✓ fig6_timesfm_forecasts.png  ({'per-step cone' if has_per_step else 'fallback rectangle'})")


def main() -> None:
    fig1_event_window_table()
    fig2_h100_catchup()
    fig3_h2_scatter()
    fig4_corr_heatmap()
    fig5_marketcap_overlay()
    fig6_timesfm_forecasts()
    print(f"\nAll figures written to {FIGS}/")


if __name__ == "__main__":
    main()
