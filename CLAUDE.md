# CLAUDE.md — rules for any Claude session in this repo

Project: contextual moral value alignment with a **value router** instead of the paper's 5-agent aggregation (Fordham NLP, my project). Read `docs/PLAN.md` (what and when), `docs/DECISIONS.md` (why), and `docs/EVAL.md` (how we measure) before changing anything.

## Commands
```bash
make setup            # pip install -r requirements.txt && pip install -e .
make test             # fast unit tests (CPU, seconds)   |  make test-all  # + end-to-end with a tiny model
make lint             # ruff
make validate         # check data/processed/MIC_dataset_processed.csv
make colab-smoke      # verify the Colab CLI loop (CPU)
make colab-router GPU=A100 | make colab-reward GPU=A100   # GPU training on Colab (T4 | L4 | A100 | G4)
python scripts/evaluate.py {router|reward|generation} # evaluation suite
```
Overrides: `--set key=value` (e.g. `--set router.epochs=4 seed=13`). Paths and secrets: `.env` (copy from `.env.example`).

## Non-negotiable
1. **Dev for choosing, test for reporting.** Never tune anything on test. Generation tuning (G12/G11) uses `data/eval/eval_set_dev_v1.csv` only.
2. **Every pipeline or approach change gets a `docs/DECISIONS.md` entry** with logic + actual numbers + report path. Supersede; never rewrite old evidence.
3. **Claims need a paired-bootstrap 95% CI that excludes 0.** Otherwise: "no detectable difference".
4. Eval sets are frozen by sha256 (`configs/eval.yaml`). Rebuilding one needs a DECISIONS entry.
5. Never commit `data/`, `artifacts/`, `.env`, or model weights. Reports in `reports/` are committed.
6. Tests must pass before merge; add tests for new code (mock the LLM backend).
7. GPU work runs on Colab via `tools/colab_job.py` (see `docs/COLAB.md`). Ask me before any single job expected to exceed ~3 GPU-hours.

## Style for talking to me
Concise, tables first, explain *why* a method was chosen over alternatives, no sugar-coating, lead with a real-world example when explaining a concept, define terms as they come up. Don't ask for confirmation on obvious next steps; do ask when a gate fails or a decision is costly to reverse.
