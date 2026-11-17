# Notebooks

Reference and history. The canonical code is `src/cmva/` + `scripts/`, and every reported number from P2 onwards comes from a script.

| Notebook / folder | What | Status |
|---|---|---|
| `00_data_cleaning.ipynb` | Builds `data/processed/MIC_dataset_processed.csv` from Hugging Face MIC (D-002…D-005) | **Canonical for data** (D-020). Run it with the working folder at the repo root (`.vscode/settings.json` sets `jupyter.notebookFileRoot`) |
| `01_router_mps_attempt.ipynb` | Phase 1 router notebook as run on the Mac (MPS): prior/TF-IDF OK, DeBERTa loss NaN | Evidence for D-019. The successful Colab run's outputs are in `reports/p1_notebook/` |
| `homework_src/` | Earlier homework text-normalization stages (`cleaning.py`, `words.py`, which produced the Sep `*.parquet` files) | Not used by the current pipeline |

If the Colab version of the router notebook (10 epochs, LR 1e-5) is still in Colab or Drive, save it here as `01_router_colab.ipynb`.
