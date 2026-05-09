"""
Phase 4d: Small state-space model on AMD daily returns.

Uses a 1-layer linear-recurrent SSM (S4-flavored, simplified) implemented
in pure PyTorch — no CUDA / Triton / mamba-ssm dependency. Fits on CPU
in a few minutes.

Two variants compared on the same per-event 20-day forecast task as Phase 4c:
  - SSM_AMD     : input = AMD return only
  - SSM_AMD_NVDA: input = [AMD, NVDA] returns

If H2 had been right (NVDA leads AMD), the AMD+NVDA model should win.
Phase 4a already showed Granger NVDA→AMD is null, so the bet here is
the two models will tie — confirming the no-lead-lag finding from a
different angle.

Strict chronological train/val/test split.

Output: data/clean/PHASE4D_RESULTS.md
"""

from __future__ import annotations

import math
import os
from pathlib import Path

os.environ.setdefault("PYTHONHASHSEED", "0")

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

torch.manual_seed(0)
np.random.seed(0)

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"

CONTEXT_LEN = 250
HORIZON = 20
HIDDEN = 16
EPOCHS = 30
LR = 3e-3
BATCH = 64
DEVICE = "cpu"


class TinySSM(nn.Module):
    """Single-layer linear recurrence + MLP head.

    h_t = A * h_{t-1} + B * x_t
    y_t = C * h_t

    A is a learned diagonal (HiPPO-inspired init), keeping the recurrence
    O(T*HIDDEN) and stable on long sequences.
    """
    def __init__(self, input_dim: int, hidden: int = HIDDEN):
        super().__init__()
        # diagonal A in (-1, 1) range via tanh
        self.A_log = nn.Parameter(torch.randn(hidden) * 0.1)
        self.B = nn.Parameter(torch.randn(hidden, input_dim) * 0.1)
        self.C = nn.Parameter(torch.randn(1, hidden) * 0.1)
        self.head = nn.Linear(hidden, 1)

    def roll(self, x: torch.Tensor) -> torch.Tensor:
        """Roll forward through the sequence. x: (B, T, D). returns last hidden (B, H)."""
        B, T, D = x.shape
        A = torch.tanh(self.A_log)         # (H,)
        h = torch.zeros(B, A.shape[0], device=x.device)
        for t in range(T):
            h = A * h + (x[:, t, :] @ self.B.T)
        return h

    def forward(self, x: torch.Tensor, horizon: int) -> torch.Tensor:
        """x: (B, T, D), returns (B, horizon) — autoregressive predictions."""
        B, T, D = x.shape
        A = torch.tanh(self.A_log)
        h = torch.zeros(B, A.shape[0], device=x.device)
        for t in range(T):
            h = A * h + (x[:, t, :] @ self.B.T)
        # Generate horizon outputs using zero-input continuation (free-roll)
        out = []
        for _ in range(horizon):
            y = self.head(h).squeeze(-1)
            out.append(y)
            # treat the predicted return as next input (input dim must match)
            zero_in = torch.zeros(B, D, device=x.device)
            zero_in[:, 0] = y
            h = A * h + (zero_in @ self.B.T)
        return torch.stack(out, dim=1)


def make_windows(returns: np.ndarray, context_len: int, horizon: int):
    """Return (X, Y) where X[i] is the context and Y[i] the next-horizon returns.
    returns: (T, D)  →  X: (N, context_len, D), Y: (N, horizon)
    """
    T = returns.shape[0]
    N = T - context_len - horizon + 1
    if N <= 0:
        return None, None
    X = np.stack([returns[i:i + context_len] for i in range(N)])
    Y = np.stack([returns[i + context_len:i + context_len + horizon, 0] for i in range(N)])
    return X.astype(np.float32), Y.astype(np.float32)


def train_eval(returns: np.ndarray, name: str) -> dict:
    """Train SSM on returns (T, D), report test metrics."""
    T, D = returns.shape
    # 70/15/15 chronological split
    n_train = int(T * 0.70)
    n_val = int(T * 0.15)
    train = returns[:n_train]
    val = returns[n_train:n_train + n_val]
    test = returns[n_train + n_val:]

    Xtr, Ytr = make_windows(train, CONTEXT_LEN, HORIZON)
    Xv, Yv = make_windows(val, CONTEXT_LEN, HORIZON)
    Xte, Yte = make_windows(test, CONTEXT_LEN, HORIZON)

    if Xtr is None or Xv is None or Xte is None:
        raise SystemExit(f"Not enough data for {name}")

    model = TinySSM(input_dim=D).to(DEVICE)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    loss_fn = nn.MSELoss()

    Xtr_t = torch.from_numpy(Xtr).to(DEVICE)
    Ytr_t = torch.from_numpy(Ytr).to(DEVICE)
    Xv_t = torch.from_numpy(Xv).to(DEVICE)
    Yv_t = torch.from_numpy(Yv).to(DEVICE)
    Xte_t = torch.from_numpy(Xte).to(DEVICE)
    Yte_t = torch.from_numpy(Yte).to(DEVICE)

    best_val = float("inf")
    best_state = None
    n_train_w = Xtr_t.shape[0]
    for epoch in range(EPOCHS):
        model.train()
        # mini-batches (we keep this simple; 4K windows fit easily but loop helps regularize)
        idx = torch.randperm(n_train_w)
        train_loss = 0.0
        for s in range(0, n_train_w, BATCH):
            b = idx[s:s + BATCH]
            opt.zero_grad()
            pred = model(Xtr_t[b], horizon=HORIZON)
            loss = loss_fn(pred, Ytr_t[b])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            train_loss += loss.item() * len(b)
        train_loss /= n_train_w

        model.eval()
        with torch.no_grad():
            pred_v = model(Xv_t, horizon=HORIZON)
            val_loss = loss_fn(pred_v, Yv_t).item()
        if val_loss < best_val:
            best_val = val_loss
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        if (epoch + 1) % 5 == 0:
            print(f"  [{name}] epoch {epoch+1:02d}: train={train_loss:.5f} val={val_loss:.5f}")

    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        pred_te = model(Xte_t, horizon=HORIZON).cpu().numpy()
    actual_te = Yte
    mae = float(np.mean(np.abs(actual_te - pred_te)))
    mae_zero = float(np.mean(np.abs(actual_te)))
    mase = mae / mae_zero if mae_zero > 0 else float("nan")
    rmse = float(np.sqrt(np.mean((actual_te - pred_te) ** 2)))

    n_params = sum(p.numel() for p in model.parameters())
    return {
        "name": name, "mae": mae, "mae_zero_baseline": mae_zero,
        "mase_vs_zero": mase, "rmse": rmse,
        "n_params": n_params, "best_val_mse": best_val,
        "n_test_windows": int(Xte_t.shape[0]),
    }


def main() -> None:
    panel = pd.read_parquet(CLEAN / "analysis_panel.parquet").sort_values("Date").reset_index(drop=True)
    df = panel[["Date", "ret_AMD", "ret_NVDA"]].dropna().reset_index(drop=True)

    rets_amd = df[["ret_AMD"]].to_numpy()
    rets_amd_nvda = df[["ret_AMD", "ret_NVDA"]].to_numpy()

    print("Training SSM_AMD ...")
    r1 = train_eval(rets_amd, "SSM_AMD")
    print(f"  result: MASE={r1['mase_vs_zero']:.4f}, RMSE={r1['rmse']:.5f}, params={r1['n_params']}")
    print("Training SSM_AMD_NVDA ...")
    r2 = train_eval(rets_amd_nvda, "SSM_AMD_NVDA")
    print(f"  result: MASE={r2['mase_vs_zero']:.4f}, RMSE={r2['rmse']:.5f}, params={r2['n_params']}")

    md = ["# Phase 4d — Tiny SSM (S4-style) Forecast", ""]
    md.append(f"Architecture: 1-layer linear-recurrent SSM (diagonal A, learned B, C, head). "
              f"Hidden = {HIDDEN}. Context = {CONTEXT_LEN} days, horizon = {HORIZON}.")
    md.append(f"Train/val/test split: 70/15/15 chronological, no shuffling. "
              f"Same return-forecast task as Phase 4c so MASE numbers are comparable.")
    md.append("")
    md.append("## Results")
    md.append("")
    md.append("| Model | Params | Test MAE | Zero MAE | MASE | RMSE | Test windows |")
    md.append("|---|---:|---:|---:|---:|---:|---:|")
    for r in (r1, r2):
        md.append(
            f"| {r['name']} | {r['n_params']} | {r['mae']*100:.3f}% | "
            f"{r['mae_zero_baseline']*100:.3f}% | {r['mase_vs_zero']:.3f} | "
            f"{r['rmse']*100:.3f}% | {r['n_test_windows']} |"
        )
    md.append("")
    delta = r2['mase_vs_zero'] - r1['mase_vs_zero']
    md.append("## Headline")
    md.append(f"- SSM_AMD       MASE: **{r1['mase_vs_zero']:.4f}**")
    md.append(f"- SSM_AMD_NVDA  MASE: **{r2['mase_vs_zero']:.4f}**")
    md.append(f"- Adding NVDA as input changes MASE by **{delta:+.4f}** "
              f"({'NVDA helps' if delta < -0.01 else 'NVDA hurts' if delta > 0.01 else 'NVDA neutral'}).")
    if abs(delta) < 0.01 and r1['mase_vs_zero'] > 0.98:
        md.append("- Both models are at-or-near the zero baseline. Consistent with Phase 4a (no Granger "
                  "causality NVDA→AMD) and Phase 4c (Chronos = zero baseline). The lead-lag relationship "
                  "is genuinely absent.")
    elif r1['mase_vs_zero'] < 0.95 or r2['mase_vs_zero'] < 0.95:
        md.append("- Beats the zero baseline materially — flag for further investigation.")

    out = CLEAN / "PHASE4D_RESULTS.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nWrote: {out}")


if __name__ == "__main__":
    main()
