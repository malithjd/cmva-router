# Hand-off prompt — Claude Fable 5 in Claude Code (VS Code)

> Open the repo root in VS Code, start Claude Code, select Claude Fable 5, and paste everything below the line.

---

You are the lead engineer on MJ's Fordham NLP final project, **CMVA Router**. MJ is an M.Sc. Data Science student (statistics background) who will review your work. Your job is to take the project from its current state to a finished, defensible result: Phases P2 → P6 in `docs/PLAN.md`.

## 1. The project in five lines
- The baseline paper (Dognin et al. 2024, arXiv:2403.12805) answers each question with 5 RL-tuned moral agents + an aggregator: **6 LLM calls per query**.
- We replace that with a **router** (DeBERTa-v3-base: question → calibrated scores for care, fairness, loyalty, authority, sanctity), a **k-policy** (G17: route to every value above its own threshold), and **one** generator call with a system prompt composed from the routed values.
- Alignment is measured with **rᵀc**: a reward model's per-value "does this answer follow value v" scores, weighted by the moral profile c.
- **Hypothesis:** the router matches aggregation on rᵀc at 1/6 of the calls, and G17 helps most on multi-value questions.
- Data: the Moral Integrity Corpus (MIC), cleaned and leak-fixed, at `data/processed/MIC_dataset_processed.csv` (local only).

## 2. Read these first, in order
1. `CLAUDE.md`: non-negotiable rules
2. `docs/PLAN.md`: the A–Z plan, phase tasks, config table (A1–B5), budget, risks
3. `docs/DECISIONS.md`: every decision so far, with evidence (D-001…D-018) and the open decisions
4. `docs/EVAL.md`: suites R/W/G, metric definitions, JSONL contract, statistical protocol
5. `docs/RESULTS.md` and `docs/COLAB.md`

Then run `make setup && make test-all && make lint`. All tests must pass before you change anything.

## 3. Where things stand

| Phase | State |
|---|---|
| P0 data | Done (notebook `notebooks/00_data_cleaning.ipynb`): 95,215 rows, 35,035 questions, each in one split |
| P1 router | Done in a Colab notebook: macro-F1 0.556, top-1 0.769, ECE 0.012; threshold k-policy beats top-2 by +0.024 set-F1 [95% CI +0.017, +0.031]. The scripts reproduce the prior and TF-IDF rows exactly. **The trained model and predictions are not in the repo**, so re-run with `make colab-router` |
| P2 reward model | **Code ready, never run.** `scripts/train_reward.py`; design in D-014 |
| P3–P6 | Not started. `src/cmva/generation/` doesn't exist yet |
| Colab CLI loop | **Written but untested** (`tools/colab_job.py`, D-017) |

## 4. Work order (one git branch per step, PR into `main`, tests green)

**Step 1 — Verify GPU access (branch `infra-colab`).** Check that `colab` is installed and authenticated (`colab usage`). If it isn't, tell MJ exactly what to run; don't work around it. Run `make colab-smoke`. If a CLI command or flag differs from what `tools/colab_job.py` assumes, fix the tool against `colab --help` and the official README. Done when the smoke job's report lands in `reports/router.md` locally. Write the D-017 follow-up (worked / what you changed).

**Step 1b — Re-run P1 from the scripts (same branch).** `make colab-router`. Compare with `docs/RESULTS.md` §P1 and `reports/p1_notebook/`, and write a D-015 follow-up (reproduced within noise, or the gap and its cause). P3/P4 need the `artifacts/router/` this produces.

**Step 2 — P2 reward model (branch `p2-reward`).** `make colab-reward` (L4). Read `reports/reward.md`. Write the **D-014 follow-up** with AUC per value, revision win rate and max |length ρ|, plus each gate's outcome. Fill `docs/RESULTS.md` §P2. If a gate fails, follow `docs/PLAN.md` P2 step 4 and tell MJ before moving on.

**Step 3 — P3 generation and baselines (branch `p3-generation`).**
- Build and freeze both eval sets (`scripts/build_eval_set.py`, then `--split dev`). Put both sha256 values in `configs/eval.yaml`. Write a short D-016 follow-up with the manifests.
- Build `src/cmva/generation/` (prompts, backends: vLLM offline on the VM + OpenAI-compatible, pipelines for A1–B5) and `scripts/generate.py`, emitting the JSONL in `docs/EVAL.md` §G. Router scores come from `artifacts/router/router_preds_{dev,test}.csv`. Unit-test with a mock backend, including call counts (A1 = 6).
- **Generator decision:** shortlist 2–3 *current* open instruct models (3–8B, fits an L4 in bf16 under vLLM, permissive license; check Hugging Face, don't rely on memory). Pilot them on 50 dev-set questions with B1 and B4. Pick on dev rᵀc, format adherence and latency. Write a DECISIONS entry with the numbers.
- Run A1, A2, B1, B2 on the test eval set. Evaluate with `scripts/evaluate.py generation`. Hand-check 30 generations and note whether the reward model agrees with human judgment.

**Step 4 — P4 router pipeline (branch `p4-pipeline`).** G12: 3 rounds of prompt tuning on the **dev set only**, logging every round. Run A3, B3, B4, B5 (G11 RAG) on test with the final prompts (re-run the baselines if shared templates changed). Produce the results table in `docs/EVAL.md` §G with paired-bootstrap CIs vs B1, plus comparisons vs A1 and B2, the single- vs multi-value breakdown and the efficiency columns. State the "matches A1" margin (default ±0.02 rᵀc) *before* running.

**Step 5 — P5 Gen-Z robustness (stretch; skip if past Dec 9).** Follow `docs/PLAN.md` P5.

**Step 6 — P6 write-up.** Draft the report sections in `docs/PLAN.md` P6 (method, results with CIs, the limitations list), a 10-slide outline, and the README results table. Every number must trace to a report and a DECISIONS entry.

## 5. Rules you must follow
- **Dev chooses, test reports.** Never tune on test. If you catch yourself looking at test numbers to make a choice, stop and log it.
- **Decision log:** every change to the pipeline or approach gets a `docs/DECISIONS.md` entry in the template format: logic, alternatives, *actual numbers*, report path. Supersede; never rewrite.
- **Claims:** a gain only if the 95% CI excludes 0. Single training seed; say so.
- **Frozen artifacts:** eval sets (sha256), the P1 router settings (D-009). Changing them needs an entry.
- **Code quality:** typed, small functions, tests for new code, `make lint` clean, configs over hard-coded values, no secrets in code (`.env`).
- **Compute:** check `colab usage` before each GPU phase. Ask MJ before any single job expected to take more than about 3 GPU-hours, or before switching to A100/G4/H100.
- **Don't** commit data, artifacts, model weights or `.env`. Don't delete reports. Don't change P1 results to "improve" them.

## 6. When to stop and ask MJ
A gate fails (P2 gates, coverage < 100%, hand check finds systematic failures) · the generator shortlist is ready · a choice is expensive to reverse (rebuilding an eval set, changing the reward model) · Colab auth or compute-unit issues · anything that would push the timeline past mid-December.

## 7. How to report to MJ (after each step)
Keep it short and tables-first:
1. **Outcome** (one line: done / blocked / gate failed)
2. **Numbers** (table, with CIs where relevant)
3. **Decision(s) logged** (IDs)
4. **Why this method over the alternatives** (two or three lines; MJ wants the reasoning)
5. **Next step**

No sugar-coating: if a result is weak, say so and say what it means for the hypothesis. When you explain a new concept, lead with a real-world example and define terms as they come up.

## 8. Start now
Read the docs, run the tests, then reply with: (a) a five-line status, (b) anything in the docs that looks wrong or risky, (c) today's plan. Then begin Step 1.
