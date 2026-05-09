# Colab Phase 4e — TimesFM zero-shot forecast

Run this on Google Colab with a free **T4 GPU** (4 GB VRAM is borderline; T4's 16 GB is plenty).

## Steps

1. Open https://colab.research.google.com → New notebook.
2. **Runtime → Change runtime type → GPU (T4)**.
3. Run this in the first cell:

   ```python
   !pip install -q "timesfm[torch]" pandas pyarrow scipy
   ```

4. Upload the input files:

   ```python
   from google.colab import files
   files.upload()
   ```

   Upload these two from your local `data/clean/` folder:
   - `analysis_panel.parquet`
   - `event_dates_nvda.csv`

5. Paste the entire contents of `phase4e_timesfm_colab.py` (skip the docstring at the top) into a new cell and run.
6. The cell will:
   - download `google/timesfm-2.0-500m-pytorch` (~2 GB, takes ~2 min)
   - run inference on all 11 events (~1 min)
   - print a markdown results table
   - download `phase4e_timesfm_per_event.csv` to your local machine

7. Save the printed markdown as `data/clean/PHASE4E_RESULTS.md` and drop the downloaded CSV into `data/clean/`.

## What success looks like

If TimesFM's MASE is `~1.0` (≈ Chronos and SSM), it's a **clean negative result** that confirms our finding: AMD daily returns are unforecastable, even by a 500M-param frontier foundation model.

If TimesFM's MASE is `< 0.95`, that's surprising and worth investigating — flag immediately.

If installation fails, the fallback is to skip Phase 4e and report only Phase 4a/4b/4c/4d. The narrative doesn't depend on it.
