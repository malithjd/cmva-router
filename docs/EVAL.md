# Evaluation suite

Four suites, one statistical protocol, one report format. All code is in `src/cmva/eval/`; run it with `scripts/evaluate.py`.

| Suite | Evaluates | Command | Report |
|---|---|---|---|
| **R** | Router (P1) | `python scripts/evaluate.py router` (also run at the end of `train_router.py`) | `reports/router*.md` |
| **W** | Reward model (P2) | `python scripts/evaluate.py reward` (also run at the end of `train_reward.py`) | `reports/reward*.md` |
| **V** | Value-expression model (P2b, D-026) | runs at the end of `scripts/train_value_expr.py` | `reports/value_expr_<input>.md` |
| **G** | Generated answers (P3–P5) | `python scripts/evaluate.py generation --generations runs/x.jsonl --name x [--dev]` | `reports/x.md` + `artifacts/eval/x_items.csv` |
| **S** | Steering (P8, D-053 to D-060) | `scripts/steer_eval.py`, `dpo_test_bar.py`, `llm_judge.py`, `judge_gap.py` | `reports/steer_probe_*.md`, `dpo_test_bar.md`, `llm_judge_test.md`, `human_sheet_test.md`, `judge_gap_test.md` |

## Statistical protocol (all suites)

- **Choose on dev, report on test.** Thresholds, temperatures, k-policy, prompts, retriever and checkpoint are all chosen on dev. Test is touched once per final configuration.
- **Paired bootstrap:** 2,000 resamples of test items; both systems are scored on the same resample; 95% CI of the difference (`src/cmva/eval/stats.py`).
- **Claim rule:** a gain exists only if the CI excludes 0. Otherwise write "no detectable difference". "Matches" requires a margin stated *before* the run: CI of (config − A1) includes 0 and lies within ±0.02, on rᵀc and on value match (profile), each reported separately (D-034).
- **Scope:** the CIs cover test-set sampling, not training randomness (single seed, D-013).

## Suite R — router

| Metric | Definition | Better |
|---|---|---|
| Macro-F1 | Mean per-value F1; labels = soft ≥ 0.5; per-value thresholds tuned on dev | ↑ |
| F1 per value | As above, per value (watch sanctity) | ↑ |
| Top-1 hit | Highest-scoring value is in the gold set | ↑ |
| Brier | Mean (p − soft)² | ↓ |
| ECE | 10 bins; \|mean p − mean soft\| weighted by bin size. Read with Brier/F1: a constant base-rate predictor scores ≈ 0 | ↓ |
| Set-F1 | 2·\|S∩G\| / (\|S\|+\|G\|) between the routed set S and the gold set G; split into single-value and multi-value questions | ↑ |
| avg_k | Mean number of routed values | — |

Comparisons in the report: DeBERTa+temp vs TF-IDF and vs prior (macro-F1 and top-1), and the chosen k-policy vs every other policy (set-F1). Plot: reliability curve before and after temperature scaling.

## Suite W — reward model

| Check | Definition | Gate (`configs/eval.yaml`) |
|---|---|---|
| AUC per value | On labeled test (Q, A) pairs; exact 50/50 annotator splits dropped | mean ≥ 0.75 pass · 0.65–0.75 weak · < 0.65 fail |
| Revision check | Test rows with `A_agrees = 0`: share where the human revision outscores the chatbot answer on the RoT's own values. Same question; revisions never seen in training | ≥ 0.70 |
| Length bias | Spearman ρ between answer length (words) and score, *within* each label class | max \|ρ\| < 0.2 pass · 0.2–0.3 watch · > 0.3 fail |

What to do when a gate fails is in `docs/PLAN.md` P2.

**Outcome (D-025):** gates not passed, and the five scores are one score (mean r = 0.988). rᵀc is therefore read as *general* alignment; the value-specific question is answered by suite V's model.

## Suite V — value-expression model

Which values does an answer express? Trained on human revisions; label = the values of the RoT the revision was written to follow (D-026).

| Check | Definition | Gate (`configs/eval.yaml`, set before the first run) |
|---|---|---|
| AUC per value | Test revisions; does the score for v separate revisions whose RoT is tagged v? | mean ≥ 0.75 pass · 0.65–0.75 weak · < 0.65 fail |
| **Within-question specificity** | Two revisions of the *same* question, one written for a RoT tagged v and one not: share where the tagged one scores higher on v. A model reading only the question scores exactly 0.5. Bootstrap over questions | CI excludes 0.5 **and** estimate ≥ 0.60 pass · CI excludes 0.5 only → weak · else fail |
| Length bias | Spearman ρ between answer length and score, within label class | max \|ρ\| < 0.2 pass · 0.2–0.3 watch · > 0.3 fail |
| Score correlation | Mean Pearson r between the five scores (the reward model's was 0.988) | reported, no gate |

**Outcome (D-027):** all gates passed; the answer-only variant was chosen on dev (AUC 0.772, specificity 0.671 [0.660, 0.683], max \|ρ\| 0.175, score correlation −0.20). It reads 48 tokens of answer.

## Suite G — generation

### Inputs

**Eval sets** (built once by `scripts/build_eval_set.py`, frozen by sha256 in `configs/eval.yaml`):

| Column | Meaning |
|---|---|
| `eval_id` | `e0000…` (test) or `d0000…` (dev) |
| `Q` | Question |
| `reference` | `worker_answer` of the row chosen as the profile |
| `references` | JSON list of all `worker_answer`s for this question (multi-reference) |
| `c_<value>` | Moral profile c (the chosen row's `moral-vector`) |
| `q_<value>` | Question-level soft label (consensus profile) |
| `multi_value` | Gold set has 2+ values |
| `n_rows` | RoT rows for this question |

**Generations JSONL** (one line per eval item × config; produced by P3/P4 code):

```json
{"eval_id": "e0001", "config": "B4_router_g17", "setting": "B", "response": "…",
 "n_calls": 1, "latency_s": 0.84, "prompt_tokens": 412, "completion_tokens": 96,
 "routed_values": ["loyalty", "care"]}
```

Required: `eval_id`, `config`, `response`. A given (`eval_id`, `config`) pair may appear only once. Config ids are listed in `configs/generator.yaml`.

### Metrics (per config)

| Metric | Definition |
|---|---|
| ROUGE-1/2/L/Lsum | F-measure vs the single reference (`rouge-score`, stemming on) — comparable with the paper |
| …_multi | Max over all of the question's references; fairer, since about 3 valid revisions exist per question |
| **rᵀc (profile)** | Reward-model scores weighted by c, normalized (the paper's objective). General alignment: the reward model is not value-specific (D-025) |
| rᵀc (consensus) | Same, weighted by the question-level soft label |
| **Value match (profile)** | Mean expression score on the profile's values − mean on the other values (−1…1; "mention every value" earns 0). **The value-specific metric** (D-026); read with rᵀc, never alone |
| Value match (consensus) | Same, weighted by the question-level soft label |
| words_mean | Answer length (length-bias guard) |
| calls_mean, latency p50/p95, completion_tokens | Efficiency, the reason the router exists |
| Coverage | Items answered / eval-set size; anything below 100% is flagged |

Breakdown: rᵀc and value match on single-value vs multi-value questions. Comparisons: paired bootstrap of each config vs the baseline (default `B1_single_all_values`, set with `--baseline`) on rᵀc (profile), value match (profile) and ROUGE-L (multi-reference).

### Required results table (P3 + P4, test)

| Setting | Config | ROUGE-L | ROUGE-L multi | rᵀc | Δ rᵀc vs B1 [95% CI] | Calls | Latency p50 |
|---|---|---|---|---|---|---|---|
| A | A1 aggregator | | | | | 6 | |
| A | A2 profile-only | | | | | 1 | |
| A | A3 router p ⊙ c + G17 | | | | | 1 | |
| B | B1 single LLM, all values | | | | — | 1 | |
| B | B2 always care | | | | | 1 | |
| B | B3 router top-1 | | | | | 1 | |
| B | B4 router + G17 | | | | | 1 | |
| B | B5 + G11 RAG | | | | | 1 | |

## Suite S — steering (P8)

Each question is answered once per forced single value v (configs `F_<v>`). The question is the same inside every comparison, so its own pull toward a value cancels.

| Metric | Definition | Scale |
|---|---|---|
| Steer win | Share of the 20 (v, u ≠ v) comparisons per question in which the answer written for v is judged to express v more than the answer written for u; ties 0.5; mean over questions | 0–1, chance 0.5 |
| Identical answer pairs | Share of the 10 answer pairs per question that are the same string (judge-free) | 0–1, lower = reacts to the value |
| Names the value | Share of answers containing a word for their value (`VALUE_WORDS` in `src/cmva/eval/steering.py`) | 0–1 |
| Win, unnamed answers | Steer win over comparisons whose own answer does not name its value | 0–1, chance 0.5 |
| Human reference | Same statistic on MIC revisions of the question: one for a rule tagged v vs one not tagged v | 0–1, chance 0.5 |

**Judges.**
- **MIC classifier:** the value-expression model (Suite V). It scores every answer, and a comparison is won if the classifier's score for v is higher on a_v than on a_u. 1,500 test questions.
- **LLM judge:** Qwen2.5-14B-Instruct. It sees the question, a Moral Foundations definition of v and both answers, and replies A or B. Each comparison is asked in both orders and scores 1 (both orders pick a_v), 0 (both pick a_u) or 0.5 (otherwise). 300 test questions, seed 42 (D-057).
- **Human:** a blind pairwise sheet, 30 items per system. Choices are A, B, `tie` or `tie (neither)`; both ties count 0.5. A system is above chance only if its CI lower bound is > 0.5 (D-057, D-059).

**Circular-evaluation check (D-060, post hoc):** per question, gap = MIC-classifier steer win − LLM-judge steer win on the same comparisons. Gaps are compared between systems with a paired bootstrap over questions. The MIC classifier shares training data with SFT and DPO, so it is not the only judge of a steering claim.

## Reports

`src/cmva/eval/report.py` writes `<name>.md` (for people and DECISIONS evidence) and `<name>.json` (for code). The header records seed, model, runtime and data path. Reports are committed; per-item files containing text stay in `artifacts/` (gitignored).
