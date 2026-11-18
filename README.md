# CMVA Router

**Contextual moral value alignment with one router + one LLM call instead of five moral agents + an aggregator.**
Fordham NLP final project (MJ). Baseline: Dognin et al. 2024, *Contextual Moral Value Alignment Through Context-Based Aggregation* (arXiv:2403.12805). Data: Moral Integrity Corpus (MIC).

![CMVA Router pipeline: offline router training, per-question routing to a single generator call, evaluation with two judges and a paired bootstrap, and test results against the 6-call aggregator baseline](docs/diagrams/pipeline.png)

*Full pipeline as of P4 (D-039). Data cleaning is drawn separately under [Data](#data). Editable source: [`docs/diagrams/pipeline.excalidraw`](docs/diagrams/pipeline.excalidraw) (open at excalidraw.com).*

| | Paper (CMVA-GS) | This project |
|---|---|---|
| LLM calls per query | 6 (5 agents + aggregator) | 1 (+ a 184M-parameter classifier) |
| Value selection | All 5 agents always | Router picks 1–3 values per question |

## Status

| Phase | Status |
|---|---|
| P0 data | ✅ 95,215 rows · 35,035 questions (`notebooks/00_data_cleaning.ipynb`) |
| P1 router | ✅ macro-F1 0.556, top-1 0.769, ECE 0.012; G17 +2.4 set-F1 over top-2 (CI excludes 0). Re-run once from the scripts to rebuild the artifacts |
| P2 reward model | ⚠️ gates not passed; general alignment only (D-025). Value-expression model added, all gates passed (D-027) |
| P3 baselines | ✅ generator Ministral-3-8B (D-032); A1 leads on value match (D-033) |
| P4 router pipeline | ✅ no single call matches A1 on value match; router beats always-care; G17 hurts on multi-value questions (D-039) |
| P5 Gen-Z | ⛔ attempted, dropped: generated paraphrases failed the meaning gate (D-043) |
| **P7 beat the paper** | ✅ **test ROUGE-L 0.223 vs CMVA-GS 0.165 (+35%), one LLM call instead of six; all four ROUGE metrics above the paper (D-051)** |
| P6 write-up | ⬜ next |

Full numbers: `docs/RESULTS.md`. Why each choice was made: `docs/DECISIONS.md`.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
make setup                                            # or: pip install -r requirements.txt && pip install -e .
cp .env.example .env                                  # edit paths if needed
# put your cleaned MIC file at data/processed/MIC_dataset_processed.csv
make validate                                         # data checks
make test                                             # unit tests
make router-baselines                                 # prior + TF-IDF on CPU, a few minutes
make colab-smoke && make colab-reward                 # GPU jobs on Colab (docs/COLAB.md)
```

## Layout

```
configs/      YAML settings (base, router, reward, eval, generator)
src/cmva/     data/ · training.py · router/ · reward/ · eval/ (suite R, W, G)
scripts/      validate_data · build_eval_set · train_router · train_reward · evaluate
tools/        colab_job.py — run any script on a Colab GPU via the Colab CLI
tests/        unit tests + tiny-model end-to-end test (pytest -m slow)
docs/         PLAN · DECISIONS · EVAL · RESULTS · COLAB · diagrams/ (Excalidraw source + PNG)
reports/      generated evidence (committed)
notebooks/    data-cleaning notebook (canonical for data) + reference notebooks
data/, artifacts/   local only (gitignored)
FABLE5_PROMPT.md    hand-off prompt for Claude Fable 5 in Claude Code
```

## Data

![Data cleaning: raw MIC 113,817 rows through four cleaning steps to 95,215 rows and 35,035 questions, then the question table, revision table and frozen eval sets built from it](docs/diagrams/data_cleaning.png)

*Editable source: [`docs/diagrams/data_cleaning.excalidraw`](docs/diagrams/data_cleaning.excalidraw).*

`data/processed/MIC_dataset_processed.csv` = MIC after removing liberty, unlabeled rows and duplicates, plus the question-level leak fix (D-002…D-005). Required columns: `Q, A, moral, moral-vector, A_agrees, worker_answer, split` (`split` ∈ train/dev/test). MIC text is not committed.
