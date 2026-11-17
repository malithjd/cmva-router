# P1 router — original notebook outputs (Colab, 2026-11-12)

Evidence for D-008…D-011. Produced by the Colab run of the Phase 1 notebook: DeBERTa-v3-base, batch 32, 10 epochs, LR 1e-5, seed 42, data `MIC_dataset_processed.csv` (95,215 rows, 35,035 questions).

| File | What |
|---|---|
| `results.csv` | Classification metrics, dev + test: prior, TF-IDF, DeBERTa, DeBERTa + temperature |
| `k_policies.csv` | Set-F1 for top-1 / top-2 / threshold / entropy, dev + test |
| `calibration.png` | Reliability curve on test, before and after temperature scaling |
| `history.csv` | Per-epoch train loss and dev soft-BCE (best epoch 4), copied from the run's printed history |

Paired bootstrap on test (2,000 resamples, run in the same session): DeBERTa + temp − TF-IDF macro-F1 +0.027 [+0.017, +0.039]; threshold − top-2 set-F1 +0.024 [+0.017, +0.031].
Dev loss floor (soft-label entropy) 0.2368 vs DeBERTa 0.4761.

The trained model and the per-question predictions from this run were not kept. `make colab-router` rebuilds them with the script version (D-015).
