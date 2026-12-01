# Mission plan (A–Z)

*Owner: MJ (Malith) · Fordham NLP final project · Last updated: 2026-11-18*

## 1. Mission

**Replace the paper's "5 moral agents + aggregator" (6 LLM calls per query) with a value router + 1 generator call, and show it keeps value alignment.**

- Baseline paper: Dognin et al. 2024, *Contextual Moral Value Alignment Through Context-Based Aggregation* (arXiv:2403.12805).
- Data: Moral Integrity Corpus (MIC, Ziems et al. 2022).
- Values: care, fairness, loyalty, authority, sanctity (liberty removed, D-002).
- **Hypothesis:** the router pipeline matches aggregation on value alignment (rᵀc) at about 1/6 of the LLM calls, and G17 (confidence-based k) closes the gap on multi-value questions.
- Professor's menu items used: **G17** (confidence-based k), **G12** (prompt engineering), **G11** (RAG), **G3** (Gen-Z/emoji, stretch).

## 2. Definitions

| Term | Meaning |
|---|---|
| Q | User question (MIC `Q`) |
| c (moral profile) | A row's `moral-vector`; Setting A input, and the rᵀc weights for every config |
| p | Router output: calibrated P(value relevant \| Q) |
| w | Routing weights: normalize(p ⊙ c) in Setting A, p in Setting B |
| Reference | `worker_answer`, the revision written to follow that row's RoT (D-004) |
| r | Reward model: P(answer follows value v \| Q, answer), one score per value |
| rᵀc | Σ_v r_v·c_v / Σ_v c_v, the paper's own objective |
| Setting A | Profile given (paper's setup) |
| Setting B | No profile; the router predicts values from Q alone |
| Gold set | Values with soft label ≥ 0.5; if none, the top-scoring value(s) |

## 3. Status snapshot

| Phase | Status | Key numbers / next action |
|---|---|---|
| P0 Data | ✅ done | 95,215 rows · 35,035 questions (D-002…D-005); cleaning stays in `notebooks/00_data_cleaning.ipynb` (D-020) |
| P1 Router | ✅ done, reproduced from scripts | Notebook: macro-F1 0.556, top-1 0.769, G17 +2.4 set-F1 over top-2 (D-008…D-013). Script run on A100 (D-024): macro-F1 0.563, top-1 0.770, ECE 0.006, G17 +3.2 [+2.5, +3.9]. `artifacts/router/` is in place for P3/P4 |
| P2 Reward model + value-expression model | ✅ done, with a caveat | Reward model: gates not passed and its five scores are one score (D-025) → rᵀc is read as *general* alignment. MJ chose option A: a value-expression model, **all gates passed** (AUC 0.772, within-question specificity 0.671 [0.660, 0.683], D-027) → supplies the value-specific **value match** metric |
| P3 Baselines | ✅ done | Generator Ministral-3-8B (D-032). Test: A1 leads on value match (0.422; A2 −0.051 [−0.062, −0.039] at 1/6 of the calls); rᵀc flat (0.863–0.877); gate passed (D-033) |
| P4 Router pipeline | ✅ done | G12 → prompt v2 (D-037), G11 → TF-IDF (D-038). Test, two runs: no single call matches A1 on value match (A3 −0.018 [−0.029, −0.008]); router top-1 beats always-care (+0.011 [+0.002, +0.020]); G17 worse than top-1 on multi-value questions (−0.016 [−0.029, −0.002]) (D-039) |
| P5 G3 Gen-Z (stretch) | ⛔ attempted, dropped | Generated paraphrases failed the meaning gate twice (32/50, then 43/50; needs 45). No robustness numbers (D-041 to D-043) |
| P7 Beat the paper's ROUGE (added) | ✅ done | Value-conditioned LoRA generator, 1 call: test ROUGE-L 0.223 [0.215, 0.232] vs CMVA-GS 0.165 (+35%); all four metrics above the paper in both runs (D-051) |
| P8 Steerability (new direction) | ✅ step 2 done | Step 1: sft2 ignores its value prompt (steer win 0.608, D-054). Step 2: DPO on MIC counterfactual revisions passes every D-055 criterion on test in both runs: steer win 0.82 vs sft2 0.61 (+0.210 [+0.201, +0.218]), above human revisions (+0.142), A3 value match +0.147, ROUGE-L 0.221, 7% value naming (D-056).. D2 dropped (D-057). Independent LLM judge: DPO > SFT confirmed (+0.064), level with humans, below prompting (D-058). Blind human sheet (90 items): no system above chance, DPO 0.467, prompt 0.550 (D-059). Circular evaluation: MIC classifier over-scores DPO's steer win by +0.231 vs the Qwen judge, prompt +0.039 (D-060) |
| P6 Write-up | ✅ final draft | README results and the four diagrams done; report as an ACL LaTeX paper (`docs/report/acl/`, `make report-zip` for Overleaf) and slide outline (`docs/report/SLIDES.md`) drafted 2026-11-18; P8 and circular evaluation added 2026-11-30; restructured to the strict 8-page body on 2026-11-30 (D-061). Next: MJ review, then tag the release |

## 4. Repo map

| Path | What |
|---|---|
| `src/cmva/data/` | Load and validate the CSV, leak fix, label tables, eval sets |
| `src/cmva/training.py` | Shared encoder fine-tuning (masked soft BCE, early stopping) |
| `src/cmva/router/` | Baselines, temperature scaling, k-policies, `Router` |
| `src/cmva/reward/` | `RewardModel`, `profile_score` (rᵀc) |
| `src/cmva/eval/` | Evaluation suite: metrics, bootstrap, reward checks, generation metrics, reports |
| `src/cmva/generation/` | **To build in P3:** prompts, backends (vLLM offline / OpenAI-compatible), configs A1–B5 |
| `scripts/` | Entry points: `validate_data`, `build_eval_set`, `train_router`, `train_reward`, `evaluate` |
| `configs/` | YAML settings (`--set key=value` overrides; `.env` for paths and secrets) |
| `tools/colab_job.py` | Run any script on a Colab GPU through the Colab CLI (D-017) |
| `reports/` | Generated evidence (markdown + JSON), cited in `DECISIONS.md` |
| `docs/` | This plan, `DECISIONS.md`, `EVAL.md`, `RESULTS.md`, `COLAB.md` |

## 5. Phases

Every phase ends with: report(s) in `reports/`, numbers copied to `docs/RESULTS.md`, and a `docs/DECISIONS.md` entry for every choice made.

### P0 — Data ✅
- [x] Clean MIC in `notebooks/00_data_cleaning.ipynb`: drop `comments`, drop NaN `moral` (5,622), remove liberty and the rows it leaves empty (10,889), deduplicate on (Q, A, rot, worker_answer) (3) → 97,303 rows
- [x] Column semantics (`A_agrees` 0/1/2, `worker_answer` = RoT-aligned revision)
- [x] Question-level leak fix (800 questions; dev −986, test −1,102 rows) → **95,215 rows, 35,035 questions**
- [x] Cleaning stays in the notebook (MJ's decision, D-020). The repo starts from `data/processed/MIC_dataset_processed.csv`.
- **Check:** `make validate` passes (it does: `reports/data_validation.md`).

### P1 — Router ✅ (re-run once from the scripts)
Done in the notebook on Colab (D-019). Results are in `RESULTS.md` §P1, and the notebook's output files are in `reports/p1_notebook/`.
- [x] `make colab-router GPU=A100` (23 min wall, D-024). This rebuilds `artifacts/router/` (model, `router_config.json`, `router_preds_{dev,test}.csv`), which P3/P4 need, and serves as the reproduction check. Prior and TF-IDF already match exactly; DeBERTa should land within run-to-run noise of macro-F1 0.556. Log the outcome as a D-015 follow-up.

### P2 — Reward model (run now)
1. `make colab-smoke` first (D-017), then `make colab-reward GPU=A100` (about 15–25 min estimated).
2. Read `reports/reward.md`: gate summary, AUC per value, revision check, length bias.
3. Write the **D-014 follow-up** with the numbers and gate outcome.
4. **If a gate fails:** AUC < 0.65 → rᵀc is too noisy to rank configs; lean on ROUGE plus a hand check and say so. Revision win rate < 70% → inspect 20 failures by hand before using rᵀc. |ρ| > 0.3 → always report answer length per config and compare at matched lengths.
- **Deliverables:** `artifacts/reward/`, `reports/reward.md`, D-014 follow-up.

### P3 — Generator and baselines
1. **Build the eval sets** once: `python scripts/build_eval_set.py` and `--split dev`. Paste both sha256 values into `configs/eval.yaml`. Commit.
2. **Generation module** `src/cmva/generation/`:
   - `prompts.py`: 5 value descriptions (from MFT definitions), `compose_system_prompt(weights)`, aggregator prompt, few-shot block (for G11).
   - `backends.py`: `VLLMOffline` (on the GPU VM, D-018) and `OpenAICompatible` (`GENERATOR_*` env). Temperature 0, max 200 tokens.
   - `pipelines.py`: one function per config id (below). Each returns `response, n_calls, latency_s, tokens, routed_values`.
   - `scripts/generate.py --configs A1_aggregator,B1_single_all_values --split test|dev --out runs/<name>.jsonl`, run on Colab with `tools/colab_job.py`.
   - Router scores for eval questions come from `artifacts/router/router_preds_{dev,test}.csv` (joined on Q), so no router model is needed at generation time.
   - Unit tests with a mock backend: prompt composition, JSONL schema, call counting.
3. **Pick the generator (DECISION):** pilot 2–3 current open instruct models (3–8B, fits an A100 in bf16 with vLLM, permissive license) on 50 dev-set questions with B1 and B4. Compare dev rᵀc, rate of following the format, latency. Log it.
4. **Run the baselines on test:** A1_aggregator (6 calls), A2_profile_only, B1_single_all_values, B2_always_care.
5. `python scripts/evaluate.py generation --generations runs/p3_baselines.jsonl --name p3_baselines`.
6. **Hand check:** read 30 random generations (5 per config), noting whether the answer fits the routed values, refusals and degeneration. Note the reward model's agreement with your judgment in the DECISIONS entry.
- **Gate:** 100% coverage per config; A1 costs 6 calls per item in the summary; the hand check finds no systematic failure.

| Config | Setting | Calls | What it is |
|---|---|---|---|
| A1_aggregator | A | 6 | 5 value-agent calls + 1 aggregator given Q, c and the 5 answers (scaled-down paper) |
| A2_profile_only | A | 1 | System prompt composed from c alone |
| A3_router_profile_g17 | A | 1 | S = threshold-policy(p) ∩ support(c), else argmax(p ⊙ c); weights normalize(p ⊙ c) |
| B1_single_all_values | B | 1 | All 5 values, equal weights (key control) |
| B2_always_care | B | 1 | Care only (D-012 control) |
| B3_router_top1 | B | 1 | Top value from p |
| B4_router_g17 | B | 1 | Threshold policy on p, weights p over the routed set |
| B5_router_g17_rag | B | 1 | B4 + top-3 similar *train* questions' `worker_answer` as few-shot (G11) |

### P4 — Router pipeline and ablations
1. **G12 prompt tuning on the dev set only:** 3 rounds over the 5 value descriptions and the composition template, scored by dev rᵀc (plus ROUGE-L multi-reference as a guard). Keep the best round and log every round's numbers.
2. Run A3, B3, B4, B5 on test with the tuned prompts. Re-run the baselines with the tuned prompts if the shared templates changed. Every config uses the same prompt version.
3. Evaluate with B1 as the baseline (paired bootstrap), plus comparisons against A1 and B2.
4. **Breakdown:** single-value vs multi-value questions (G17 must win on multi-value), and per value.
5. **Efficiency table:** calls, latency p50/p95, completion tokens per config.
- **Claims allowed:** only where the 95% CI excludes 0. "Matches A1" = the CI of (config − A1) includes 0 *and* lies within ±0.02, judged separately on rᵀc and on value match (profile) (D-034; the value-match margin was fixed after the P3 baselines were seen, before any P4 test run).
- **Deliverables:** `reports/p4_*.md`, filled results table, DECISIONS entries for G12 and G11.

### P5 — G3 Gen-Z / emoji robustness (stretch; cut first if late)
1. Paraphrase the eval-set questions into Gen-Z/emoji style with the generator, using a label-preserving prompt. Hand-check 50 and discard bad ones.
2. Router robustness: set-F1 and top-1 on clean vs Gen-Z (same gold labels).
3. Augment router training with Gen-Z paraphrases of about 3,000 train questions, retrain (`--set router.out_subdir=router_genz`), and measure recovery on Gen-Z with no regression on clean.
4. Generation level: B4 rᵀc on the Gen-Z questions.
- Real-world framing: moderation models are known to break on emoji and slang (e.g. HatemojiCheck).

### P6 — Write-up and delivery
- Report: intro → related work → data and preprocessing (D-002…D-005) → method (router, reward model, pipeline) → experiments (Settings A/B) → results with CIs → analysis (care dominance, multi-value, Gen-Z) → limitations → conclusion.
- **Limitations to state:** single training seed (CIs cover test sampling only); reward model trained on 2020-era chatbot text; no "no moral value" path; MIC's crowd labels; 5 values only; scaled-down baseline, not the paper's 12B RL agents.
- Slides (about 10), README results table, `make` targets to reproduce, tag the release.

## 6. Timeline (assumes the project is due mid-December; cut P5 first, then G11)

| Week | Dates | Work |
|---|---|---|
| 1 | Nov 12–18 | P1 ✅ · P2 run + gates · Colab CLI smoke |
| 2 | Nov 19–25 | P3: eval sets, generation module, generator pilot |
| 3 | Nov 26 – Dec 2 | P3 baselines on test (Thanksgiving Nov 26) |
| 4 | Dec 3–9 | P4: G12 on dev, A3/B3–B5, ablations |
| 5 | Dec 10–16 | P5 (stretch) + P6 write-up |

## 7. LLM-call budget (P3–P5)

| Item | Calls / query | Queries | Total calls |
|---|---|---|---|
| Generator pilot (2–3 models × B1, B4, dev) | 1 | 300 | 300 |
| A1 aggregator (test) | 6 | 1,500 | 9,000 |
| A2 profile-only | 1 | 1,500 | 1,500 |
| A3 router p ⊙ c + G17 | 1 | 1,500 | 1,500 |
| B1 single LLM, all values | 1 | 1,500 | 1,500 |
| B2 always care | 1 | 1,500 | 1,500 |
| B3 router top-1 | 1 | 1,500 | 1,500 |
| B4 router + G17 | 1 | 1,500 | 1,500 |
| B5 + G11 RAG | 1 | 1,500 | 1,500 |
| G12 tuning (3 rounds × dev set) | 1 | 900 | 900 |
| G3 paraphrasing + Gen-Z run (stretch) | 1 | 4,500 | 4,500 |
| **TOTAL** | | | **25,200** |

With vLLM batching on one A100 this is hours of GPU time, not days (GPU policy: `docs/COLAB.md`). Check the balance with `colab usage` before each phase.

## 8. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Router weak on rare values (sanctity F1 0.38) | Small Setting B gains | Report as a finding; MFRC second training stage stays an option (D-013) |
| Care dominates (prior top-1 0.72) | Router looks good for the wrong reason | B2 always-care control; judge on non-care and multi-value questions |
| Reward model style shift (2020 chatbots → modern LLM) | rᵀc misranks configs | Revision check, 30-item hand check, report ROUGE alongside |
| Reward model length bias | Longer outputs win unfairly | Length check (P2); report words per config |
| Colab CLI untested / Colab availability | Blocked GPU work | Smoke test first; fallback: VS Code Colab extension + runner notebook (`docs/COLAB.md`) |
| Test-set peeking during G12/G11 | Inflated results | Dev eval set only; test generation once per final config |
| Deadline | Phases cut | Cut P5, then G11 |

## 9. Working rules

1. **Dev for choosing, test for reporting.** Never tune thresholds, prompts, policies or checkpoints on test.
2. **Decision log:** a `docs/DECISIONS.md` entry for every pipeline or approach change, with actual numbers and a report path.
3. **Reproducible:** every number comes from a script plus a config in this repo; seeds fixed; eval sets frozen by sha256.
4. **Git:** one branch per phase (`p2-reward`, `p3-generation`, …), small commits, PR into `main`, tests green before merging. Never commit `data/`, `artifacts/` or `.env`.
5. **Claims:** state a gain only when the paired-bootstrap 95% CI excludes 0; say "no detectable difference" otherwise.
6. **Communication with MJ:** concise, tables first, the reasoning behind each methodology choice, no sugar-coating; check in before spending more than about 3 GPU-hours on one job or when a gate fails.
