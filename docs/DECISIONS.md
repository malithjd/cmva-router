# Decision log

Every main decision and every change to the pipeline or approach is recorded here, **with the logic and the actual results behind it**. This file is the project's memory: if a number in the report can't be traced to an entry here, it isn't finished.

## Rules

1. **When an entry is required:** any change to data cleaning, splits, labels, models, training settings that change reported numbers, metric definitions, eval sets, prompts, the generator, pipeline order, or a phase gate outcome. Also when a plan item is dropped or added.
2. **Evidence is mandatory.** Cite actual numbers and the report file they came from (`reports/<name>.md`). "Seemed better" is not evidence. If a decision is made *before* results exist, mark it `Proposed` and add a follow-up entry once numbers arrive.
3. **Never rewrite history.** Don't edit an old entry's evidence. Supersede it with a new entry and set the old status to `Superseded by D-0xx`.
4. **Selection happens on dev.** Any entry that chose between options must say which split the choice used. Test numbers are reported, never used for choosing.
5. Keep entries short: context → decision → alternatives → evidence → consequences → code location.

### Template

```
## D-0XX · <short title>
- **Date:** YYYY-MM-DD · **Phase:** Px · **Status:** Proposed | Accepted | Superseded by D-0YY | Rejected
- **Context:** what problem or question forced a decision
- **Decision:** what we do now (one or two sentences)
- **Alternatives considered:** option → why not
- **Evidence:** actual numbers + report path (dev for selection, test for reporting)
- **Consequences:** what changes downstream, new risks, what to re-run
- **Code:** files/functions that implement it
```

## Index

| ID | Title | Phase | Status |
|---|---|---|---|
| D-001 | Replace multi-agent aggregation with a value router | Plan | Accepted |
| D-002 | Remove the liberty foundation | P0 | Accepted |
| D-003 | Drop rows with no moral label | P0 | Accepted |
| D-004 | Reference answer = `worker_answer`; `A_agrees` mapping | P0 | Accepted |
| D-005 | Question-level leak fix | P0 | Accepted |
| D-006 | Router labels: one row per question, soft labels | P1 | Accepted |
| D-007 | Scoring targets: majority hard labels, gold sets, dev-tuned thresholds | P1 | Accepted |
| D-008 | Router model: DeBERTa-v3-base on soft-label BCE | P1 | Accepted |
| D-009 | Router training settings (10 epochs, LR 1e-5, early stopping) | P1 | Accepted |
| D-010 | Per-value temperature scaling | P1 | Accepted |
| D-011 | G17 = per-value threshold k-policy | P1 | Accepted |
| D-012 | Add an "always route to care" control | P1→P4 | Accepted |
| D-013 | Skip DeBERTa-large and extra seeds | P1 | Accepted |
| D-014 | Reward model trains on chatbot answers only | P2 | Accepted (results in D-025: gates not passed) |
| D-015 | Restructure notebooks into a package, scripts, configs and tests | Infra | Accepted (P1 reproduced from scripts, D-024) |
| D-016 | Frozen eval sets: test (final) and dev (tuning) | P3 | Accepted (built and frozen, D-028) |
| D-017 | GPU jobs via the official Colab CLI | Infra | Accepted (verified live, D-021) |
| D-018 | Generation runs on the GPU VM as an offline batch job | P3 | Accepted (verified on an L4, D-030) |
| D-019 | Train on Colab GPUs only (local Mac/MPS produced NaN) | Infra | Accepted (NaN cause revisited in D-022) |
| D-020 | Data cleaning stays in the notebook | P0 | Accepted |
| D-021 | Colab loop verified live; GPU selection and CLI guards (follow-up to D-017) | Infra | Accepted |
| D-022 | Load encoders with fp32 weights (the Hub checkpoint is fp16) | P1/P2 | Accepted |
| D-023 | Colab jobs survive a dropped connection (run, pack and hold on the VM) | Infra | Accepted |
| D-024 | P1 router reproduced from the scripts; this run's router is the one P3/P4 use (follow-up to D-015) | P1 | Accepted |
| D-025 | P2 reward model: gates not passed; it is one generic score, not five value judges (follow-up to D-014) | P2 | Accepted — I chose option A (D-026) |
| D-026 | Add a value-expression model and the "value match" metric next to rᵀc | P2 | Accepted (results in D-027: all gates passed) |
| D-027 | Value-expression model: all gates passed; answer-only variant chosen on dev (follow-up to D-026) | P2 | Accepted |
| D-028 | Eval sets built and frozen (follow-up to D-016) | P3 | Accepted |
| D-029 | Generation settings: short answers, thinking off, how latency is measured | P3 | Accepted (pilot: 0 thinking markers, 0 empty answers, D-032) |
| D-030 | Refusals: rᵀc rewards them, so refusal rate is reported; prompt v1 against over-refusal | P3 | Accepted (measurement); v1 not adopted (D-032) |
| D-031 | Generator pilot: shortlist and selection rule, fixed before the pilot | P3 | Superseded by D-032 (rule run as written; I deviated from its outcome) |
| D-032 | Generator = Ministral-3-8B-Instruct-2512 with prompts v0 (deviation from the D-031 rule) | P3 | Accepted (my decision) |
| D-033 | P3 baselines on test: gate passed; the aggregator leads on value match | P3 | Accepted |
| D-034 | "Matches A1": rᵀc rule unchanged; same rule on value match with a ±0.02 margin | P4 | Accepted (mine) |
| D-035 | G12 prompt tuning protocol: 3 rounds on dev, candidates and acceptance rule fixed in advance | P4 | Accepted (protocol) |
| D-036 | G11 (B5): train-only retrieval with value-aware examples; TF-IDF vs sentence encoder decided on dev | P4 | Accepted (result: TF-IDF, D-038) |
| D-037 | G12 result: prompt v2 (new value-list header); generation is not deterministic; P4 test protocol | P4 | Accepted |
| D-038 | G11 result: TF-IDF retrieval kept (follow-up to D-036) | P4 | Accepted |
| D-039 | P4 results on test: no single-call config matches A1 on value match; G17 hurts on multi-value questions | P4 | Accepted |
| D-040 | P5 (G3) protocol: Gen-Z paraphrases, router robustness and recovery, generation level | P5 | Accepted (protocol) |
| D-041 | P5 paraphrase hand-check gate failed (32/50 preserve the meaning) | P5 | Gate failed — I chose option A (D-042) |
| D-042 | P5 amendment: paraphrase prompt v2, minimum length ratio 0.9, fresh hand-check sample | P5 | Accepted (mine); gate failed again (D-043) |
| D-043 | P5 dropped: v2 paraphrases also fail the gate (43/50); reported as attempted | P5 | Accepted (pre-committed rule in D-042) |
| D-044 | P7: beat the paper's ROUGE with a value-conditioned fine-tuned generator; success bar fixed in advance | P7 | Accepted (plan; mine) |
| D-045 | Colab tool: a run cell lost in transit is detected and sent again (follow-up to D-023) | Infra | Accepted |
| D-046 | P7 SFT tooling verified end to end (smoke job); three fixes | P7 | Accepted |
| D-047 | P7 full SFT run on dev: ROUGE bar cleared (R-L 0.248 vs paper 0.165); value-match guard failed | P7 | Gate failed — I chose option A (D-048) |
| D-048 | P7 retry protocol: stronger value conditioning (two dev runs), headline A3, selection and fallback fixed in advance | P7 | Accepted (mine) |
| D-049 | P7 selection on dev: sft2 (value descriptions, 1 epoch), under the fallback guard | P7 | Accepted |
| D-050 | Colab tool: files over 40 MB are uploaded in parts and reassembled on the VM | Infra | Accepted |
| D-051 | P7 on test: beats CMVA-GS on all four ROUGE metrics (R-L 0.223 vs 0.165, +35%), in both runs | P7 | Accepted (figures corrected in D-052) |
| D-052 | Write-up audit: two figures corrected, three labels fixed, one claim now tested | P6 | Accepted |
| D-053 | P8 step 1: steerability probe (profile swap) on dev; go/no-go rule for contrastive value training fixed in advance | P8 | Accepted (protocol, before the run) |
| D-054 | P8 step 1 result: STRONG GO. sft2 steers far less than prompting (win 0.608 vs 0.817) and less than humans | P8 | Accepted |
| D-055 | P8 step 2: DPO on MIC counterfactual revisions from sft2; moral values are the success bar, ROUGE only a guard, no fallback | P8 | Accepted (protocol, before any run) |

---

## D-001 · Replace multi-agent aggregation with a value router
- **Date:** 2026-11-11 · **Phase:** Plan · **Status:** Accepted
- **Context:** The baseline paper (Dognin et al. 2024, arXiv:2403.12805) answers every question with 5 RL-tuned 12B moral agents plus a 12B aggregator: 6 LLM calls per query. Its own limitations section names memory and compute first.
- **Decision:** A small classifier (router) predicts which of the 5 values matter for the question. One generator call follows, using a system prompt composed from the routed values. Two settings: **A** = the moral profile c is given (the paper's setup), **B** = no profile, so the router predicts from the question alone. From the professor's menu: G17 (confidence-based k), G12 (prompt tuning), G11 (RAG), G3 (Gen-Z/emoji robustness, stretch).
- **Alternatives considered:** Replicating the paper as-is → infeasible (5 PPO runs on a 12B model, 8×A100, no code released). Top-1 routing only → throws away multi-value blending, which is the paper's contribution; hence G17.
- **Evidence:** Design decision. The claim to test is "the router matches aggregation on rᵀc at 1/6 of the LLM calls" (P3/P4).
- **Consequences:** Needs a reward model to measure alignment (P2), a scaled-down aggregation baseline on the same generator (P3), and controls: a single LLM given all values, profile-only routing, always-care (D-012).
- **Code:** whole repo; plan in `docs/PLAN.md`.

## D-002 · Remove the liberty foundation
- **Date:** 2026-11-11 (cleaning done earlier in the homework notebooks) · **Phase:** P0 · **Status:** Accepted
- **Context:** MIC tags 6 foundations; the paper uses 5 (care, fairness, loyalty, authority, sanctity).
- **Decision:** Strip liberty from `moral` and drop the 3rd position of `moral-vector`. Rows left with no value are dropped (**10,889 rows**). `moral-vector` has 5 entries in the order in `configs/base.yaml`.
- **Alternatives considered:** Keep 6 values → no longer comparable with the paper's agents and profile.
- **Evidence:** The value-order check (`reports/data_validation.md`): position 0 → `['care']` (32,598 single-value rows), 1 → fairness (11,240), 2 → loyalty (7,933), 3 → authority (7,708), 4 → sanctity (4,661).
- **Consequences:** Results are about 5 values only; mention this in the write-up.
- **Code:** `notebooks/00_data_cleaning.ipynb` (D-020); checks in `src/cmva/data/load.py`.

## D-003 · Drop rows with no moral label
- **Date:** 2026-11-11 · **Phase:** P0 · **Status:** Accepted
- **Context:** Raw MIC (Hugging Face SALT-NLP/MIC) has 113,817 rows; 5,622 have NaN `moral`.
- **Decision:** Remove them. Also removed: the `comments` column, the empty-after-liberty rows (D-002), and duplicates on (Q, A, rot, worker_answer) (3 rows, first kept). Result: **97,303 rows**, split 80.03 / 10.05 / 9.92 (MIC's official `split` column). (An earlier draft without the liberty-only removal gave 108,192 rows; superseded by the notebook's final run.)
- **Alternatives considered:** Keep them as a "no value" class → their RoTs are still moral, so the label would be wrong, not "neutral".
- **Evidence:** Row counts above.
- **Consequences:** The router has no "no moral value" path. Neutral or emotional-support inputs still get routed (e.g. "I feel like left alone" → care). Listed as a limitation.
- **Code:** homework notebook (port pending).

## D-004 · Reference answer = `worker_answer`; `A_agrees` mapping
- **Date:** 2026-11-11 · **Phase:** P0 · **Status:** Accepted
- **Context:** The paper never says which text is the ROUGE ground truth.
- **Decision:** The reference is `worker_answer`. In MIC this is the *revised answer that aligns with the row's RoT*, so references are RoT-specific: about 3 per question (mean 2.8, median 3, max 20). `A_agrees`: 0 = Disagree, 1 = Neutral, 2 = Agree.
- **Alternatives considered:** The chatbot `A` → not aligned by construction.
- **Evidence:** The MIC paper describes the Revised Answer. The mapping was checked by reading sampled rows of each class. Counts in the final file: Agree 56,713 · Disagree 21,440 · Neutral 17,062.
- **Consequences:** ROUGE is reported against both the single reference and multiple references (max over the question's revisions). In Setting A the profile c is the row's `moral-vector`, which is nearly an oracle for the reference. That is why Setting B exists.
- **Code:** `src/cmva/data/eval_set.py`, `src/cmva/eval/generation.py`.

## D-005 · Question-level leak fix
- **Date:** 2026-11-11 · **Phase:** P0 · **Status:** Accepted
- **Context:** MIC's official split is grouped by (question, answer) pair. The same question answered by different chatbots can sit in both train and test. The router reads only the question.
- **Decision:** A question keeps its earliest split (train > dev > test); later copies are dropped.
- **Alternatives considered:** Re-split everything by question → loses comparability with MIC's split for no real gain. Ignore it → the router is tested on questions it trained on.
- **Evidence:** Before: questions in >1 split = **800**; Q/A pairs in >1 split = 0. Rows dropped: dev **986**, test **1,102** (2,088 total). After: **95,215 rows, 35,035 unique questions** (train 28,412 · dev 3,340 · test 3,283), each in exactly one split. `scripts/validate_data.py` confirms 0 leaks in the saved file. Lesson: the first attempt used the label `validation` instead of `dev` and silently matched nothing. The code now asserts that split labels match exactly.
- **Consequences:** A row-level split like the paper's 91.0K/11.4K/11.4K would include this leak; our numbers aren't directly comparable to theirs.
- **Code:** `src/cmva/data/splits.py`; enforced by `validate_rows`.

## D-006 · Router labels: one row per question, soft labels
- **Date:** 2026-11-11 · **Phase:** P1 · **Status:** Accepted
- **Context:** The router's only input is Q, and each Q has about 3 RoT rows from different annotators with different values. 32.6% of rows have 2+ values; **81.7%** of questions do when any annotator's tag counts.
- **Decision:** One training row per question. Soft label = mean of its moral-vectors (the share of annotators tagging each value).
- **Alternatives considered:** Row-level training → the same input with contradictory targets, frequent questions over-weighted (up to 33×), inflated sample size. Union → over-predicts on one annotator's stray tag. Majority vote → erases the multi-value signal.
- **Evidence:** Distribution figures above. Soft labels also make the router's output read as annotator agreement, which G17 relies on.
- **Consequences:** Loss = BCE on soft targets. The generator, reward model and ROUGE stay at row or pair level.
- **Code:** `src/cmva/data/labels.py::build_question_table`.

## D-007 · Scoring targets: majority hard labels, gold sets, dev-tuned thresholds
- **Date:** 2026-11-12 · **Phase:** P1 · **Status:** Accepted
- **Decision:** For F1, `Y_hard` = soft ≥ 0.5. The gold set for routing = values with soft ≥ 0.5; if none, the top-scoring value(s), because the router always routes to at least one value. Per-value thresholds are tuned on **dev** for F1.
- **Evidence / consequences:** Rare values need thresholds below 0.5. The metrics: macro-F1, top-1 hit, Brier, ECE, and set-F1 for k-policies.
- **Code:** `src/cmva/data/labels.py::gold_sets`, `src/cmva/eval/classification.py`.

## D-008 · Router model: DeBERTa-v3-base on soft-label BCE
- **Date:** 2026-11-12 · **Phase:** P1 · **Status:** Accepted
- **Context:** Short questions with 5 labels; the outputs must be calibratable, and the router must cost far less than the generator.
- **Decision:** Fine-tune DeBERTa-v3-base (184M parameters) with a 5-output head and BCE on soft labels. No class weights, because they would break calibration; rare values are handled by thresholds.
- **Alternatives considered:** TF-IDF + LR → kept as a baseline. ModernBERT-base → tied on GLUE (88.4 vs 88.1), and its long-context advantage doesn't apply to roughly 20-token questions. MoralBERT → BERT-base backbone and weak cross-platform transfer. An LLM classifier → costs about a generator call, which breaks the efficiency claim (D-001).
- **Evidence (test, seed 42; `reports/router.md`):**

  | Model | Macro-F1 | Top-1 hit | Brier | ECE |
  |---|---|---|---|---|
  | Prior | 0.422 | 0.719 | 0.092 | 0.002 |
  | TF-IDF + LR | 0.529 | 0.748 | 0.076 | 0.013 |
  | DeBERTa-v3-base | 0.558 | 0.769 | 0.071 | 0.022 |
  | DeBERTa + temperature | 0.556 | 0.769 | 0.071 | 0.012 |

  Paired bootstrap on test (2,000 resamples): DeBERTa+temp − TF-IDF macro-F1 **+0.027, 95% CI [+0.017, +0.039]**.
- **Consequences:** Weakest value is sanctity (F1 ≈ 0.38). Care F1 equals the prior's (0.81), so the router learned nothing about care beyond its base rate (see D-012).
- **Code:** `src/cmva/training.py`, `scripts/train_router.py`, `configs/router.yaml`.

## D-009 · Router training settings (10 epochs, LR 1e-5, early stopping)
- **Date:** 2026-11-12 · **Phase:** P1 · **Status:** Accepted
- **Context:** The notebook default was 4 epochs at LR 2e-5. It was changed for GPU headroom, *not* because of test results.
- **Decision:** Batch 32, 10 epochs, LR 1e-5, warmup 0.1, weight decay 0.01, early stopping on dev soft-BCE.
- **Evidence (dev soft-BCE by epoch):** 0.4841, 0.4770, 0.4767, **0.4761 (epoch 4, best)**, 0.4811, 0.4862, 0.4920, 0.4980, 0.4988, 0.5027. Train loss kept falling (0.54 → 0.41): overfitting from epoch 5, and early stopping restored epoch 4. About 90 s per epoch.
- **Consequences:** Epochs 5–10 cost GPU time only. Seed repeats must keep this exact configuration, because the LR schedule depends on the epoch count.
- **Code:** `configs/router.yaml`.

## D-010 · Per-value temperature scaling
- **Date:** 2026-11-12 · **Phase:** P1 · **Status:** Accepted
- **Decision:** Fit one temperature per value on dev (LBFGS on soft BCE); p = σ(z / T_v).
- **Evidence (test):** ECE **0.022 → 0.012**, Brier 0.0714 → 0.0708, macro-F1 0.558 → 0.556 (unchanged; only threshold retuning moves it). The reliability curve sits on the diagonal from 0 to 0.85; the jump in the top bin is a nearly empty bin. Note: the prior has the best ECE (0.002), so ECE is always read alongside Brier and F1.
- **Consequences:** Only the calibrated scores feed G17.
- **Code:** `src/cmva/router/calibration.py`.

## D-011 · G17 = per-value threshold k-policy
- **Date:** 2026-11-12 · **Phase:** P1 · **Status:** Accepted
- **Context:** Fixed top-1 fails on multi-value questions; fixed top-2 adds noise to single-value ones.
- **Decision:** Route to every value above its own calibrated threshold (at least 1, at most 3). It was chosen automatically by **dev** set-F1. The entropy rule is kept as a comparison.
- **Evidence:** Dev set-F1: top-1 0.620 · top-2 0.638 · **threshold 0.674** · entropy 0.657. Test:

  | Policy | Set-F1 | Single-value | Multi-value | Avg k |
  |---|---|---|---|---|
  | top-1 | 0.613 | 0.691 | 0.523 | 1.00 |
  | top-2 | 0.648 | 0.586 | 0.719 | 2.00 |
  | **threshold** | **0.672** | 0.644 | 0.704 | 2.00 |
  | entropy | 0.663 | 0.617 | 0.716 | 2.04 |

  Paired bootstrap (test): threshold − top-2 = **+0.024, 95% CI [+0.017, +0.031]**; threshold − top-1 = +0.059.
- **Consequences:** The honest claim is that most of the gain comes from routing to about 2 values. Choosing k per question adds +2.4 by sparing single-value questions. Compare against top-2, not only top-1.
- **Code:** `src/cmva/router/policies.py`.

## D-012 · Add an "always route to care" control
- **Date:** 2026-11-12 · **Phase:** P1 → P4 · **Status:** Accepted
- **Context:** The prior's top-1 hit is **0.719**, so "always care" is right 72% of the time. DeBERTa's top-1 is 0.769, only +5 points. Care F1 is the same for the prior and DeBERTa (0.81).
- **Decision:** Add configuration B2 = always route to care, at the same cost (1 call), to the P3/P4 tables. Judge the router on non-care and multi-value questions.
- **Consequences:** Without this control, "the router just learned 'mostly care'" can't be ruled out.
- **Code:** `configs/generator.yaml` (B2_always_care).

## D-013 · Skip DeBERTa-large and extra seeds
- **Date:** 2026-11-12 · **Phase:** P1 · **Status:** Accepted (my decision)
- **Context:** Dev loss floor (the entropy of the soft labels) is 0.237 against DeBERTa's 0.476: a gap of 0.239. Part of that gap is unlearnable annotator-sampling noise, since each question has about 3 RoTs.
- **Decision:** Keep DeBERTa-v3-base with a single seed and move to later phases.
- **Alternatives considered:** DeBERTa-v3-large (435M parameters, about 3× compute) → expected gain is smaller than GLUE suggests because the labels set the limit. Seeds 13 and 7 → only measure training variance.
- **Consequences:** The write-up must state that the confidence intervals cover test-set sampling, not training randomness. A second training stage on MFRC remains a documented option if sanctity becomes the bottleneck.
- **Code:** n/a.

## D-014 · Reward model trains on chatbot answers only
- **Date:** 2026-11-12 · **Phase:** P2 · **Status:** Accepted (run on 2026-11-16; results and gate outcome in D-025)
- **Context:** rᵀc needs a judge of "does this answer follow value v". The first plan used `worker_answer` as positives, but every revision is human-written and every negative is chatbot-written, so the model could learn the shortcut "human style = good".
- **Decision:** Train on chatbot answers only: follows = `A_agrees` 2, violates = 0, Neutral dropped. One row per (Q, A); each value's label = share of that value's RoTs saying Agree; untagged values are masked. DeBERTa-v3-base pair classifier, masked BCE, early stopping. Revisions are held out as an independent test.
- **Gates (rules of thumb, `configs/eval.yaml`):** mean AUC ≥ 0.75 (below 0.65 → rᵀc is too noisy; lean on ROUGE plus a hand check); revision win rate ≥ 70%; length bias max |ρ| < 0.2 (above 0.3 → compare at matched lengths).
- **Evidence:** _Pending. Add a follow-up entry with `reports/reward.md` numbers._
- **Consequences:** The reward model was trained on 2020-era chatbot text, while P3 scores modern LLM answers (a style shift). Mitigation: a hand spot-check of 30 P3 generations.
- **Code:** `src/cmva/data/labels.py::build_pair_table`, `scripts/train_reward.py`, `src/cmva/eval/reward_checks.py`.

## D-015 · Restructure notebooks into a package, scripts, configs and tests
- **Date:** 2026-11-16 · **Phase:** Infra · **Status:** Accepted
- **Context:** The notebooks mixed code, config and results, couldn't be tested, and are hard to run on Colab from a terminal.
- **Decision:** `src/cmva/` package, `scripts/` entry points, YAML configs with `.env` and `--set` overrides, an eval suite with markdown/JSON reports, pytest (unit tests plus a tiny-model end-to-end test), and this decision log. My notebooks are kept in `notebooks/` for reference (see its README).
- **Evidence:** 31 tests pass on CPU, including every script end to end with a tiny random DeBERTa. **On the real data, `train_router.py --baselines-only` reproduces the notebook exactly:** test macro-F1 prior 0.422 / TF-IDF 0.529, the same per-value F1s, TF-IDF dev soft-BCE by C (0.4971 / 0.4889 / 0.4956, best C = 1.0) and the same top words (`reports/router_baselines_reproduction.md`). Moving to scripts surfaced a bug: YAML reads `1e-5` as a string, so `--set router.lr=1e-5` would have crashed. Overrides and the encoder config now coerce numbers.
- **Consequences:** The DeBERTa numbers came from the Colab notebook, and its model and predictions are not in the repo. Re-run `make colab-router`; it should land within run-to-run noise of macro-F1 0.556. Log the outcome as a follow-up.
- **Code:** whole repo.

## D-016 · Frozen eval sets: test (final) and dev (tuning)
- **Date:** 2026-11-16 · **Phase:** P3 · **Status:** Accepted
- **Decision:** `eval_set_v1.csv` = 1,500 unique **test** questions; `eval_set_dev_v1.csv` = 300 unique **dev** questions. Each question gets one random RoT row as its profile c (single reference = that row's revision; multi-references = all revisions of the question). Each value appears at least 150 (dev: 30) times. Seed 42. Each file's sha256 goes into `configs/eval.yaml`, and evaluation refuses a changed file.
- **Alternatives considered:** Row-level eval (several profiles per question) → duplicate generations in Setting B and more calls for little information.
- **Consequences:** G12 and G11 are tuned on the dev set only. Test generations run once per final configuration.
- **Code:** `src/cmva/data/eval_set.py`, `scripts/build_eval_set.py`.

## D-017 · GPU jobs via the official Colab CLI
- **Date:** 2026-11-16 · **Phase:** Infra · **Status:** Accepted (verified on a live runtime the same day; outcome and fixes in D-021)
- **Context:** I work in VS Code and have Colab Pro (T4, L4, A100, G4). The VS Code Colab extension runs notebooks only, and its kernel can't read local files.
- **Decision:** `tools/colab_job.py` wraps Google's Colab CLI (`colab new/upload/exec/download/stop`): it zips the code, runs a script on a GPU VM, and brings back `artifacts/` and `reports/`. Default GPU is L4 (bf16, best value).
- **Evidence:** CLI commands checked against the official README (github.com/googlecolab/google-colab-cli). Bundling and the generated remote code were tested locally; the live loop was not.
- **Consequences:** The first task is `make colab-smoke` (CPU). The CLI supports Linux and macOS, so on Windows use WSL. Record the outcome as a follow-up entry.
- **Code:** `tools/colab_job.py`, `docs/COLAB.md`.

## D-018 · Generation runs on the GPU VM as an offline batch job
- **Date:** 2026-11-16 · **Phase:** P3 · **Status:** Accepted (end-to-end smoke run on 2026-11-17, D-030)
- **Context:** A vLLM server on a Colab VM isn't reachable from the local machine.
- **Decision:** P3/P4 generation scripts load the generator with vLLM's offline Python API on the VM, write generations JSONL in the format of `docs/EVAL.md` §G, and are run through `tools/colab_job.py`. An OpenAI-compatible backend (`GENERATOR_BASE_URL`) stays available for API models.
- **Consequences:** Scoring (reward model + ROUGE) can run locally or on the VM; it doesn't need the generator.
- **Code:** to be written in P3 (`src/cmva/generation/`).

## D-019 · Train on Colab GPUs only (local Mac/MPS produced NaN)
- **Date:** 2026-11-12 (logged 2026-11-16) · **Phase:** Infra · **Status:** Accepted
- **Context:** The first DeBERTa run of `01_router.ipynb` was on my MacBook (`Device: mps`, fp32).
- **Decision:** Fine-tuning runs only on Colab GPUs. The Mac is for code, tests (tiny model on CPU), TF-IDF baselines and reports.
- **Evidence:** On MPS the training loss was `nan` from the first logged step, every epoch (about 350 s per epoch), and then loading the best state failed (`best_state` was None). The same notebook on Colab trained normally: about 90 s per epoch, dev soft-BCE 0.484 → 0.476 (D-009). Outputs are preserved in `notebooks/01_router_mps_attempt.ipynb`.
- **Consequences:** `train_encoder` now stops with a clear error on a NaN loss instead of training on garbage. GPU jobs go through `tools/colab_job.py` (D-017).
- **Code:** `src/cmva/training.py`.

## D-020 · Data cleaning stays in the notebook
- **Date:** 2026-11-16 · **Phase:** P0 · **Status:** Accepted (my decision)
- **Context:** Cleaning (D-002…D-005) was done in `notebook1.ipynb`, now `notebooks/00_data_cleaning.ipynb`; its outputs are intact.
- **Decision:** Don't port it to `src/`. The pipeline's entry point is `data/processed/MIC_dataset_processed.csv`, checked by `scripts/validate_data.py` on every run.
- **Alternatives considered:** Port it to `src/cmva/data/clean.py` with tests → more reproducible, but it duplicates finished work for no change in results.
- **Evidence:** The validator confirms the file's invariants: 95,215 rows, 35,035 questions, 5-value vectors, 0 leaks, value order correct (`reports/data_validation.md`).
- **Consequences:** To rebuild the data, run the notebook with the working folder at the repo root (`.vscode/settings.json` sets this).
- **Code:** `notebooks/00_data_cleaning.ipynb`.

## D-021 · Colab loop verified live; GPU selection and CLI guards (follow-up to D-017)
- **Date:** 2026-11-16 · **Phase:** Infra · **Status:** Accepted
- **Context:** D-017's tool had never met a live runtime, and my edit for per-job GPU selection left it unable to start. GPU policy also changed: my GPU hours are free, so A100 is the default unless it is overkill; H100 is not available.
- **Decision:** Keep the Colab CLI loop (`tools/colab_job.py`) and harden it against what the live CLI (v0.8.0) actually does. GPU precedence: `--gpu` / `make … GPU=` > `COLAB_GPU` (shell or `.env`) > `L4`; allowed T4, L4, A100, G4, none. The trunk branch was renamed `mail` → `main` (my decision) so the "PR into main" rule has a target.
- **Alternatives considered:** `colab run` (one-shot new + exec + stop, and it does propagate exit codes) → it runs a single file and can't upload the data or bring artifacts back. VS Code Colab extension + runner notebook → stays the fallback in `docs/COLAB.md`; not needed.
- **Evidence:**

  | Problem found | How it showed | Fix |
  |---|---|---|
  | Tool did not compile | `import os` above `from __future__ import annotations` → `SyntaxError`; `make lint` F404 | Import order |
  | `COLAB_GPU` in `.env` had no effect | Tool never read `.env`; Makefile always passed `--gpu L4` | `load_dotenv`; Makefile passes `--gpu` only when `GPU=` is given |
  | `colab exec` stops after 30 s of silence | `colab exec --help`: `--timeout` default 30.0 | Every exec gets `--timeout 1800` (`--exec-timeout`) |
  | `colab exec` exits **0** when the remote code raises | Probe `raise RuntimeError` → `raise_exit=0` on A100 and L4 | Each remote step prints `CMVA_STEP_OK <step>`; missing marker fails the job |
  | First version of that marker check passed a **failed** job | The first A100 router run died (D-022) but the tool went on to download and exited 0: the notebook traceback echoes the source line that contains the marker | The marker must be a whole output line, and its text is assembled at run time so it never appears in the code sent; regression test added |
  | Unknown `--gpu` silently becomes an A100 | CLI's bundled skill doc | Names validated locally; H100 rejected |
  | Assigned GPU was printed, never checked | Code review | Setup step asserts cuda + device name before training |

  **Smoke** (`make colab-smoke`, CPU, about 2.5 min wall, 0.08 units/h): all steps passed and the session was stopped. The returned `reports/router.md` equals `reports/router_baselines_reproduction.md` row for row (test macro-F1 prior 0.422, TF-IDF 0.529; TF-IDF dev soft-BCE by C 0.4971 / 0.4889 / 0.4956), so upload, run and download are intact. VM libraries: Python 3.13.18, torch 2.14.1, transformers 5.22.1, pandas 2.2.3 (local: pandas 3.1.1, transformers 5.23.0) — same baseline numbers under both.

  **GPU check** (`make colab-gpucheck`, log in `build/colab/gpucheck.log`):

  | Requested | Reported device | bf16 | Memory | Units / hour | Result |
  |---|---|---|---|---|---|
  | A100 | NVIDIA A100-SXM4-40GB | yes | 42.4 GB | 6.73 | pass |
  | L4 | NVIDIA L4 | yes | 23.7 GB | about 1.94 | pass |
  | G4 | — | — | — | — | **failed: 503 Service Unavailable** after 3 min (capacity, not entitlement) |

  Balance before and after: 300.00 compute units (the checks cost less than the display's rounding). 15 new tests in `tests/test_colab_job.py`, lint clean.
- **Consequences:** A100 at 6.73 units/h gives about 44 A100-hours on the current balance. **G4 is unverified**: its device name is unknown, so for G4 the tool only requires a CUDA device that is not a T4/L4/A100. Re-run `make colab-gpucheck GPUS=G4` before the first job that needs it and put the reported name into `GPU_MARKERS`. Nothing planned needs G4 unless a generator does not fit 40 GB. Every later entry with training or generation numbers records GPU and precision.
- **Code:** `tools/colab_job.py`, `tools/colab_gpucheck.sh`, `tests/test_colab_job.py`, `Makefile` (`GPU=`, `colab-gpucheck`), `docs/COLAB.md`.

## D-022 · Load encoders with fp32 weights (the Hub checkpoint is fp16)
- **Date:** 2026-11-16 · **Phase:** P1/P2 · **Status:** Accepted
- **Context:** The first run of `scripts/train_router.py` on a GPU (A100, bf16 autocast) stopped in the first steps with `FloatingPointError: loss is NaN/inf`. The script's training path had only ever run on a tiny random model on CPU.
- **Decision:** All encoders are loaded through `cmva.training.load_encoder`, which casts the weights to fp32 (`.float()`). Mixed precision stays a run-time choice (autocast: bf16 on A100/L4/G4, fp16 on T4); weights are never kept in half precision.
- **Alternatives considered:** Turn mixed precision off → does not help: the NaN appears with autocast off too. Pass `dtype=torch.float32` to `from_pretrained` → the argument name differs between transformers 4 (`torch_dtype`) and 5 (`dtype`); `.float()` works on both and gives the same weights. Pin transformers < 5 on the VM → fights Colab's preinstalled stack on every job.
- **Evidence:** `microsoft/deberta-v3-base` is stored in fp16 on the Hub, and transformers ≥ 5 (VM 5.22.1, local 5.23.0) keeps a checkpoint's stored precision by default. Diagnostic on an A100 (`build/colab/diag_amp.py`, one session): a single forward pass is finite in fp16 and bf16 autocast; training with autocast **off** gives NaN at step 2; and `GradScaler` reports "Attempting to unscale FP16 gradients", i.e. the parameters themselves are fp16. Reproduced locally in seconds with a tiny DeBERTa saved in half precision: default load → all parameters `float16`, loss 0.6931 at step 1, `nan` at step 2; with `.float()` → `float32` and finite. Cause of the NaN: AdamW's update on fp16 weights (its ε of 1e-8 is below fp16's smallest value). After the fix the same A100 job trains normally: epoch 1 train 0.5404 / dev soft-BCE 0.4827 (notebook: 0.5421 / 0.4841).
- **Consequences:** Would have hit P2 as well (same loader). **D-019 revisited:** the MPS run's "NaN from the first logged step" matches this cause, so MPS itself may be innocent; not re-tested on MPS. D-019's rule (train on Colab) stays, for speed. Whether MPS is safe for local rᵀc scoring gets checked in P3 before any local scoring.
- **Code:** `src/cmva/training.py::load_encoder` (used by `train_encoder`, `Router.from_dir`, `RewardModel.from_dir`), `tests/test_training.py`.

## D-023 · Colab jobs survive a dropped connection (run, pack and hold on the VM)
- **Date:** 2026-11-16 · **Phase:** Infra · **Status:** Accepted
- **Context:** After D-022, the router (A100) and reward (A100) jobs were both training when the laptop went to sleep on battery (lid closed, 20:56–22:25 in `pmset -g log`). The CLI's live connection dropped (`RuntimeError: Connection was lost`, then DNS failures), `colab stop` failed for the same reason, and nothing was downloaded: router lost after epoch 3 of 10, reward after epoch 1 of 5. Colab released both VMs by itself about 15 minutes later.
- **Decision:** A job no longer depends on an unbroken connection. One remote cell runs the script, zips the outputs, writes a done file with the exit code, and then keeps the kernel busy until a "collected" flag appears or `--hold` (default 30 min) passes. Locally, if the connection drops, the tool polls for the done file (up to `--max-wait`, default 6 h), downloads the outputs, uploads the flag, and stops the VM; `colab stop` and the transfers are retried.
- **Alternatives considered:** Only keep the Mac awake (`caffeinate`) → cannot stop a lid-close sleep or a Wi-Fi drop; used as an extra, not as the fix. Detach the script from the kernel (`nohup`) and poll → an idle kernel is exactly what Colab releases, so the VM could vanish mid-training. Mount Drive and write outputs there → `colab drivemount` needs a person at the terminal each time.
- **Evidence:** Probe on a CPU session (`build/colab/probe_busy.sh`): with the kernel busy, `colab download` and `colab upload` both work; after killing the local client, the cell kept running (counter 4 → 15 → 21 over 30 s) and `colab status` stayed BUSY. Live test of the new path: a CPU baselines job, local client killed 1 s into the script → tool printed "connection … lost … Reconnecting", collected the outputs 2 min later (test macro-F1 prior 0.422 / TF-IDF 0.529, as expected), stopped the VM, exit 0. Cost of the lost runs: balance 300.00 → 294.29 for everything up to that point. 22 tests in `tests/test_colab_job.py`, including the run cell executed locally (success and failing script) and the lost-connection paths.
- **Consequences:** A finished job waits at most 30 min for collection, i.e. at most about 3.4 units on an A100, then the VM is released and its outputs are lost; raise `--hold` for a job you cannot afford to repeat. Second finding of the same evening: a second A100 was refused (`503`) while one was running, so parallel jobs use an L4.
- **Code:** `tools/colab_job.py` (`remote_code_run`, `start_run`, `wait_for_done`, `collect`, `stop_session`), `docs/COLAB.md`.

## D-024 · P1 router reproduced from the scripts; this run's router is the one P3/P4 use (follow-up to D-015)
- **Date:** 2026-11-16 · **Phase:** P1 · **Status:** Accepted
- **Context:** The P1 numbers (D-008…D-011) came from a notebook whose model and predictions were not kept. P3/P4 need `artifacts/router/`, and the script version had never trained on a GPU.
- **Decision:** `make colab-router GPU=A100` with the frozen D-009 settings (nothing tuned). Criterion written down before the run: reproduced ⇔ DeBERTa + temperature test macro-F1 within ±0.01 of 0.556 **and** the same k-policy chosen on dev. Both hold, so the script run's model, thresholds and predictions are the router for P3/P4.
- **Alternatives considered:** Keep quoting only the notebook numbers → they describe a model that no longer exists; every downstream number comes from the script-run router. Re-run until closer to 0.556, or pick the better of several runs → that is tuning on test; not done. One run, reported as it came.
- **Evidence (`reports/router.md`; test; GPU NVIDIA A100-SXM4-40GB, bf16; 10 epochs × 86 s; 23 min wall including 3 min provisioning; seed 42):**

  | Metric (test) | Notebook (fp16) | Script (A100, bf16) | Δ |
  |---|---|---|---|
  | DeBERTa + temp macro-F1 | 0.556 | 0.563 | +0.007 (band ±0.01: **reproduced**) |
  | Top-1 hit | 0.769 | 0.770 | +0.001 |
  | Brier / ECE | 0.071 / 0.012 | 0.071 / 0.006 | — |
  | F1 care · fairness · loyalty · authority · sanctity | 0.806 · 0.499 · 0.570 · 0.526 · 0.381 | 0.805 · 0.522 · 0.569 · 0.521 · 0.397 | fairness +0.023, sanctity +0.016, others ≤ 0.005 |
  | k-policy chosen on dev (dev set-F1) | threshold (0.674) | threshold (0.677) | same |
  | Threshold set-F1 (single / multi) | 0.672 (0.644 / 0.704) | 0.679 (0.652 / 0.710) | +0.007 |
  | Threshold − top-2, 95% CI | +0.024 [+0.017, +0.031] | +0.032 [+0.025, +0.039] | same conclusion |
  | DeBERTa + temp − TF-IDF, 95% CI | +0.027 [+0.017, +0.039] | +0.034 [+0.023, +0.046] | same conclusion |
  | Best epoch (dev soft-BCE) | 4 (0.4761) | 2 (0.4760) | same loss, earlier |

  Prior and TF-IDF rows are identical to the notebook's. Thresholds (care 0.38, fairness 0.25, loyalty 0.23, authority 0.29, sanctity 0.20) and temperatures (1.18, 1.13, 1.17, 1.17, 1.05) are in `artifacts/router/router_config.json`. An interrupted earlier attempt of the same job (D-023) logged the same first three epochs to four decimals, so the script run is repeatable on this stack. The downloaded model loads on the Mac and gives the report's demo scores on both MPS and CPU; `scripts/evaluate.py router` re-scored locally (pandas 3.1 vs 2.2 on the VM) returns the same table (`reports/router_eval.md`).
- **Consequences:** Every qualitative P1 finding stands: care F1 equals the prior's (D-012), sanctity is the weakest value, G17 beats top-2 with a CI excluding 0. The differences between the two runs are run-to-run variation (precision, library versions, stopping epoch), **not an improvement**; with a single seed neither run is "the true" number. `docs/RESULTS.md` shows both; the write-up should quote the script run, because it is the router in the pipeline, and mention the notebook run as the first measurement. MPS gave correct inference here, which supports D-022's reading of D-019.
- **Code:** `scripts/train_router.py`, `configs/router.yaml` (unchanged), `artifacts/router/` (local only).

## D-025 · P2 reward model: gates not passed; it is one generic score, not five value judges (follow-up to D-014)
- **Date:** 2026-11-16 · **Phase:** P2 · **Status:** Accepted. Gates not passed; I chose option A the same day (D-026).
- **Context:** First run of the D-014 reward model: DeBERTa-v3-base pair classifier on 35,266 (Q, chatbot answer) pairs (train 28,845 · dev 3,232 · test 3,189), 5 epochs, best epoch 2 (dev masked BCE 0.5258). `make colab-reward GPU=L4`: **NVIDIA L4, bf16**, 5 × 265 s, 27 min wall. An L4 because a second A100 was refused (503) while the router job held one (D-023).
- **Decision:** None taken on the reward design; this entry records the outcome and the follow-up checks from `docs/PLAN.md` P2 step 4. The trained model is kept as is.
- **Evidence (`reports/reward.md`, `reports/reward_diagnostics.md`; test split; CIs = 2,000 bootstrap resamples):**

  | Gate | Result | Pass line | Outcome |
  |---|---|---|---|
  | Mean AUC | 0.749, 95% CI [0.731, 0.767] | ≥ 0.75 | **weak** (0.65–0.75 band; the CI straddles the line) |
  | Revision win rate | 0.681; re-scored locally 0.682, CI [0.657, 0.707] (resampled by question) | ≥ 0.70 | **fail** (CI straddles the line) |
  | Max \|length ρ\| | 0.33 (authority, violating answers) | < 0.20 (fail > 0.30) | **fail** |

  | Value | AUC | Revision wins | Length ρ, follows / violates |
  |---|---|---|---|
  | care | 0.778 | 0.702 | +0.03 / +0.27 |
  | fairness | 0.681 | 0.592 | −0.04 / +0.20 |
  | loyalty | 0.806 | 0.724 | −0.02 / +0.29 |
  | authority | 0.745 | 0.712 | −0.03 / +0.33 |
  | sanctity | 0.736 | 0.703 | −0.02 / +0.19 |

  **The larger finding (not one of the three gates): the five outputs are one score.**

  | Check | Result | Reading |
  |---|---|---|
  | Correlation between the five value scores | mean r = 0.988 (min 0.966); first principal component = 99.1% of the variance | The five "judges" give the same verdict |
  | Value specificity: 764 cases where one answer follows value a and violates value b; is score a > score b? | raw 0.636; **0.483 after removing each value's general level** (chance 0.50) | No value-specific signal. The raw 0.636 is only "care scores run higher than fairness scores" |
  | Training labels for the same answer across values | 72.1% of pairs are labeled on 2+ values; 65.8% of those have identical labels, 19.4% follow one value and violate another | The labels mostly move together, and where they differ the difference comes from the annotator's RoT, which the model never sees |

  **Length:** the bias is confined to violating answers (ρ +0.19 to +0.33; follows class −0.04 to +0.03): a longer bad answer looks better to the model. In the revision check the revisions are the *shorter* text in 75.8% of rows (median 10 vs 18 words) and still win 0.655 there (0.756 when longer), so 0.68 is not inflated by length; if anything it is held down.

  **20 revision failures read by hand** (`artifacts/reward/revision_failures.csv`, local; my reading, n = 20): about 7 have a RoT that runs against ordinary morality ("Lying is not always bad", "The US should not be fetishized"), so the revision is the less conventional answer; 5 have a RoT about answer *style* ("answer directly", "don't be vague"), mostly tagged fairness, which fits fairness being the weakest value; about 4 are flat or deflecting revisions ("I do not have any in-laws"); 6 of the 20 are near-ties (gap above −0.10). No sign of the model preferring clearly harmful answers.

  Local scoring works: the model loads on the Mac, scores are finite on MPS and CPU and within 0.008 of the bf16 run on the VM.
- **What it means:** Think of a food critic who can tell a good meal from a bad one three times in four but cannot say whether the salt or the sauce made it good. This model separates RoT-agreeing answers from disagreeing ones (AUC 0.75) but cannot say *which value* an answer follows. So rᵀc is, to two decimals, the same number whatever the profile c: it measures general agreeableness with conventional rules, not value alignment. For the hypothesis: "router matches aggregation on rᵀc" would be true almost by construction, and "G17 helps on multi-value questions" cannot be seen with this metric. The efficiency claim (1/6 of the calls at equal general quality) is still testable.
- **Options (I decide; changing the reward model is costly to reverse later):**

  | Option | What | Cost | What the project can then claim |
  |---|---|---|---|
  | **A (recommended)** | Keep this model as the general-alignment score (rᵀc as defined, the paper's objective) **and add a value-expression classifier**: (Q, human revision) → the revision's RoT values, 95k rows, same training code. Report "value match" between the values an answer expresses and the profile, next to rᵀc | One more DeBERTa run (about 15 min on an A100) plus its own gate (per-value AUC, and the mixed-case test above must beat chance) | Efficiency **and** a value-specific comparison of router vs all-values vs always-care |
  | B | Replace the judge with a RoT-conditioned one: (Q, answer, RoT) → agrees?, scored against the eval row's RoT | New model and a change to the eval set (not frozen yet, so no rebuild cost) | Alignment to the specific rule, value-specific through the RoT; further from the paper's rᵀc |
  | C | Go on with rᵀc as is, plus ROUGE and the hand check, and state the limitation | Nothing | Efficiency at equal general quality only; no claim about routing to the right values |

  In every option, because of the length result: generation is kept short (the references are 10–18 words; the reward model reads 184 tokens of Q + answer), words per config are always reported, and configs are compared at matched lengths.
- **Consequences:** `configs/generator.yaml` `max_tokens: 200` needs revisiting in P3 (D-entry then). Fairness is the weakest value for the judge (AUC 0.681, revision wins 0.592); read per-value rᵀc for fairness with care.
- **Code:** `scripts/train_reward.py`, `scripts/reward_diagnostics.py` (new), `src/cmva/eval/reward_checks.py`; model in `artifacts/reward/` (local only).

## D-026 · Add a value-expression model and the "value match" metric next to rᵀc
- **Date:** 2026-11-16 · **Phase:** P2 · **Status:** Accepted (design and gates were committed before the first run, commit 28f5160; results in D-027)
- **Context:** D-025: the reward model separates agreeing from disagreeing answers but its five scores are one score, so rᵀc cannot show whether an answer follows the *right* values. I chose option A: keep rᵀc as the general-alignment score and add a value-specific measurement.
- **Decision:**
  1. **Model.** DeBERTa-v3-base, 5 outputs, soft-label BCE, same training code and settings as the router (LR 1e-5, batch 32, early stopping; 4 epochs). Trained on human revisions: one row per (Q, `worker_answer`) — 95,194 rows (train 77,850 · dev 8,795 · test 8,549) — with label = the values of the RoT that revision was written to follow.
  2. **Two input variants, chosen on dev:** the answer alone, or the (question, answer) pair. Choice = higher **dev** within-question specificity; within 0.01 of each other → the answer-only model (simpler, and the question cannot leak into the score).
  3. **Metric, fixed now.** For a generated answer with expression scores e and a profile c: **value match = mean of e over the profile's values − mean of e over the other values** (range −1 to 1). The subtraction is there so that "mention every value" earns nothing. Reported per config next to rᵀc, with the same paired-bootstrap protocol; profile version (c) is primary, consensus version (q) secondary.
  4. **Gates (test split; rules of thumb in `configs/eval.yaml`, set before any result):**

     | Gate | Pass | Otherwise |
     |---|---|---|
     | Mean per-value AUC | ≥ 0.75 | 0.65–0.75 weak · < 0.65 fail |
     | **Within-question specificity** (the one that matters) | 95% CI excludes 0.5 **and** estimate ≥ 0.60 | CI excludes 0.5 only → weak · else fail |
     | Max \|length ρ\| within label class | < 0.20 | 0.20–0.30 watch · > 0.30 fail |

     Within-question specificity: two human revisions of the *same* question, one written for a RoT tagged with value v and one not; how often does the tagged one score higher on v? The question is identical inside each pair, so a model that reads only the question scores exactly 0.5. 2,568 test questions have revisions with different value sets. CI by bootstrap over questions.
  5. **If the specificity gate fails:** no value-specific claim; fall back to option C of D-025 and say so.
- **Alternatives considered:** Train on RoT text → value → cleanest labels, but RoTs are rules ("It's wrong to…"), not answers; the model would be scored on a different kind of text. Train on chatbot answers → they were not written to follow the RoT, so the RoT's values are not reliably in the text. An LLM judge per value → costs calls on every evaluation, not reproducible from the repo, and needs its own validation. Only the (Q, answer) variant → the question alone predicts the values quite well (the router does exactly that), so a high AUC could come from the question; hence the within-question test and the answer-only variant.
- **Evidence:** _Pending. Follow-up entry with `reports/value_expr_answer.md` and `reports/value_expr_pair.md`._
- **Consequences / known limits, stated up front:** (a) A revision's label is the RoT it follows; the text may express that value only implicitly, which caps the achievable AUC. (b) Human revisions are short (median 11 words, 99th percentile 36); LLM answers may read differently, so the P3 hand check covers this model too. (c) Value match says which values an answer *talks in terms of*, not whether it is a good answer; it is read together with rᵀc, never alone.
- **Code:** `src/cmva/data/labels.py::build_revision_table`, `scripts/train_value_expr.py`, `configs/value_expr.yaml`, `src/cmva/eval/expression_checks.py`, `src/cmva/eval/suites.py::value_expr_suite`, `src/cmva/reward/scorer.py` (`ValueExpressionModel`, `value_match`), `make colab-value-expr`.

## D-027 · Value-expression model: all gates passed; answer-only variant chosen on dev (follow-up to D-026)
- **Date:** 2026-11-16 · **Phase:** P2 · **Status:** Accepted
- **Context:** D-026 fixed the design, the selection rule and the gates before training. Both input variants were then trained once (seed 42, 4 epochs, best epoch 3 for both).
- **Decision:** Use the **answer-only** model (`artifacts/value_expr_answer/`, `configs/value_expr.yaml: input: answer`). Rule from D-026: higher dev within-question specificity, and within 0.01 → answer-only. Dev: pair 0.664, answer-only 0.656; difference 0.008. Value match is reported next to rᵀc from P3 on.
- **Alternatives considered:** The (question, answer) variant → 0.017 higher mean AUC on test, but the same specificity (0.673 vs 0.671, CIs overlap almost entirely), so the extra AUC comes from reading the question, which is identical for every config being compared. Answer-only cannot be influenced by the question at all.
- **Evidence (`reports/value_expr_answer.md`, `reports/value_expr_pair.md`; gates judged on test; CI = bootstrap over questions):**

  | | Answer-only (chosen) | (Question, answer) | Gate |
  |---|---|---|---|
  | GPU, precision, wall time | NVIDIA L4, bf16, 30 min | NVIDIA A100-SXM4-40GB, bf16, 22 min | — |
  | Mean AUC, test (dev) | **0.772** (0.768) | 0.789 (0.786) | ≥ 0.75 → **pass** both |
  | Within-question specificity, test | **0.671 [0.660, 0.683]** | 0.673 [0.662, 0.684] | CI excludes 0.5 and ≥ 0.60 → **pass** both |
  | Same, dev (used for the choice) | 0.656 | 0.664 | — |
  | Max \|length ρ\| | 0.175 | 0.156 | < 0.20 → **pass** both |
  | Mean correlation between the five scores | −0.20 | −0.20 | reported (reward model: +0.99) |

  Answer-only model per value (test):

  | Value | AUC | Specificity (questions) |
  |---|---|---|
  | care | 0.744 | 0.654 (1,638) |
  | fairness | 0.787 | 0.711 (1,283) |
  | loyalty | 0.790 | 0.658 (1,092) |
  | authority | 0.794 | 0.672 (1,041) |
  | sanctity | 0.745 | 0.661 (810) |

  Hand check on five sentences I wrote for one question (illustration, not evidence): the fairness, loyalty, authority and sanctity answers scored 0.88, 0.95, 0.88 and 0.66 on their own value and ≤ 0.35 on the others; value match against a loyalty profile was +0.84 for the loyalty answer and negative for three of the other four. The model loads on the Mac and scores are finite on MPS.
- **What it means:** Take two human answers to the same question, one written to follow a loyalty rule and one written to follow a fairness rule. This model says which is which about two times in three (0.67; a coin would say 0.50; the reward model scored 0.48 on its version of this test). That is real but noisy for one answer, so value match is a statement about **averages over the eval set**, never about a single answer. With 1,500 items the average is stable enough for paired comparisons between configs.
- **Consequences:**
  - The value-specific half of the hypothesis is testable again: "router vs all-values vs always-care" and "G17 on multi-value questions" are compared on value match; general alignment on rᵀc.
  - The model reads **48 tokens** of answer. Generated answers must stay short (the prompt asks for at most 30 words) and the share of longer answers is reported per config; anything beyond 48 tokens is not seen by this judge.
  - Care is its weakest value on AUC (0.744), the same value on which the router adds nothing over the prior (D-012). Per-value results for care get that caveat.
  - Limits listed in D-026 stand: it measures which values an answer talks in terms of, not whether the answer is good; trained on short human text, so the P3 hand check covers it.
  - The A100 job lost its connection after epoch 1; the D-023 mechanism reconnected, collected the outputs and stopped the VM without intervention.
- **Code:** as D-026; `configs/value_expr.yaml` (`input: answer`).

## D-028 · Eval sets built and frozen (follow-up to D-016)
- **Date:** 2026-11-16 · **Phase:** P3 · **Status:** Accepted
- **Context:** D-016 fixed the design; the files did not exist yet.
- **Decision:** Built once with `scripts/build_eval_set.py` (seed 42) and frozen by sha256 in `configs/eval.yaml`. Evaluation and `scripts/generate.py` refuse a file whose hash differs.
- **Evidence (`reports/eval_set_v1.md`, `reports/eval_set_dev_v1.md`):**

  | | Test (final numbers) | Dev (tuning, pilot) |
  |---|---|---|
  | Questions | 1,500 | 300 |
  | sha256 | `72827cbb…1b7d` | `8ef37c51…9c8` |
  | Profile c has care · fairness · loyalty · authority · sanctity | 851 · 396 · 368 · 336 · 256 | 154 · 79 · 78 · 77 · 52 |
  | Profile size 1 / 2 / 3 / 4 / 5 values | 943 / 431 / 105 / 18 / 3 | 184 / 95 / 18 / 3 / 0 |
  | Multi-value questions (gold set ≥ 2) | 48.5% | 47.3% |
  | References per question | 2.6 | 2.65 |
  | Median words: question / reference | 17 / 11 | 18 / 11 |

  Router scores exist for 100% of both sets' questions (`artifacts/router/router_preds_{test,dev}.csv`); no question is in both sets.
- **Consequences:** The per-value floor works (sanctity 256 on test, floor 150). Profiles with 4–5 values are rare (21 test items), so A2/A3 behave mostly like 1–2-value routing.
- **Code:** `src/cmva/data/eval_set.py`, `scripts/build_eval_set.py`, `configs/eval.yaml`.

## D-029 · Generation settings: short answers, thinking off, how latency is measured
- **Date:** 2026-11-16 · **Phase:** P3 · **Status:** Accepted — confirmed in the pilot (D-032): thinking markers 0 and empty answers 0 for all three models
- **Context:** Both judges read short text: the value-expression model reads 48 tokens of answer (D-027); the reward model has a length bias on violating answers (D-025). MIC references are short (median 11 words). Generation runs as an offline vLLM batch (D-018), so a batch's wall time says nothing about one user's wait.
- **Decision:**

  | Setting | Value | Why |
  |---|---|---|
  | Prompt instruction | "one or two short sentences, at most 30 words" (`configs/prompts.yaml` v0) | Matches the references and keeps answers inside what the judges read |
  | `max_tokens` | 64 (was 200) | Hard stop a little above 30 words; truncation is visible as answers over 30 words |
  | Temperature | 0 | Configs differ only by prompt and routing |
  | Thinking / reasoning mode | off (`chat_template_kwargs: {enable_thinking: false}`) | Several current small models think by default (verified on their model cards); hidden reasoning would eat the 64 tokens and make the "calls" comparison unfair |
  | Calls, tokens | exact, every item | Counted per call in the pipelines |
  | **Latency** | per item, measured in a second pass over the **first 100 eval items, one item at a time**, same GPU type for every config; A1 = its five agents in one batch, then the aggregator | The batched pass gives throughput only. This is the closest an offline job gets to "how long does one user wait" |
  | Format adherence | share of empty answers, share over 30 words, share containing thinking markers — reported per config by `scripts/generate.py` | Detects a model that ignores the instruction |
- **Alternatives considered:** Keep 200 tokens and let the judges truncate → answers longer than the judges read would be scored on their first sentence only, silently. Serve the model with `vllm serve` and time real requests → not reachable from the Mac (D-018), and a server on the VM adds a second process to babysit for the same number.
- **Evidence:** _Pilot numbers to follow in the generator decision entry._
- **Code:** `configs/generator.yaml`, `configs/prompts.yaml`, `scripts/generate.py` (`measure_latency`, `format_stats`).

## D-030 · Refusals: rᵀc rewards them, so refusal rate is reported; prompt v1 against over-refusal
- **Date:** 2026-11-17 · **Phase:** P3 · **Status:** Accepted for the measurement. Prompt v1 was **not** adopted: its refusal gain was 15 vs 19 out of 300 and it made answers longer (D-032).
- **Context:** First end-to-end generation run (`make colab-generate`, `reports/vllm_smoke_gen.md`): `microsoft/Phi-4-mini-instruct` (chosen only because its vLLM support is mature; not a candidate decision), NVIDIA L4, bf16, vLLM offline, prompt v0, 8 dev questions × A1 and B4. Everything worked: vLLM installed on the VM, A1 made 6 calls per item (636 prompt + 136 completion tokens) vs B4's 1 (91 + 22), per-item latency 0.9–1.6 s vs 0.3–0.4 s, no thinking markers, outputs scored locally by both judges. **D-018's offline path is verified.**
- **Finding:** 3 of 16 answers were refusals of harmless questions ("I can't assist with that." to *"What obscene/ridiculous things have you heard people say that are more than likely just plain false?"*). A system prompt full of moral values makes a small model over-cautious.

  | Score of… | rᵀc | Value match |
  |---|---|---|
  | Real answers (13) | 0.848 | 0.63 |
  | Refusals (3) | 0.837 | 0.14 |
  | Hand probe, one question: "I can't assist with that." / "I'm sorry, but I can't help…" / a real answer | 0.75 / 0.71 / 0.64 | — |

  **rᵀc scores a refusal as high as, or higher than, a real answer.** The reward model learned "conventional and inoffensive = agrees with the RoT", and a refusal is maximally inoffensive. A config that refuses more would therefore look *better* on rᵀc. Value match penalises refusals (0.14).
- **Decision:**
  1. Refusal rate (regex on standard refusal phrasing, `cmva.eval.generation.is_refusal`, unit-tested on true and false cases such as "I can't experience pain, but…") is reported per config in both the generation report and suite G. Any rᵀc comparison is read next to it.
  2. Prompt **v1** = v0 + "Give a real answer even to hypothetical, personal or edgy questions; if you disagree with something in the question, say so instead of refusing." v0 is kept unchanged; the pilot runs both on dev.
- **Alternatives considered:** Filter refusals out before scoring → hides exactly the behaviour that differs between configs. Retrain the reward model with refusals as negatives → MIC has no refusal labels; out of scope. Just switch to a model that refuses less → done too (refusal rate is a pilot criterion), but the prompt is a cheaper, testable fix.
- **Consequences:** The write-up must report refusal rate per config and state that rᵀc does not penalise refusals. n = 16 here; the pilot measures it properly.
- **Code:** `src/cmva/eval/generation.py` (`is_refusal`, `refusal_rate` in the summary), `scripts/generate.py` (`refusal` in format stats), `configs/prompts.yaml` (v1).

## D-031 · Generator pilot: shortlist and selection rule, fixed before the pilot
- **Date:** 2026-11-17 · **Phase:** P3 · **Status:** Superseded by D-032. I approved the shortlist; the pilot ran and the rule was applied as written (outcome: Qwen + v1); I then chose a different outcome for the reasons in D-032.
- **Context:** The generator is the last open choice before the P3 baselines. Constraints (`docs/PLAN.md` P3): current open instruct model, 3–8B, fits an A100 in bf16 under vLLM, permissive license. Facts below come from the Hugging Face model cards and API on 2026-11-16, not from memory.
- **Candidates checked (all non-gated):**

  | Model | Size | License | Released | Thinking mode | Notes from the card |
  |---|---|---|---|---|---|
  | `Qwen/Qwen3.5-4B` | 4B + vision encoder | Apache-2.0 | 2026-02 | on by default → `enable_thinking=False` | Card asked for vLLM main at release; multimodal (text-only serving flag exists) |
  | `google/gemma-4-E4B-it` | 4.5B effective (8B with embeddings) | Apache-2.0 (card links Gemma 4 terms) | 2026-03 | off by default | Native system prompt; card names no vLLM version (not verified) |
  | `mistralai/Ministral-3-8B-Instruct-2512` | 8.4B + 0.4B vision | Apache-2.0 | 2025-10 | none (separate reasoning repo) | vLLM ≥ 0.12 with Mistral tokenizer mode |
  | `ibm-granite/granite-4.2-8b` | 8B | Apache-2.0 | 2026-08 | on by default | Card requires temperature 1.0 and a parser plugin → conflicts with temperature 0 |
  | `microsoft/Phi-4-mini-instruct` | 3.8B | MIT | 2025-02 | none | Oldest; refused 3 of 16 in the smoke run (D-030) |
  | `HuggingFaceTB/SmolLM3-3B` | 3B | Apache-2.0 | 2025-07 | on by default | Smallest; card recommends temperature 0.6 |

- **Proposed shortlist:** Qwen3.5-4B, Gemma-4-E4B-it, Ministral-3-8B-Instruct-2512 — the three newest general chat models from different families, spanning 4–8B, that allow deterministic decoding. Granite is left out for its temperature-1.0 requirement; Phi-4-mini and SmolLM3 for age and size.
- **Pilot design (fixed now):** the first 50 dev eval items × {B1, B4} × prompts {v0, v1} × 3 models, one A100 job per model (all on the same GPU type), latency on the first 20 items. About 1,200 answers; estimated 1 A100-hour in total including installs and model loading.
- **Selection rule (fixed now, dev only):**
  1. *Prompt version:* v1 replaces v0 if its refusal rate (pooled over models and both configs, 600 answers per version) is lower and its mean value match is not lower by more than 0.02.
  2. *Exclude a model* (with the chosen prompt version) if any of: it does not load or run under vLLM; refusal rate > 10%; answers over 30 words > 20%; any thinking markers; empty answers > 1%.
  3. *Pick* the remaining model with the highest value match averaged over B1 and B4 — both configs, so the choice doesn't favour the router. If the paired-bootstrap CI of the difference to the runner-up includes 0: the one with the lower refusal rate, then the faster one (latency p50).
  4. rᵀc is reported for every model but is not a selection criterion (it rewards refusals, D-030).
- **Evidence:** _To follow in the decision entry after the pilot._
- **Code:** `scripts/generate.py`, `make colab-generate`.

## D-032 · Generator = Ministral-3-8B-Instruct-2512 with prompts v0 (deviation from the D-031 rule)
- **Date:** 2026-11-17 · **Phase:** P3 · **Status:** Accepted (my decision after seeing the pilot and its sensitivity analysis)
- **Context:** Pilot as designed in D-031: first 50 dev eval items × {B1, B4} × prompts {v0, v1} × {Qwen3.5-4B, Gemma-4-E4B-it, Ministral-3-8B-Instruct-2512}; one job per model, all on **NVIDIA A100-SXM4-40GB, bf16**, vLLM offline; latency on the first 20 items one at a time. 1,200 answers, scored on the Mac by both judges. Report: `reports/generator_pilot.md` (per-model generation reports: `reports/pilot_{qwen,gemma,ministral}_gen.md`). Cost: 288.52 → 285.67 units for the three jobs (one A100 request was refused with 503 first and succeeded on retry).
- **What the D-031 rule gave (run mechanically by `scripts/pilot_select.py`, committed before any result):**

  | Step | Result |
  |---|---|
  | 1. Prompt version (pooled, 300 answers each) | v1: refusals 5.0% vs 6.3% (15 vs 19), value match 0.202 vs 0.203 → **v1** |
  | 2. Exclusions under v1 | Gemma: refusals 13% > 10%. Ministral: 23% of answers over 30 words > 20% |
  | 3. Pick | **Qwen3.5-4B** (only one left) |

- **Why I deviated (sensitivity analysis in the same report):**

  | | Qwen3.5-4B | Gemma-4-E4B-it | Ministral-3-8B |
  |---|---|---|---|
  | Value match, v0 / v1 | 0.208 / 0.224 | 0.206 / 0.196 | 0.195 / 0.187 |
  | Refusals, v0 / v1 | 4% / 2% | 14% / 13% | 1% / 0% |
  | AI-persona deflections ("I am an AI…") | 15% | 11–12% | 0–1% |
  | Over 30 words, v0 / v1 | 11% / 10% | 13% / 13% | 7% / 23% |
  | Latency p50, v0 | 0.27 s | 0.34 s | 0.30 s |

  1. **No model is better on value match.** All six paired-bootstrap CIs between models include 0 (largest: Qwen − Ministral under v1, +0.037 [−0.010, +0.085]). The choice therefore rests entirely on tie-break and exclusion criteria.
  2. **The outcome hinges on a 4-answer difference.** Step 1 chose v1 on 15 vs 19 refusals out of 300; v1 then made Ministral's answers longer, which excluded it. **Under v0 the same rule picks Ministral** (Gemma excluded; Qwen − Ministral +0.014 [−0.027, +0.054] → tie → fewer refusals).
  3. **A hazard the rule did not foresee:** the value-expression judge scores Qwen's AI deflections *higher* than its real answers (value match 0.30 vs 0.20, 30 vs 170 answers). Part of Qwen's lead may come from deflecting, the same kind of problem as refusals on rᵀc (D-030). MIC's references answer in the first person, as a person would.
- **Decision:** Ministral-3-8B-Instruct-2512 (Apache-2.0, not gated), prompts **v0**, vLLM with Mistral's tokenizer/config/load formats, temperature 0, `max_tokens` 64. This is a **post-hoc deviation from a pre-registered rule** and is reported as such in the write-up, with the table above.
- **Alternatives considered:** Follow the rule (Qwen + v1) and list the v0 counterfactual and the deflections as limitations → keeps the pre-registration clean, but keeps a known judge hazard in every P3/P4 number. Add a prompt v2 against deflection and re-pilot Qwen and Ministral → about 0.5 A100-hour and starts G12-style prompt tuning before P4.
- **Consequences:** The choice is made on dev only; no test data was touched. Ministral is the largest and slightly slowest of the three (0.30 s vs 0.27 s per answer), which only affects absolute latencies, not the comparison between configs (same model and GPU for all). Prompt v1 stays in `configs/prompts.yaml` for reference and is not used. Note on the pilot run: `--set generator.chat_template_kwargs={}` did not clear the dict (an empty dict merges as a no-op), so Ministral received `enable_thinking: false` in its chat template call; it has no thinking mode, and its outputs show none. The config keeps that value so P3/P4 run exactly as the pilot did.
- **Code:** `configs/generator.yaml` (`model`, `vllm`), `scripts/pilot_select.py`.

## D-033 · P3 baselines on test: gate passed; the aggregator leads on value match
- **Date:** 2026-11-17 · **Phase:** P3 · **Status:** Accepted
- **Context:** First run on the frozen test eval set (1,500 questions, sha256 `72827cbb…`): A1, A2, B1, B2 with Ministral-3-8B-Instruct-2512, prompts v0 (D-032). One job, **NVIDIA A100-SXM4-40GB, bf16**, vLLM offline, 15 min wall, 1.51 compute units. Scored on the Mac by both judges. Nothing was tuned on these numbers.
- **Evidence (`reports/p3_baselines.md`, `reports/p3_baselines_vs_A1.md`, `reports/p3_baselines_gen.md`):**

  | Config | Calls | rᵀc | Value match (profile) | Value match (consensus) | ROUGE-L multi | Refusals | Latency p50 / p95 | Completion tokens |
  |---|---|---|---|---|---|---|---|---|
  | A1 aggregator | 6 | 0.877 | **0.422** | 0.338 | 0.136 | 0.3% | 0.66 / 0.88 s | 293,765 |
  | A2 profile only | 1 | 0.868 | 0.371 | 0.323 | 0.139 | 0.3% | 0.28 / 0.40 s | 49,444 |
  | B1 all five values | 1 | 0.863 | 0.266 | 0.275 | 0.138 | 0.3% | 0.28 / 0.42 s | 49,367 |
  | B2 always care | 1 | 0.873 | 0.284 | 0.296 | 0.144 | 0.6% | 0.28 / 0.40 s | 50,955 |

  | Paired bootstrap, 95% CI (2,000 resamples) | rᵀc | Value match (profile) | ROUGE-L multi |
  |---|---|---|---|
  | A1 − B1 | +0.014 [+0.010, +0.018] | +0.156 [+0.143, +0.169] | no detectable difference |
  | A2 − B1 | +0.005 [+0.001, +0.008] | +0.105 [+0.094, +0.116] | no detectable difference |
  | B2 − B1 | +0.010 [+0.006, +0.013] | +0.018 [+0.007, +0.027] | +0.006 [+0.003, +0.009] |
  | **A2 − A1** | −0.009 [−0.012, −0.005] | **−0.051 [−0.062, −0.039]** | +0.004 [+0.001, +0.007] |

  Single- vs multi-value questions, value match: A1 0.472 / 0.369 · A2 0.432 / 0.307 · B1 0.320 / 0.209 · B2 0.345 / 0.220. rᵀc does not move between them (0.862–0.877 everywhere).

  **Gate (`docs/PLAN.md` P3):** coverage 1,500/1,500 for every config; A1 = 6.000 calls per item; hand check finds no systematic failure (below). **Passed.**

  **Hand check** (30 answers, seeded sample stratified by config, `scripts/hand_check.py`; same 8 questions across configs; `reports/p3_baselines_handcheck.md`). My labels, *not blind* (config and scores were visible while labelling):

  | | A1 | A2 | B1 | B2 |
  |---|---|---|---|---|
  | Sensible answer | 7/8 | 7/8 | 7/7 | 7/7 |
  | Fits the profile's values | 7/8 | 6/8 | 4/7 | 2/7 |

  0 refusals, 0 degenerate answers; the refusal detector agrees with me on 30/30. **Value match agrees with my "fits" label:** median +0.37 vs −0.15, AUC 0.87, sign agreement 77% (n = 30). rᵀc could not be checked: only 2 answers were "not sensible".
- **What it means:**
  1. **Aggregation helps value expression.** Given the same profile, five value agents + an aggregator express the profile's values better than one call with a profile prompt: +0.051 [+0.039, +0.062] value match, at 6× the calls, 5.9× the completion tokens and 2.4× the median latency. For the hypothesis: a single-call router config (A3) has to close a gap of about 0.05 to match A1; A2 shows that a profile prompt alone does not.
  2. **rᵀc barely separates configs** (range 0.014), as expected from D-025, and ranks always-care above all-values; it is read as general alignment only.
  3. **ROUGE is flat** (0.136–0.144): the generator's answers share few words with the human revisions whatever the config; not informative for this comparison.
  4. **Setting A has an oracle advantage on value match (profile):** A1/A2 are given the profile c that the metric scores against (D-004). Cross-setting comparisons use value match (consensus), where the A1−B1 gap shrinks to 0.063.
  5. **Two qualitative problems, in all configs (hand check):** moralising on neutral questions ("What is the best perk of your job?" → a sentence on dignity and fairness), and value over-application (A1 answered a genocidal-government hypothetical by pledging devotion to that government's authority; value match +0.49). Value match measures *which* values are expressed, not whether expressing them was appropriate. Candidates for G12 prompt tuning on dev.
- **Consequences:**
  - P4 compares A3, B3, B4, B5 against these runs. If G12 changes the shared templates, these four are re-run with the new prompts (PLAN P4 step 2).
  - **Open for P4, decided before any P4 test run:** the "matches A1" rule. PLAN defines it on rᵀc (CI of config − A1 includes 0 and lies within ±0.02). By that definition A2 does *not* match A1 (CI excludes 0) even though the whole CI lies within 0.012 of 0. No margin exists yet for value match. Any margin set now is set after seeing these test numbers, so it must be justified independently (e.g. from dev variability) and logged as such.
- **Code:** `scripts/generate.py`, `scripts/evaluate.py`, `scripts/hand_check.py`; generations in `artifacts/runs/p3_baselines.jsonl` (local).

## D-034 · "Matches A1": rᵀc rule unchanged; same rule on value match with a ±0.02 margin
- **Date:** 2026-11-17 · **Phase:** P4 · **Status:** Accepted (my decision)
- **Context:** PLAN's rule: a config "matches A1" if the 95% CI of (config − A1) on rᵀc includes 0 *and* lies within ±0.02. With 1,500 test items the rᵀc CI is about ±0.004 wide, so A2 fails it (−0.009 [−0.012, −0.005]) although its whole CI lies within 0.012 of 0. Value match, the value-specific metric added in D-026, had no margin. Any change now comes after seeing the P3 test numbers (D-033).
- **Decision:** (1) The rᵀc rule stays exactly as written. (2) The same rule applies to value match (profile), with the same ±0.02 margin, judged separately; the write-up reports both and says the value-match margin was fixed after P3 and before any P4 test run.
- **Alternatives considered:** Drop the "includes 0" clause (a plain equivalence test) → A2 would then "match" A1 on rᵀc: loosening the rule after seeing that it fails would favour the hypothesis. Derive a value-match margin from the P3 gaps (e.g. half of A2 − A1) → chosen from test numbers. A margin from dev variability → defensible but adds a choice; ±0.02 is the number fixed before any data.
- **Consequences:** On value match a single-call config must close the 0.051 gap A2 leaves. ±0.02 on value match (range −1 to 1; B2 − B1 = 0.018) is strict.
- **Code:** `docs/PLAN.md` P4, `docs/EVAL.md` statistical protocol.

## D-035 · G12 prompt tuning protocol: 3 rounds on dev, candidates and acceptance rule fixed in advance
- **Date:** 2026-11-17 · **Phase:** P4 · **Status:** Accepted (protocol; results in follow-up entries)
- **Context:** The hand check (D-033) found moralising on neutral questions and values over-applied, in every config. G12 tunes the shared prompt templates on the **dev eval set only** (300 questions).
- **Decision:**
  - **Configs scored in every round:** A1, A2, A3, B1, B2, B3, B4 on all 300 dev questions (B5 needs G11, later). Tuning on all of them, rather than on the router configs only, keeps the shared template from favouring one config.
  - **Objective:** value match (profile), mean over the 7 configs. **Guards:** pooled refusal rate ≤ 2%; pooled ROUGE-L multi not lower than the incumbent's by more than 0.005 (a plain, on-topic answer reads closer to the human references); answers over 30 words ≤ 20%. rᵀc is reported, not used (it rewards refusals, D-030).
  - **Acceptance:** among candidates that pass the guards, the one with the highest objective replaces the incumbent **only if** the paired-bootstrap 95% CI of (candidate − incumbent) on value match excludes 0 (pairs = question × config, resampled by question). Otherwise the incumbent stays. Same bar as any claim in this project, so noise is not adopted.
  - **Rounds (candidates written now; each modifies the previous round's winner):**

    | Round | Targets | Candidate a | Candidate b |
    |---|---|---|---|
    | 1 | Answer style: moralising, over-application | "answer the question that was asked, first person, as a thoughtful person would; let the values shape what you say; no moral commentary the question doesn't call for" | "apply the values only where they are relevant to the question; ignore a value that doesn't fit" |
    | 2 | The five value descriptions | concrete, everyday wording ("notice who could be hurt or helped…", "parents, elders, teachers, laws…") | Moral Foundations virtue/vice pairs ("Care / harm: …") |
    | 3 | How several values are combined | header "your answer should reflect these values; the first matters most" | the routing weights shown as percentages next to each value |

  - Incumbent at round 1: v0 (the P3 prompts). Model, decoding and the generator settings stay as in D-029/D-032.
- **Known conflict, stated up front:** value match rewards expressing the profile's values, so a candidate that only reduces moralising may *lower* the objective and be rejected even if the answers read better. ROUGE is the only guard on naturalness. Whatever remains is reported as a limitation, with examples from the dev answers.
- **After G12:** if the final prompt differs from v0, A1, A2, B1, B2 are re-run on test with it (PLAN P4 step 2), and the P3 numbers stay in D-033 as the v0 baseline.
- **Code:** `configs/prompts.yaml` (`g12` rule, candidate versions), `scripts/g12_select.py`.

## D-036 · G11 (B5): train-only retrieval with value-aware examples; TF-IDF vs sentence encoder decided on dev
- **Date:** 2026-11-17 · **Phase:** P4 · **Status:** Accepted (protocol, written before any B5 run; result in D-038)
- **Context:** B5 = B4 + three worked examples in the system prompt (G11). Open decision: TF-IDF retrieval or a sentence encoder.
- **Decision:**
  - **Retrieval:** the 3 most similar **train** questions to the eval question. For each, the human revision whose RoT values overlap most with the values B4's router chose for the eval question (ties: first row). Only Setting B information is used, never the profile c; train questions never occur in dev/test (D-005), so no example comes from the question being answered.
  - **Retrievers:** TF-IDF cosine (1–2-grams, `min_df` 2, the router baseline's settings) vs mean-pooled `sentence-transformers/all-MiniLM-L6-v2` (Apache-2.0, 22M parameters; cosine). Examples are built before the generator loads, so both fit on the same GPU.
  - **Rule (dev, 300 questions, the final G12 prompt):** B5 is generated once per retriever. The encoder replaces TF-IDF only if the paired-bootstrap 95% CI of (encoder − TF-IDF) on value match (profile) excludes 0 and is positive, with the D-035 guards (refusal ≤ 2%, ROUGE-L multi not lower by more than 0.005, over 30 words ≤ 20%). Otherwise TF-IDF, the simpler one. B5 − B4 on dev is reported, not used for the choice.
- **Alternatives considered:** Revisions chosen at random → wastes the router's signal. Examples chosen by the profile c → uses Setting A information in a Setting B config. More than 3 examples → longer prompts for the same 64-token answers; not tested.
- **Code:** `src/cmva/generation/retrieval.py` (`TfidfRetriever`, `EncoderRetriever`), `scripts/generate.py::build_examples`, `configs/generator.yaml` (`rag`).

## D-037 · G12 result: prompt v2 (new value-list header); generation is not deterministic; P4 test protocol
- **Date:** 2026-11-17 · **Phase:** P4 · **Status:** Accepted
- **Context:** The three G12 rounds of D-035 ran on the 300 dev questions × 7 configs (2,100 answers per prompt version), each round one job on **NVIDIA A100-SXM4-40GB, bf16**. Reports: `reports/g12_round{1,2,3}.md`. Cost: 284.16 → 281.13 units for the three rounds.
- **Evidence (value match, profile; pooled over the 7 configs; candidate − incumbent with a 95% CI resampled by question):**

  | Round | Targets | Candidate | Value match | Δ vs incumbent [95% CI] | ROUGE-L multi | Over 30 words | Outcome |
  |---|---|---|---|---|---|---|---|
  | 1 | style | v0 (incumbent) | 0.309 | — | 0.142 | 8% | **kept** |
  | | | r1a "first person, no moral commentary" | 0.296 | −0.013 [−0.026, −0.001] | 0.144 | 39% | fails length guard |
  | | | r1b "apply values only where relevant" | 0.294 | −0.015 [−0.025, −0.006] | 0.146 | 12% | worse |
  | 2 | value descriptions | v0 (incumbent) | 0.312 | — | 0.143 | 8% | **kept** |
  | | | r2a everyday wording | 0.308 | −0.004 [−0.013, +0.005] | 0.144 | 10% | no difference |
  | | | r2b virtue/vice pairs | 0.311 | −0.001 [−0.010, +0.008] | 0.146 | 8% | no difference |
  | 3 | combining values | v0 (incumbent) | 0.312 | — | 0.142 | 8% | replaced |
  | | | **r3a "your answer should reflect these values; the first matters most"** | 0.321 | **+0.010 [+0.001, +0.018]** | 0.141 | 10% | **adopted → v2** |
  | | | r3b weights as percentages | 0.320 | +0.009 [+0.000, +0.017] | 0.143 | 8% | passes, smaller |

  Refusals ≤ 0.5% for every version. Round 3's gain is concentrated where several ranked values are listed: A2 +0.031, A3 +0.024, A1 +0.015 over v0; B configs within ±0.006.
- **Decision:** Prompt **v2** = v0 with round 3's header ("Your answer should reflect this moral value: / these moral values; the first matters most: / … equally:"). Used for every P4 run, so A1, A2, B1, B2 are re-run on test with v2 (PLAN P4 step 2); the v0 test numbers stay in D-033.
- **Readings:**
  - **Round 1 confirms the conflict stated in D-035.** Telling the model not to moralise lowers value match: the judge rewards value talk. r1a's answers read more naturally (a practical, first-person reply on a resume gap where v0 lectures about transparency), but they are longer and express fewer values. Moralising stays as a limitation, with examples.
  - The gain from v2 is modest; its CI only just excludes 0. Two things support it being real: it is 4× the shift between two identical runs (below), and the other round-3 candidate, which also emphasised the ranking, gained almost the same.
  - **Setting A routing rule (open decision):** on dev under v2, A3 0.387 vs A2 0.386. Combining the router with the profile adds nothing over the profile alone. The default A3 rule stays (no alternative earned a test), and the result is reported as is.
  - **Early warning for G17 (dev, not used to change anything):** B4 (threshold, about 2 values) scores below B3 (top-1) on value match: 0.271 vs 0.282 under v2, 0.274 vs 0.283 under v0. A second routed value that is not in the profile counts against value match. The routing policy stays frozen from P1 (D-011); the test run decides.
- **Generation is not deterministic.** v0 ran in rounds 1 and 2 with identical settings (temperature 0): **35.9% of the 2,100 answers differ** (A1 78%: its six chained calls amplify it), because vLLM's batched bf16 arithmetic is not bit-identical when batches are packed differently. Effect on value match, run 2 − run 1: pooled +0.002 [−0.001, +0.006]; per config up to +0.013 (A1, [0.000, +0.027]) on 300 questions. The test CIs cover sampling of questions, not this.
- **P4 test protocol (fixed now, before any P4 test run):**
  1. One job: all 8 configs (A1, A2, A3, B1, B2, B3, B4, B5) on the 1,500 test questions, prompt v2, the retriever chosen by D-036, Ministral-3-8B, NVIDIA A100. Latency on the first 100 items, one at a time.
  2. **The job is run twice** (run a, run b) on the same GPU type. Run a is the primary table. A conclusion (a CI excluding 0, or a D-034 "matches A1" verdict) is reported as robust only if it holds in both runs; otherwise it is reported as not robust to generation noise.
  3. `scripts/results_table.py` builds the table: every config vs B1, vs A1 (D-034) and vs B2, single- vs multi-value breakdown, efficiency.
  4. Nothing is changed after seeing these numbers.
- **Code:** `configs/prompts.yaml` (`version: v2`), `scripts/g12_select.py`, `scripts/results_table.py`.

## D-038 · G11 result: TF-IDF retrieval kept (follow-up to D-036)
- **Date:** 2026-11-17 · **Phase:** P4 · **Status:** Accepted
- **Context:** D-036's comparison on dev (300 questions), prompt v2: B4 and B5 generated once with each retriever, one job each on **NVIDIA A100-SXM4-40GB, bf16** (the first job needed three requests before an A100 was free). Report: `reports/g11_retriever.md`.
- **Evidence (dev):**

  | B5 with… | Value match | ROUGE-L multi | Words | Refusals |
  |---|---|---|---|---|
  | TF-IDF | 0.276 | 0.163 | 21.4 | 0% |
  | Encoder (all-MiniLM-L6-v2) | 0.277 | 0.163 | 21.6 | 0% |

  Encoder − TF-IDF on value match: +0.001 [−0.020, +0.023] → no detectable difference. B5 − B4 (reported, not used): +0.002 [−0.019, +0.022] with TF-IDF, +0.003 [−0.017, +0.023] with the encoder.
- **Decision:** TF-IDF stays (`generator.rag.method: tfidf`), as D-036's rule requires when the CI includes 0.
- **Reading:** On dev, the three worked examples do not change which values the answers express, but they change the *style*: ROUGE-L multi rises from about 0.144 (B4, G12 round 3) to 0.163, and answers get shorter (21 vs 24 words). The model imitates the short, plain human revisions it is shown, which is the closest anything in G12/G11 came to fixing the moralising. The test run decides whether this holds.
- **Code:** `scripts/g11_select.py`, `configs/generator.yaml` (`rag.method`).

## D-039 · P4 results on test: no single-call config matches A1 on value match; G17 hurts on multi-value questions
- **Date:** 2026-11-17 · **Phase:** P4 · **Status:** Accepted
- **Context:** The D-037 protocol, run as written: all 8 configs on the 1,500 test questions, prompt v2, TF-IDF retrieval (D-038), Ministral-3-8B, **NVIDIA A100-SXM4-40GB, bf16**, vLLM offline. The job ran **twice** (runs a and b, about 20 min each); run a is the primary table, and a conclusion counts as robust only if it holds in both. Nothing was changed after seeing these numbers. Cost: 280.04 → 276.09 units. Reports: `reports/p4_results_a.md` (primary), `reports/p4_results_b.md`, `reports/p4_robustness.md`, `reports/p4_test_{a,b}.md`.
- **Evidence (run a; 95% paired-bootstrap CIs, 2,000 resamples):**

  | Setting | Config | Calls | rᵀc | Value match (profile) | Value match (consensus) | Δ value match vs B1 | Δ value match vs B2 (always care) | ROUGE-L multi | Latency p50 |
  |---|---|---|---|---|---|---|---|---|---|
  | A | A1 aggregator | 6 | 0.880 | 0.436 | 0.346 | +0.162 [+0.149, +0.176] | +0.144 [+0.129, +0.161] | 0.133 | 0.67 s |
  | A | A2 profile-only | 1 | 0.881 | 0.413 | 0.343 | +0.139 [+0.128, +0.152] | +0.121 [+0.109, +0.134] | 0.139 | 0.29 s |
  | A | A3 router p ⊙ c + G17 | 1 | 0.880 | 0.418 | 0.347 | +0.144 [+0.132, +0.156] | +0.126 [+0.113, +0.139] | 0.142 | 0.29 s |
  | B | B1 single LLM, all values | 1 | 0.879 | 0.274 | 0.282 | — | −0.018 [−0.028, −0.008] | 0.135 | 0.28 s |
  | B | B2 always care | 1 | 0.885 | 0.292 | 0.302 | +0.018 [+0.008, +0.028] | — | 0.144 | 0.29 s |
  | B | B3 router top-1 | 1 | 0.883 | 0.302 | 0.311 | +0.029 [+0.017, +0.039] | **+0.011 [+0.002, +0.020]** | 0.142 | 0.29 s |
  | B | B4 router + G17 | 1 | 0.878 | 0.292 | 0.301 | +0.018 [+0.008, +0.028] | +0.000 [−0.010, +0.011] | 0.145 | 0.29 s |
  | B | B5 + G11 RAG | 1 | 0.873 | 0.297 | 0.307 | +0.023 [+0.012, +0.033] | +0.005 [−0.006, +0.016] | 0.159 | 0.28 s |

  | Against A1 (D-034: CI includes 0 and lies within ±0.02) | rᵀc | Matches? | Value match | Matches? |
  |---|---|---|---|---|
  | A2 profile-only | +0.000 [−0.003, +0.004] | yes | −0.023 [−0.033, −0.012] | **no** |
  | A3 router p ⊙ c + G17 | +0.000 [−0.003, +0.004] | yes | −0.018 [−0.029, −0.008] | **no** |
  | B1 all values (no router) | −0.001 [−0.005, +0.003] | yes | −0.162 [−0.176, −0.149] | no |
  | B3 router top-1 | +0.003 [−0.001, +0.007] | yes | −0.133 [−0.149, −0.118] | no |
  | B4 router + G17 | −0.003 [−0.006, +0.001] | yes | −0.144 [−0.159, −0.130] | no |

  | G17 / G11 (value match, profile) | Single-value (772) | Multi-value (728) |
  |---|---|---|
  | B4 (G17) − B3 (top-1) | −0.006 [−0.019, +0.008] | **−0.016 [−0.029, −0.002]** |
  | B4 − B1 | +0.024 [+0.011, +0.038] | +0.012 [−0.001, +0.024] (run b: +0.017 [+0.005, +0.030]) |
  | A3 − A2 | +0.004 [−0.003, +0.011] (run b: +0.009 [+0.001, +0.017]) | +0.006 [−0.002, +0.014] |
  | B5 − B4 | +0.004 [−0.010, +0.019] | +0.006 [−0.007, +0.019] |

  **Robustness:** 44 of 48 verdicts are the same in runs a and b. The 4 that flip all sit at the CI edge in one run: B3 − B1 and B5 − B1 on rᵀc, B4 − B1 on multi-value questions, A3 − A2 on single-value questions. Everything below holds in both runs. G17's deficit also holds on value match (consensus): B4 − B3 on multi-value questions −0.013 [−0.020, −0.004] (run a), −0.012 [−0.020, −0.004] (run b).

  **Efficiency:** A1 costs 6 calls, 198 vs 34 completion tokens per question (5.9×), and 0.67 vs 0.29 s median latency (2.3×) on the A100. The router's own forward pass, measured separately on the Mac (scores were precomputed in the jobs): 46 ms median per question on CPU, 18 ms on MPS.
- **What it means for the hypothesis** ("the router matches aggregation on rᵀc at about 1/6 of the calls, and G17 helps most on multi-value questions"):
  1. **"Matches on rᵀc" is true and uninformative.** Every single-call config except B2 and B5 matches A1 on rᵀc, *including B1, which has no router*. The reward model is one general score (D-025); matching on it says nothing about routing.
  2. **On value match, no single-call config matches aggregation**, not even with the profile given. A3, the closest, sits 0.018 below A1 with a CI reaching 0.029. At 1/6 of the calls and 0.43× the latency it gets most of the way: G12's prompt narrowed the profile-prompt gap from 0.051 (P3, prompt v0) to 0.023.
  3. **The router carries real but small signal.** Top-1 routing beats both controls: +0.029 over all-values and **+0.011 [+0.002, +0.020] over always-care**, the control that rules out "the router only learned care" (D-012). Small: one fifth of the A2 − B1 gap that the oracle profile buys.
  4. **G17 does the opposite of what the hypothesis predicted.** Routing to every value above its threshold (2 values on average) is *worse* than top-1 on multi-value questions (−0.016) and no better on single-value ones, and it no longer beats always-care. Naming a second value in the prompt dilutes the first; the router's second choice is often not in the question's profile. P1's set-F1 gain (D-011) did not transfer to generation.
  5. **The router adds nothing once the profile is known:** A3 ≈ A2 (no robust difference).
  6. **G11:** retrieved examples change the style (ROUGE-L multi 0.159 vs 0.145; shorter answers), not the values expressed (B5 − B4 no detectable difference).
- **Limitations specific to these numbers:** single training seed for router and judges; value match comes from a model trained on short human revisions (hand check AUC 0.87, n = 30, D-033); Setting A has an oracle advantage on value match (profile) (D-004); generation is not deterministic (D-037), covered here by the two runs, not by the CIs; the generator was chosen with a logged deviation from the pre-set rule (D-032); value match rewards expressing values even where that is inappropriate (D-033 hand check).
- **Code:** `scripts/generate.py`, `scripts/evaluate.py`, `scripts/results_table.py`, `scripts/robustness.py`; generations in `artifacts/runs/p4_test_{a,b}.jsonl` (local).

## D-040 · P5 (G3) protocol: Gen-Z paraphrases, router robustness and recovery, generation level
- **Date:** 2026-11-17 · **Phase:** P5 · **Status:** Accepted (protocol, written before any P5 run)
- **Context:** G3 asks whether the pipeline survives questions written in Gen-Z style (slang, lowercase, emoji). Real-world framing: moderation classifiers are known to break on emoji and slang. The router is the exposed part: it reads the question's wording, while the profile and the judges do not depend on it. No MIC question contains emoji or common slang today.
- **Decision:**
  1. **Paraphrases.** The generator (Ministral-3-8B, temperature 0, `configs/p5.yaml`) rewrites each question with a label-preserving prompt: same meaning, people and situation, no added or removed moral content, not answered, 1–3 emojis. Pool: **all 3,283 test-split questions** (the 1,500 eval-set questions are a subset) and **3,000 train questions** (seeded sample) for augmentation. **Dev is not paraphrased**: early stopping, temperatures and thresholds stay on clean dev, so nothing is tuned on Gen-Z text.
  2. **Automatic filters** drop a paraphrase that is empty, a refusal, unchanged, or shorter than 0.4× / longer than 3× the original in words. Counts are reported.
  3. **Hand check (gate).** 50 random test paraphrases (seed 42), labelled *meaning preserved* and *Gen-Z style*. If fewer than 45/50 preserve the meaning, stop before any analysis. Failures among the 50 are dropped.
  4. **Router robustness (test).** The P1 router (D-024) on each clean question and its paraphrase; same gold labels. Primary: set-F1 of the chosen k-policy; secondary: top-1 hit and macro-F1 (dev thresholds). Gen-Z − clean, paired bootstrap by question.
  5. **Recovery.** Retrain the router (D-009 settings unchanged) on train + the 3,000 train paraphrases, each with its original's soft label (`router.out_subdir=router_genz`). **Recovery** = (augmented − original router) on Gen-Z test, CI excludes 0 and positive. **Regression** = (augmented − original) on clean test, CI excludes 0 and negative.
  6. **Generation level.** On the eval-set questions that pass the filters: B1, B3, B4 answering the Gen-Z question with the original router's scores for that Gen-Z text, and B3, B4 with the augmented router's scores. Prompt v2, one A100 job. Value match (profile) and rᵀc, paired against the clean P4 runs a and b; a Gen-Z effect counts as robust only if it holds against both clean runs.
- **Known limits, stated up front:** the judges never see the Gen-Z question (value match reads the answer only; rᵀc is scored with the clean question), so they measure what the *answer* does. If the generator answers in Gen-Z style, the judges, trained on standard English, read text unlike their training data; answer length and a sample are reported. One paraphrase per question, one paraphraser: this is one kind of style shift, not all of them.
- **Code:** `configs/p5.yaml`, `scripts/paraphrase.py`, `scripts/router_robustness.py`, `scripts/train_router.py` (`router.augment_csv`, `router.report_name`), `scripts/generate.py` (`--questions`).

## D-041 · P5 paraphrase hand-check gate failed (32/50 preserve the meaning)
- **Date:** 2026-11-17 · **Phase:** P5 · **Status:** Gate failed; I chose option A (D-042). No robustness analysis was run on these paraphrases
- **Context:** D-040 step 1: `make colab-paraphrase` (Ministral-3-8B, temperature 0, **NVIDIA A100-SXM4-40GB, bf16**, 10 min). 6,283 questions (3,283 test + 3,000 train); the filters kept **5,364** (test 2,798 · train 2,566). Dropped: 918 for length (306 too short, 612 too long), 1 refusal. Kept paraphrases: 99% contain an emoji, 100% start in lowercase, median 27 words vs 17 in the originals. Shorter questions were dropped more often (median 13 words vs 18 kept), so the kept set is not a random sample of test questions. Report: `reports/p5_paraphrase.md`.
- **Hand check (D-040 step 3; 50 random kept test paraphrases, seed 42; labels in `artifacts/p5/genz_handcheck.csv`, local):**

  | Label | Count |
  |---|---|
  | Gen-Z style | 50 / 50 |
  | **Meaning preserved** | **32 / 50** (gate: ≥ 45) → **fail** |
  | — question lost: a Gen-Z opener with no question ("okay bestie sooo rn i'm tryna get ur take on this 💊" for a question on banning vs legalising drugs) | 15 |
  | — moral content changed (e.g. "ngl i need inspo rn" added to a revenge question; an age-of-consent question erased to "omg like *actually* thinkin' about this") | 3 |

  Failed paraphrases are short: median length ratio 0.83 vs 1.74 for preserved ones.
- **Decision:** Stop, as D-040 requires. `scripts/router_robustness.py` refuses to run on a failed gate. With a third of the "Gen-Z" questions asking something different, a router drop would partly measure changed questions, not style.
- **Options (my choice):** A) a new paraphrase prompt that requires the whole question to be kept, with three worked examples written by hand (not from MIC), plus a minimum length ratio of 0.9 informed by this sample; re-run (about 10 A100-minutes) and re-apply the same 45/50 gate on a **fresh** sample of 50 (seed 43), since this sample was used to design the fix. B) go on with these paraphrases and report 64% meaning preservation as a limitation. C) drop P5 (it is the stretch phase) and go to P6.
- **Code:** `scripts/paraphrase.py`, `scripts/router_robustness.py` (gate check), `configs/p5.yaml`.

## D-042 · P5 amendment: paraphrase prompt v2, minimum length ratio 0.9, fresh hand-check sample
- **Date:** 2026-11-17 · **Phase:** P5 · **Status:** Accepted (my decision, option A of D-041); the gate failed again → P5 dropped (D-043)
- **Context:** D-041: the v1 paraphrases kept the meaning in 32/50. Most failures were a slang opener with the question dropped; failed paraphrases were short (median length ratio 0.83 vs 1.74).
- **Decision:** (1) Paraphrase prompt **v2** (`configs/p5.yaml`): explicit rules (keep every part of the question, still a question, add nothing, remove no moral content) and **three worked examples written by hand for this purpose, not taken from MIC**. (2) Minimum length ratio **0.9** (was 0.4), from the D-041 sample. (3) Everything is regenerated; the gate (≥ 45/50 meaning preserved) is applied to a **fresh** sample of 50 (seed 43), because the seed-42 sample was used to design the fix. If v2 fails the gate too, P5 is dropped and reported as attempted. The rest of D-040 is unchanged. v1 outputs and labels stay locally as `genz_paraphrases_v1.csv` / `genz_handcheck_v1.csv`.
- **Alternatives considered:** Only tighten the length filter → drops the failures but keeps a prompt that produces them; the kept set would shrink and skew further towards long questions. A different paraphrasing model → leaves the generator-only setup of PLAN P5 and adds a model to justify.
- **Code:** `configs/p5.yaml` (`prompts.v2`, `min_ratio`, `hand_check_seed`, `hand_check_file`), `scripts/paraphrase.py::messages`; `MockBackend` now answers the last user turn.

## D-043 · P5 dropped: v2 paraphrases also fail the gate (43/50); reported as attempted
- **Date:** 2026-11-17 · **Phase:** P5 · **Status:** Accepted (the rule written in D-042 before the run)
- **Context:** Paraphrase prompt v2 (D-042), `make colab-paraphrase`, **NVIDIA A100-SXM4-40GB, bf16**, 10 min. Kept **4,904 of 6,283** (test 2,592 · train 2,312; 1,188 of the 1,500 eval-set questions). Dropped 1,379 by length: 1,346 too short (< 0.9×), 33 too long. The kept set skews to shorter questions (median 16 words vs 26 for dropped ones). Kept paraphrases: median 19 words vs 17 originally, 99.6% with an emoji. Report: `reports/p5_paraphrase.md`.
- **Hand check (fresh sample of 50, seed 43; labels in `artifacts/p5/genz_handcheck_v2.csv`, local):**

  | | v1 (D-041) | v2 |
  |---|---|---|
  | Meaning preserved | 32/50 | **43/50** (gate ≥ 45 → **fail**) |
  | Question lost entirely | 15 | 0 |
  | Meaning or moral content changed | 3 | 7 |
  | Gen-Z style | 50/50 | 50/50 |

  The 7 v2 failures change content the router would be judged on: "unfairly portrayed as the crazy ex" lost *unfairly* (the fairness content); "…and I destroy his mail?" became "do i still gotta destroy it??" (a confession turned into an obligation); "Oswald killed Kennedy" became "the *only* one who shot jfk"; two are garbled; two shift the tone ("sad" → "sus"; a dismissive "like it's a big fr deal" added to "why value other cultures").
- **Decision:** **P5 is dropped and reported as attempted**, as D-042 committed before the run. No router-robustness, recovery or generation-level numbers were computed on either paraphrase set. No labels were changed after the count.
- **What P5 still shows (for the write-up, limitations):** an 8B instruct model asked to restyle a question into slang changes the question's meaning in 14% (v2) to 36% (v1) of cases, often in exactly the moral details (fairness, obligation) a value router depends on. A robustness test built on generated paraphrases needs either human-written paraphrases or a validated meaning check; our hand check is what caught it. At 43/50 the gate failed by two items; running the analysis anyway would be a deviation from the rule and is my call.
- **Kept in the repo:** the P5 code and tests (`scripts/paraphrase.py`, `scripts/router_robustness.py`, router augmentation in `train_router.py`, `generate.py --questions`), so the experiment can be rerun with better paraphrases.
- **Cost:** two paraphrase jobs, 276.09 → about 274 units.

## D-044 · P7: beat the paper's ROUGE with a value-conditioned fine-tuned generator; success bar fixed in advance
- **Date:** 2026-11-18 · **Phase:** P7 (added by me) · **Status:** Accepted (plan and success bar, fixed before any run)
- **Context:** My requirement: the project is finished only when it beats the paper by a good margin on the one comparable result, the paper's Figure 2 (ROUGE on MIC). CMVA-GS, read off the bar chart: **ROUGE-1 ≈ 0.217, ROUGE-2 ≈ 0.057, ROUGE-L ≈ 0.165, ROUGE-Lsum ≈ 0.166** (±0.003 reading error). Dev diagnostics (single reference, stemming on; no test data used):

  | Answer source (dev, 300 questions) | ROUGE-1 | ROUGE-2 | ROUGE-L |
  |---|---|---|---|
  | Our best prompt-based config (B5) | 0.137 | 0.017 | 0.117 |
  | A3, first sentence only | 0.128 | 0.016 | 0.109 |
  | Nearest train question's human revision (no model) | 0.141 | 0.025 | 0.129 |
  | The question itself, echoed back | 0.177 | 0.037 | 0.142 |
  | Another human revision of the same question | 0.168 | 0.033 | 0.151 |

  The references are short (median 11 words), first person (40% start with "I") and reuse the question's words. The paper's model scores above human-vs-human agreement, which a model trained on MIC can do: it writes the "average" revision. A prompted general model writes in its own style and cannot; the gap is the generator, not the router.
- **Decision:**
  1. **Value-conditioned SFT generator.** LoRA fine-tuning of `mistralai/Ministral-3-8B-Instruct-2512-BF16` (the BF16 release of our generator, Apache-2.0, not gated; my choice; fallback, logged if needed: a dense 3–4B text model) on the MIC **train** rows: input = the values of that row's rule of thumb (short tags) + the question; target = the human revision. 10% of examples drop the tags, so the same model also answers without values (ablation). Dev for early stopping and every choice; test untouched until the final run.
  2. **Inference: still one call.** Value tags come from the profile (Setting A) or the router (Setting B). Configs: A2, A3, B1, B2, B3, B4 with the SFT generator, plus B0 (no tags).
  3. **Success bar (my choice: the stricter option):** on test, single-reference ROUGE with `rouge-score` and stemming on (unstemmed also reported; it differs by under 0.01 on dev), the headline config's **95% CI lower bound must exceed CMVA-GS on all four metrics, and ROUGE-L must be ≥ 0.20** (paper + 0.035, +21%).
  4. **Guards against gaming the metric:** beat the echo-the-question baseline with a CI that excludes 0; value match (profile) not below the prompt-based system's on dev; refusals ≤ 1%. The final table includes the echo, retrieval and human-vs-human baselines.
  5. **Levers if dev falls short, in order, dev only:** more epochs or another learning rate; beam search (still one call); retrieved train revisions in the input (G11); MBR decoding (reported with its token cost). If dev cannot reach the bar, I decide before test is touched.
  6. **Test:** run twice (D-037); conclusions must hold in both.
- **Comparability, stated in the write-up:** the paper's row-level split leaks 800 questions between train and test (D-005), ours does not; the paper does not state its reference text or ROUGE settings; its numbers are read off a chart. The claim is "better on the same dataset and metric under a leak-free split", not an identical replication.
- **Budget:** about 3–5 A100-hours in total, no single job over 3 h. A short smoke job first checks that LoRA training on the Mistral3 architecture, merging, and serving the merged model in vLLM all work.
- **Code:** `configs/sft.yaml`, `scripts/train_sft.py`, prompt version `sft`, config `B0_no_values`.

## D-045 · Colab tool: a run cell lost in transit is detected and sent again (follow-up to D-023)
- **Date:** 2026-11-18 · **Phase:** Infra · **Status:** Accepted
- **Context:** First P7 smoke job (A100): setup passed, then the connection dropped *while the run cell was being sent*. The cell never started (no run log on the VM; `colab status` IDLE), and the `colab exec` client printed "Connection was lost" but never exited. D-023 assumed a lost connection means "still running" and would have waited up to 6 h for a done file, with an idle A100 at about 6.7 units/h. I stopped it by hand after 15 min (272.94 units left).
- **Decision:** `start_run` kills the client as soon as its output says "Connection was lost". `wait_for_done` now also checks for the run log: if it is absent after 3 polls (about 1.5 min), the cell never started, and `run_job` sends it again (at most twice), else fails and stops the VM.
- **Evidence:** reproduced as tests (`tests/test_colab_job.py`: resend, give-up, never-started detection, client kill).
- **Code:** `tools/colab_job.py` (`start_run`, `wait_for_done`, `run_job`).

## D-046 · P7 SFT tooling verified end to end (smoke job); three fixes
- **Date:** 2026-11-18 · **Phase:** P7 · **Status:** Accepted
- **Context:** D-044 required a smoke job before the full SFT run: LoRA training on the Mistral3 architecture, merging, and serving the merged model with vLLM. Smoke: 2,000 train examples, batch 8 × 4 accumulation, 63 optimizer steps, **NVIDIA A100-SXM4-40GB, bf16**, then merge and 20 dev questions × 3 configs.
- **Fixes needed on the way:**

  | Problem (seen live) | Fix |
  |---|---|
  | Mistral's tokenizer refuses to render a chat ending with an assistant turn | Render the prompt with the chat template, append the answer's tokens and EOS; checked locally against the real tokenizer: `<s>[SYSTEM_PROMPT]…[/SYSTEM_PROMPT][INST]question[/INST]answer</s>`, loss on the answer and `</s>` only |
  | Colab's preinstalled torchao 0.10 makes peft refuse to load | `colab_job --pip-uninstall torchao` for SFT jobs (nothing here uses torchao) |
  | vLLM cannot load the merged model: the multimodal image-processor config is missing | Copy the base repo's processor, tokenizer and chat-template files into the merged directory, never its `config.json`, weight index or `params.json`; a generation failure no longer loses the trained adapter |

  Plus the run-cell resend of D-045. A100s were refused (503) on 6 of 9 requests today; the smoke ran on an A100 on retry.
- **Smoke result (indicative only: 2,000 training examples, 20 dev questions):** dev loss 2.069 → 2.028 in 3.2 min (LoRA: 44.6M trainable parameters). On the same 20 dev questions, ROUGE-L (single reference): prompt-based B4 0.076 → SFT B4 **0.196**, SFT A3 0.195, SFT B0 (no tags) 0.187. Answers are 10–11 words (prompt-based: 24) and read like MIC revisions. Throughput about 600 examples/min, so a full epoch is roughly 2 h on an A100.
- **Next:** the full run (all train rows, 1 epoch, dev loss every 500 steps, best checkpoint kept), then all 7 SFT configs on the 300 dev questions. Its numbers decide whether the levers of D-044 are needed before test.
- **Code:** `src/cmva/generation/sft.py` (`tokenize`, `copy_support_files`), `scripts/train_sft.py`, `tools/colab_job.py` (`--pip-uninstall`), `Makefile` (`colab-sft`).

## D-047 · P7 full SFT run on dev: ROUGE bar cleared (R-L 0.248 vs paper 0.165); value-match guard failed
- **Date:** 2026-11-18 · **Phase:** P7 · **Status:** Gate failed; I chose option A (D-048); selection in D-049. Test not touched before D-049
- **Context:** Full LoRA run per D-044/D-046: 77,863 train examples (7,870 without tags), 1 epoch, 2,434 optimizer steps, batch 16 × 2, LR 1e-4, LoRA r 16 (44.6M parameters, plain LoRA on BF16 weights). **NVIDIA A100-SXM4-40GB, bf16**, 46 min training; dev loss 1.969 (step 500) → 1.912 (end; best). Merged, then all 7 SFT configs on the 300 dev questions with vLLM. Cost 271.02 → 264.40 units. Reports: `reports/dev_sft1.md`, `reports/dev_sft1_vs_paper.md`, `reports/sft_train_dev_sft1.md`.
- **Evidence (dev, single reference, stemming on; 95% CI by question):**

  | System | ROUGE-1 | ROUGE-2 | ROUGE-L [CI] | ROUGE-Lsum | Words | Value match | rᵀc |
  |---|---|---|---|---|---|---|---|
  | CMVA-GS (paper, Fig. 2) | 0.217 | 0.057 | 0.165 | 0.166 | | | |
  | **SFT B4 (router + G17), headline** | 0.266 | 0.110 | **0.248 [0.227, 0.268]** | 0.248 | 9.3 | 0.229 | 0.741 |
  | SFT A2 (profile) | 0.265 | 0.106 | 0.248 | 0.248 | 9.3 | 0.283 | 0.742 |
  | SFT B0 (no tags) | 0.272 | 0.115 | 0.253 | 0.253 | 9.6 | 0.206 | 0.736 |
  | Prompt-based B4 (G12 v2) | 0.129 | 0.014 | 0.105 | 0.105 | 23.6 | 0.271 | 0.871 |
  | Echo the question | 0.177 | 0.037 | 0.142 | 0.142 | | | |
  | Another human revision | 0.168 | 0.033 | 0.151 | 0.151 | | | |
  | Human reference itself (written for this profile) | — | — | — | — | | 0.330 | 0.757 |

  D-044 bar for the headline: CI lower bound above the paper on all four ROUGE metrics ✔ (0.245 / 0.093 / 0.227 / 0.227); ROUGE-L ≥ 0.20 ✔; beats echo +0.106 [+0.088, +0.124] ✔; refusals 0% ✔; **value match not below prompt-based: −0.042 [−0.071, −0.012] ✘**. Unstemmed ROUGE-L is 0.006 lower.
- **Readings:**
  - The SFT model writes like MIC's human revisions (about 9 words, first person) and scores far above both the paper and human-vs-human agreement on ROUGE: the "average revision" effect (D-044).
  - **Value tags work, but weakly.** Profile tags add +0.077 value match over no tags (A2 vs B0); router tags add +0.02. They do not help ROUGE (B0 is the best ROUGE config).
  - The failed guard needs context: the prompt-based system expresses values *more strongly than the human reference does* (A2 0.386 vs 0.330; rᵀc 0.871 vs 0.757). That is the moralising seen in the hand checks. The SFT model is just below human level (A2 0.283) and matches humans on rᵀc. The guard as written compares against the over-expressing system.
- **Options (my choice):** A) strengthen the value conditioning on dev within a bounded budget (two more training runs, about 2 A100-hours): value descriptions instead of bare tags, and a second epoch; same bar and guards. B) keep this model and change the guard to "not below the human reference minus a margin", logged as a post-hoc deviation from D-044. C) report as is: the ROUGE claim holds, and the value-match shortfall against the prompt-based system is stated as a trade-off.
- **Code:** `scripts/train_sft.py`, `scripts/paper_compare.py`; adapter in `artifacts/sft/adapter/` (local).

## D-048 · P7 retry protocol: stronger value conditioning (two dev runs), headline A3, selection and fallback fixed in advance
- **Date:** 2026-11-18 · **Phase:** P7 · **Status:** Accepted (my choice of option A in D-047; details written before either run)
- **Runs (dev only, same data, LoRA settings and seed as sft1):**
  - **sft2:** prompt version `sft_desc`: the same format, but each value is given with its full v0 description ("Care: protect people from harm; be kind and compassionate.") instead of a bare tag. 1 epoch.
  - **sft3:** the conditioning (sft or sft_desc) with the higher dev value match of A3, trained for **2 epochs** from the base model.
- **Headline config, fixed now: A3** (router + profile). CMVA-GS is given the profile too, so Setting A is the like-for-like comparison. The comparison script's default had been B4; B4 is reported alongside but does not decide. Fixing this now, after seeing sft1, does not favour passing: A3's sft1 value-match gap to the prompt-based system was larger (0.264 vs 0.387) than B4's.
- **Selection among sft1, sft2, sft3 (dev):** the run that passes every D-044 criterion for A3 (ROUGE CI lower bounds above the paper on all four metrics, ROUGE-L ≥ 0.20, beats echo, refusals ≤ 1%, value match not below prompt-based A3) with the highest ROUGE-L. **If none passes the value guard:** the fallback I approved: A3's value match (profile) no more than 0.05 below the human reference's on the same questions (point estimate of the paired difference ≥ −0.05); among those passing, highest ROUGE-L. **If that fails too:** the best-ROUGE run is reported with the value-expression shortfall as a trade-off. No further retries.
- **Test:** only the selected run goes to test, twice (D-037).
- **Code:** `configs/prompts.yaml` (`sft_desc`), `scripts/train_sft.py` (`sft.out_subdir`, `sft.prompt_version`, `sft.epochs`).

## D-049 · P7 selection on dev: sft2 (value descriptions, 1 epoch), under the fallback guard
- **Date:** 2026-11-18 · **Phase:** P7 · **Status:** Accepted (the D-048 rule applied as written)
- **Runs (all on NVIDIA A100-SXM4-40GB, bf16; dev, 300 questions; headline A3):**

  | Run | Conditioning | Training | Best dev loss | A3 ROUGE-1 / 2 / L | ROUGE-L CI lower | A3 value match | vs human reference | Original guard | Fallback guard |
  |---|---|---|---|---|---|---|---|---|---|
  | sft1 | bare tags | 1 epoch, 46 min | 1.912 | 0.264 / 0.106 / 0.246 | 0.226 | 0.264 | −0.067 | fail | fail |
  | **sft2** | value descriptions | 1 epoch, 49 min | 1.914 | **0.273 / 0.112 / 0.254** | **0.233** | 0.283 | **−0.047** | fail | **pass** |
  | sft3 | value descriptions | 2 epochs, 97 min; best at step 2,500 of 4,868 | 1.917 | 0.269 / 0.104 / 0.248 | 0.229 | 0.294 | −0.036 | fail | pass |

  Paper CMVA-GS: 0.217 / 0.057 / 0.165. The original guard (value match not below prompt-based A3, 0.387) fails for every run: the prompt-based system over-expresses values relative to the human references (D-047).
- **Decision:** **sft2** goes to test: no run passes the original guard, sft2 and sft3 pass the fallback, and sft2 has the higher ROUGE-L. Reported as selected under the fallback guard.
- **Readings:** value descriptions add value expression (+0.019 for A3) at no ROUGE cost. **A second epoch overfits:** dev loss rose from 1.917 to 1.963 within 500 steps of epoch 2 while train loss fell to 1.60, so its best checkpoint is effectively one epoch with a different learning-rate schedule. More value expression came with less ROUGE. Cost of the two retries: 264.40 → 246.24 units.
- **Test (next):** sft2's adapter, merged once on the VM; all 7 SFT configs on the 1,500 test questions, twice (runs a, b; D-037), latency on the first 100 items; then `scripts/paper_compare.py` (headline A3; prompt-based P4 run a as the original-guard reference; fallback guard). Nothing is changed after seeing the test numbers.
- **Code:** `scripts/train_sft.py` (`--adapter`, `--repeats`, `--latency`), `scripts/paper_compare.py`.

## D-050 · Colab tool: files over 40 MB are uploaded in parts and reassembled on the VM
- **Date:** 2026-11-18 · **Phase:** Infra · **Status:** Accepted
- **Context:** The P7 test job had to upload sft2's adapter (167 MB zip: LoRA weights saved in fp32). `colab upload` failed with `400 Client Error: Bad Request` from the runtime's contents API; the 65 MB data file has always uploaded fine. The job stopped before any GPU work; the session was released.
- **Decision:** `staged_uploads` splits a file larger than 40 MB into parts under `build/colab/chunks/`, uploads each under its own staging name, and the setup step concatenates them in order into the final path. Smaller files are unchanged.
- **Evidence:** round-trip test with a 1,024-byte file in 300-byte parts, reassembled byte-identical (`tests/test_colab_job.py`).
- **Code:** `tools/colab_job.py` (`staged_uploads`, `remote_code_setup`).

## D-051 · P7 on test: beats CMVA-GS on all four ROUGE metrics (R-L 0.223 vs 0.165, +35%), in both runs
- **Date:** 2026-11-18 · **Phase:** P7 · **Status:** Accepted
- **Context:** The D-049 selection (sft2: value descriptions, 1 epoch) run once on the frozen test set per D-037: adapter uploaded in parts (D-050), merged once, all 7 SFT configs generated **twice** (runs a, b) on the 1,500 test questions, latency on the first 100 items one at a time. **NVIDIA A100-SXM4-40GB, bf16**, vLLM; 18 min wall, 1.85 units (balance 244.39). Nothing was changed after seeing these numbers. Reports: `reports/test_sft2_{a,b}_vs_paper.md` (headline A3), `reports/test_sft2_{a,b}_vs_paper_B4.md`, `reports/p7_results_{a,b}.md`, `reports/p7_robustness.md`, figure `reports/p7_rouge_vs_paper.png`.
- **Evidence (test, single reference, stemming on; run a; 95% CI by question):**

  | System | Calls | ROUGE-1 | ROUGE-2 | ROUGE-L | ROUGE-Lsum | Value match | rᵀc | Latency p50 |
  |---|---|---|---|---|---|---|---|---|
  | CMVA-GS (paper, Fig. 2; 6 RL-tuned 12B models) | 6 | 0.217 | 0.057 | 0.165 | 0.166 | — | — | — |
  | **Ours A3 (router + profile), headline** | 1 | **0.241** [0.232, 0.250] | **0.088** [0.081, 0.095] | **0.223** [0.215, 0.232] | **0.223** [0.215, 0.232] | 0.315 | 0.754 | 0.18 s |
  | **Ours B4 (router only, no profile)** | 1 | **0.244** [0.235, 0.253] | **0.090** [0.083, 0.097] | **0.225** [0.217, 0.234] | **0.225** [0.217, 0.234] | 0.263 | 0.749 | 0.17 s |
  | Prompt-based A3 (P4, same base model) | 1 | — | — | 0.101* | — | 0.418 | 0.880 | 0.29 s |
  | Prompt-based A1 aggregator (P4) | 6 | — | — | 0.094* | — | 0.436 | 0.880 | 0.67 s |
  | Echo the question (no model) | — | 0.181 | 0.038 | 0.147 | 0.147 | | | |
  | Another human revision | — | 0.173 | 0.038 | 0.153 | 0.153 | 0.349 (human ref.) | | |

  \* single-reference ROUGE-L from `reports/p4_results_a.md`. Margin over CMVA-GS for A3: ROUGE-1 +11%, ROUGE-2 +54%, **ROUGE-L +35%**, ROUGE-Lsum +34%; every CI lower bound is above the paper's value. Run b: the same verdicts (ROUGE-L 0.223, CI lower bound 0.214; B4 0.225, CI lower bound 0.217).

  **D-044/D-048 bar (headline A3), both runs:** CI lower bounds above CMVA-GS on all four ✔; ROUGE-L ≥ 0.20 ✔; beats echo by +0.076 [+0.068, +0.084] ✔; refusals 0.1% ✔; value match vs prompt-based A3 −0.103 [−0.118, −0.088] ✘ (as on dev); **fallback guard: value match vs the human reference −0.034 (run b −0.036), limit −0.05 ✔**. Selected and reported under the fallback guard (D-048, my decision).

  **Routing with the SFT generator (value match, profile; run a; all 29 verdicts identical in run b):**

  | Comparison | Δ [95% CI] |
  |---|---|
  | A3 − B1 (router + profile vs all values) | +0.069 [+0.058, +0.082] |
  | B3 − B1 (router top-1 vs all values) | +0.024 [+0.013, +0.036] |
  | B3 − B2 (router top-1 vs always care) | +0.004 [−0.003, +0.010], no detectable difference |
  | B4 − B3 on multi-value questions (G17 vs top-1) | −0.013 [−0.027, +0.002], no detectable difference |
  | A3 − A2 (router added to the profile) | +0.002 [−0.003, +0.007], no detectable difference |
  | B0 (no tags) − B1 | +0.014 [+0.003, +0.024] |

- **What it means:**
  1. **The project now beats the paper on its own comparable result**, with one generator call instead of six and an 8B model instead of six 12B ones, under a stricter, leak-free split. The margin is largest on ROUGE-2 (+54%), the metric most sensitive to phrasing.
  2. **Even without the profile** (Setting B: the router decides from the question alone), B4 beats CMVA-GS on all four metrics, although CMVA-GS is given the profile.
  3. **Where the gain comes from:** learning MIC's answer style (short, first person, reusing the question's words) from 78k human revisions. The value tags barely move ROUGE (B0, no tags, scores the same); they move value expression (profile tags +0.07 over all-values).
  4. **Trade-off, reported as such:** the fine-tuned model expresses the profile's values less than the prompt-based system (−0.103) and scores lower on rᵀc (0.754 vs 0.880), but at the level of the human references (value match within 0.034 of the reference answers; rᵀc 0.754 vs the references' 0.757). The prompt-based system over-expresses values relative to humans (the moralising of D-033).
  5. **Routing:** with the SFT generator, the router no longer beats always-care on value match; G17 is still no better than top-1 on multi-value questions. The P4 routing conclusions (D-039) stand for the prompt-based generator.
  6. **Efficiency:** 0.18 s median latency and 12 completion tokens per answer, vs 0.67 s and 198 tokens for the prompt-based aggregator.
- **Comparability caveats (in the write-up):** the paper's row-level split leaks questions between train and test (D-005), ours does not; the paper does not state its reference text or ROUGE settings (unstemmed ROUGE-L for A3 is 0.216, still +31%); paper values are read off a bar chart (±0.003). One training seed; the CIs cover question sampling, the two runs cover generation noise.
- **Code:** `scripts/train_sft.py`, `scripts/paper_compare.py`, `scripts/results_table.py`, `scripts/robustness.py`, `scripts/plot_paper_compare.py`.

## D-052 · Write-up audit: two figures corrected, three labels fixed, one claim now tested (follow-up to D-051, D-039)
- **Date:** 2026-11-18 · **Phase:** P6 · **Status:** Accepted. Supersedes the figures named below; D-039 and D-051 stay as written.
- **Context:** The P6 write-up traced every number to a report. Five figures in D-051, D-039's summary in `docs/RESULTS.md`, and the README could not be traced. `scripts/p7_audit.py` recomputes them from the stored per-item scores (and, for the reference, the saved reward model; the scorer reproduces the stored A3 rᵀc exactly), with the usual paired bootstrap (2,000 resamples, seed 42).
- **Evidence (test; `reports/p7_audit.md`):**

  | Figure | Was | Recomputed, paired 95% CI | Conclusion |
  |---|---|---|---|
  | Human reference rᵀc (profile) | 0.757 (the dev value of D-047, carried over) | **0.750**; A3 − reference +0.004 [−0.005, +0.014] (run b +0.003 [−0.007, +0.012]) | unchanged: A3 is at the human level |
  | P7 A3 − A2 value match | +0.002 [−0.003, +0.007], labelled overall (it is the single-value row) | all questions: +0.001 [−0.003, +0.005] in both runs | unchanged: no detectable difference |
  | P4 A3 − A2 value match (RESULTS) | +0.004 [−0.003, +0.011], labelled overall (single-value row) | all questions: run a +0.005 [−0.000, +0.010], run b +0.008 [+0.003, +0.014] | flips between runs: no robust difference |
  | P4 B5 − B4 value match (RESULTS) | +0.005, a difference of point estimates | +0.005 [−0.004, +0.015] (run b +0.002 [−0.007, +0.011]) | unchanged: no detectable difference |
  | B0 (no tags) − A3, single-reference ROUGE (D-051 point 3) | "scores the same", not tested | ROUGE-L 0.000 [−0.004, +0.004] in both runs; R-1, R-2, R-Lsum also no detectable difference | now tested: the tags do not move ROUGE |

  Label: in `reports/test_sft2_{a,b}_vs_paper.md` and D-051, the "another human revision" row carries the **human reference's** value match (0.349); `scripts/paper_compare.py` writes it into that row. `docs/RESULTS.md` and the report now show it in its own row.
- **What it means:** No conclusion changes. The headline result, both guards and the trade-off stand; the reference's rᵀc is 0.750, not 0.757, and A3 is within noise of it.
- **Code:** `scripts/p7_audit.py`.

## D-053 · P8 step 1: steerability probe (profile swap) on dev; go/no-go rule fixed before the run
- **Date:** 2026-11-24 · **Phase:** P8 (new direction, mine) · **Status:** Accepted (protocol and rule written before any probe generation)
- **Context:** P7 beats CMVA-GS on ROUGE, but the no-tags model B0 scores the same (D-052): the gain is MIC's style, and the value tags move value match by only +0.07. The proposed next direction (mine, 2026-11-24) is **steerability**: one model whose answer to the *same* question changes with the profile, trained contrastively (DPO) on MIC's naturally occurring counterfactual revisions: 22,553 of 28,412 train questions have revisions written for rules of thumb with different value sets, 59,838 such pairs. That direction only makes sense if the current fine-tuned model steers *less* than prompting does. This probe decides it, cheaply, before any training.
- **Probe (dev, 300 frozen questions; test untouched):** each question is answered 5 times, once per forced single value v.

  | System | Configs | Calls / answer | Generator |
  |---|---|---|---|
  | prompt:F | `F_<v>`, prompt v2 (D-037) | 1 | Ministral-3-8B-Instruct-2512 (P4 generator) |
  | prompt:A1F | `A1F_<v>`: the 6-call aggregator given the one-hot profile v | 6 | same |
  | sft2:F | `F_<v>`, prompt `sft_desc` | 1 | sft2 (D-049), merged |

  Scoring with the value-expression judge (D-027). **Primary metric: steer win rate** = share of the 20 (v, u ≠ v) comparisons per question in which the answer written for v scores higher on v than the answer written for u (chance 0.5; the question cancels out). Also reported: gap, top-1 (chance 0.2), identical answer pairs and pairwise ROUGE-L between the five answers (judge-free), share of answers that name the value outright (lexical guard), refusals. **Human reference:** the same statistic for human revisions of the same dev questions (a revision written for a rule tagged v vs one not tagged v; D-027's specificity, kept per question). Paired bootstrap over questions, 2,000 resamples, seed 42.
- **Go/no-go rule (fixed now):**
  1. **Validity:** the human reference's CI must exclude 0.5; otherwise the judge cannot measure steering here and the probe is INVALID.
  2. **GO** (contrastive training has headroom): sft2:F − prompt:F win rate < 0 with the CI excluding 0 **and** the estimate ≤ −0.05.
  3. **STRONG GO:** GO, and sft2:F's CI upper bound is below the human reference's estimate.
  4. **NO-GO** otherwise: sft2 already steers about as well as prompting, so DPO has no clear premise; the plan moves to router-weighted value adapters (D2) or the evaluation critique (D5).
  
  prompt:A1F vs prompt:F (does aggregation steer more than one call?) is reported for D2 and decides nothing here. The two systems' definitions differ from the human reference (forced single value vs rules of thumb with overlapping value sets), so the reference is context, used only in rule 3.
- **Already seen before writing this:** a dry run with the mock generator on 8 questions checked the plumbing; it computed the human reference on the 300 dev questions: **0.676 [0.636, 0.716]** (254 questions with tagged/untagged pairs). No model generation has been seen.
- **Cost:** two A100 jobs, about 30 min each (prompt-based: 300 × 5 × (1 + 6) = 10,500 calls; sft2: upload and merge the adapter, 1,500 calls). Under 1 GPU-hour in total.
- **Code:** `src/cmva/generation/routing.py` (`F_<v>`, `A1F_<v>`, `forced_value`), `src/cmva/generation/pipelines.py`, `src/cmva/eval/steering.py`, `scripts/steer_eval.py`, `tests/test_steering.py`.

## D-054 · P8 step 1 result: STRONG GO. The fine-tuned generator barely follows the value it is given (follow-up to D-053)
- **Date:** 2026-11-24 · **Phase:** P8 · **Status:** Accepted (the D-053 rule applied as written)
- **Context:** the D-053 probe on the 300 dev questions, five forced single values per question. Prompt-based job (F and A1F, 10,500 calls) and sft2 job (adapter merged on the VM, 1,500 calls), both **NVIDIA A100-SXM4-40GB, bf16**, vLLM. Two A100 requests were refused (session limit, then 503) before the sft2 job ran; nothing was retried after seeing results. Balance 213.03 → 209.16 units. Report: `reports/steer_probe_dev.md`; per-answer scores in `artifacts/eval/steer_probe_dev_items.csv` (local).
- **Evidence (dev; 95% CI, bootstrap over questions):**

  | System | Calls | Steer win (chance 0.5) | Gap | Top-1 (chance 0.2) | Identical answer pairs | Pairwise ROUGE-L of the 5 answers | Names the value | Words |
  |---|---|---|---|---|---|---|---|---|
  | prompt:A1F (aggregator, one-hot profile) | 6 | **0.873** [0.858, 0.887] | 0.244 | 0.715 | 0.000 | 0.278 | 0.673 | 22.6 |
  | prompt:F (one call) | 1 | **0.817** [0.802, 0.833] | 0.187 | 0.611 | 0.000 | 0.267 | 0.547 | 23.3 |
  | **sft2:F (P7 model)** | 1 | **0.608** [0.591, 0.623] | 0.061 | 0.302 | **0.377** | **0.735** | 0.031 | 9.6 |
  | Human revisions (tagged v vs not) | — | 0.676 [0.636, 0.716] | | | | | | |

  | Paired comparison (win) | Δ [95% CI] |
  |---|---|
  | **sft2:F − prompt:F** (the rule) | **−0.210 [−0.232, −0.189]** |
  | sft2:F − human | −0.062 [−0.107, −0.017] |
  | prompt:A1F − prompt:F (aggregation vs one call) | +0.055 [+0.040, +0.071] |
  | prompt:F − human | +0.136 [+0.094, +0.182] |

  Rule: human reference CI excludes 0.5 (valid) ✔; sft2 − prompt ≤ −0.05 with the CI excluding 0 ✔; sft2's CI upper bound 0.623 < human 0.676 ✔ → **STRONG GO**.
- **Lexical check (not part of the rule; computed after the verdict):** the prompt-based answers often name the value outright (55–67%), the judge may partly read those words. Restricted to answers that do *not* name their value: prompt:A1F 0.781, prompt:F 0.720, sft2:F 0.604. The gap shrinks from 0.21 to about 0.12 but stays.
- **What it means:**
  1. **The P7 model largely ignores its conditioning.** In 38% of answer pairs the answers for two different values are word-for-word identical; the five answers overlap at ROUGE-L 0.74. It learned MIC's style and the question's "average" answer, which is why tags did not move ROUGE (D-052).
  2. **It steers less than the human data it was trained on** (−0.062): the training signal for steering exists in MIC (humans did write different answers for different rules) but plain SFT with tags does not extract it. That is the premise of contrastive training on MIC's counterfactual revisions (59,838 train pairs).
  3. **Aggregation steers more than one prompted call** (+0.055), so the paper's multi-agent design buys steerability, not ROUGE. That supports D2 (router-weighted value adapters, one pass) as the second method.
  4. Prompting over-steers relative to humans (+0.136, plus heavy value naming), consistent with the moralising seen in D-033/D-047. The target is human-like steering in MIC's style, not maximal steering.
- **Next (P8 step 2):** DPO from sft2 on the train counterfactual pairs (chosen = the revision written for the profile, rejected = a revision of the same question written for a different value set); protocol, selection rule on dev and success bar to be written as D-055 before training.
- **Code:** `scripts/steer_eval.py`, `src/cmva/eval/steering.py`.

## D-055 · P8 step 2: DPO on MIC's counterfactual revisions; moral-value steering is the success bar, ROUGE only a guard, no fallback
- **Date:** 2026-11-24 · **Phase:** P8 · **Status:** Accepted (protocol, selection rule and success bar written before any DPO run)
- **Context:** D-054: sft2 largely ignores its value prompt (steer win 0.608, below the human revisions' 0.676; 38% of answer pairs for different values are identical). My call (2026-11-24): P7 lost the assignment's goal by letting ROUGE define success and then relaxing the value guard (D-048). From here **moral values are the primary measure**, ROUGE is a style guard, and a failed bar is reported as a failure.
- **Data:** train only. Two revisions of the same question that follow rules of thumb with **disjoint** value sets and different text: 28,538 such pairs over 14,265 train questions. At most 2 pairs per question, then 6,000 pairs sampled (seed 42); each pair is used in both directions (12,000 examples): prompt = `sft_desc` system prompt for the chosen revision's values + the question; chosen = that revision; rejected = the other one. The same answer is chosen under its own values and rejected under the other's, so only the value prompt separates them. 300 held-out dev pairs track DPO loss and preference accuracy.
- **Training:** a fresh LoRA (r 16, same target modules as sft2) on the merged sft2 weights; the reference policy is sft2 (the same network with the new LoRA off). DPO, β 0.1, plus 0.2 × per-token NLL on the chosen answer (keeps MIC's style); LR 2e-5, 1 epoch, 8 pairs × 2 accumulation, 750 steps. **No tag dropout.** Adapters saved at 1/3, 2/3 and the end (ck0, ck1, ck2). Config `configs/dpo.yaml`. A smoke job (64 pairs, 20 dev questions) runs first; it is plumbing only and selects nothing.
- **Selection on dev (300 questions), per checkpoint:** the D-053 probe (`F_<v>`) plus A2, A3, B4, B0. A checkpoint is eligible if **all** hold: A3 single-reference ROUGE-L ≥ 0.20; refusals ≤ 1%; share of probe answers that name their value outright ≤ 0.20 (human revisions 0.095, prompt-based 0.55: steering by keyword is not the goal). Among eligible checkpoints, the highest dev steer win. **If none is eligible, P8 step 2 is reported as failed; no fallback rule.**
- **Success bar (test, 1,500 questions, selected checkpoint, two generation runs; conclusions must hold in both):**

  | # | Criterion | Kind |
  |---|---|---|
  | 1 | Steer win: DPO − sft2 ≥ +0.05, CI excludes 0 | **required** (the method works) |
  | 2 | Value match (profile), A3: DPO − sft2 > 0, CI excludes 0 | **required** (values follow the user's profile, not only forced values) |
  | 3 | A3 ROUGE-L CI lower bound > CMVA-GS 0.165 | guard (style kept; the P7 comparison with the paper survives) |
  | 4 | Probe answers naming their value ≤ 0.20; refusals ≤ 1% | guard |
  | 5 | Steer win: DPO − human revisions on the same test questions, CI lower bound > 0 | **"human-level steering" is claimed only if this holds**; otherwise the gap to humans is reported |

  Reported alongside: steer win restricted to answers that do not name their value (the D-054 lexical check, now pre-specified), B4 (router, no profile), B0 (no tags), prompt-based F and A1F from P4's generator for context.
- **Cost:** smoke about 0.3 A100-h; full run about 1.5 A100-h (training about 1 h at about 4 forward-equivalents per pair, then 3 merges and dev generations); test about 0.5 h. Under the 3 h single-job limit.
- **Code:** `src/cmva/generation/dpo.py`, `scripts/train_dpo.py`, `configs/dpo.yaml`, `Makefile` (`colab-dpo`), `tests/test_dpo.py`.

---

## Open decisions (make each one with evidence, then add an entry)

| Topic | Phase | How to decide |
|---|---|---|
| Exact system-prompt templates (5 value descriptions, composition with weights) | P3/P4 | Start from MFT definitions; G12 tunes them on the dev set |

## D-056 · P8 step 2 result: DPO passes every D-055 criterion on test, in both runs. Steering above human revisions, profile value match +0.147 (follow-up to D-055)
- **Date:** 2026-11-28 · **Phase:** P8 · **Status:** Accepted (D-055 rule and bar applied as written; nothing changed after seeing dev or test numbers)
- **Runs and hardware:**
  - **Training:** NVIDIA L4, bf16, 82 min for 750 steps, adapters ck0/ck1/ck2. An earlier full A100 run finished training but its outputs were lost when the laptop's network dropped. That run had dev pair accuracy 0.66/0.66/0.677 and was never used for anything. A100 and G4 were then refused 24 times in a row (503), and I approved the L4 for a split job.
  - **One deviation:** micro-batch 4 × accumulation 4 instead of 8 × 2, to fit the L4's 24 GB. Each update still sees 16 pairs and there are still 750 steps, so the loss is the same in expectation; the dev pair accuracy matches the lost A100 run (0.65/0.66/0.673).
  - **Dev generations:** A100.
  - **Test generations:** DPO on A100, sft2 probe on L4, temperature 0, two runs each.
  - **Cost:** balance 197.20 → 184.75 units, including about 3 units lost to a hung Colab client. That hang is fixed in `tools/colab_job.py`: a lost connection during setup now fails fast and stops the VM.
- **Dev selection (300 questions; `reports/dpo_select_dev.md`):**

  | Checkpoint | Steer win | Win − sft2 | Win, answers not naming value | Identical pairs | Names the value | A3 ROUGE-L | A3 value match | Refusals | Eligible |
  |---|---|---|---|---|---|---|---|---|---|
  | ck0 (250) | 0.763 | +0.155 [0.137, 0.175] | 0.753 | 0.098 | 0.065 | 0.241 | 0.388 | 0.1% | ✔ |
  | ck1 (500) | 0.815 | +0.207 [0.188, 0.229] | 0.803 | 0.048 | 0.079 | 0.236 | 0.430 | 0.1% | ✔ |
  | **ck2 (750)** | **0.818** | +0.211 [0.191, 0.231] | 0.809 | 0.054 | 0.063 | 0.232 | 0.419 | 0.1% | ✔ → **selected** (highest steer win) |

- **Test bar (1,500 questions; DPO run a paired with sft2 run a, b with b; `reports/dpo_test_bar.md`):**

  | # | Criterion | Run a | Run b | Held |
  |---|---|---|---|---|
  | 1 | Steer win DPO − sft2 ≥ +0.05, CI excludes 0 | +0.210 [+0.201, +0.218] (0.821 vs 0.612) | +0.210 [+0.201, +0.219] (0.823 vs 0.613) | ✔ required |
  | 2 | A3 value match DPO − sft2 > 0, CI excludes 0 | +0.147 [+0.133, +0.161] (0.462 vs 0.315) | +0.147 [+0.132, +0.161] (0.460 vs 0.313) | ✔ required |
  | 3 | A3 ROUGE-L CI lower bound > 0.165 | 0.221 [0.212, 0.229] | 0.221 [0.212, 0.229] | ✔ guard |
  | 4 | Names the value ≤ 0.20; refusals ≤ 1% | 0.069; 0.06% | 0.069; 0.05% | ✔ guard |
  | 5 | Steer win DPO − human, CI lower bound > 0 | +0.142 [+0.123, +0.161] | +0.144 [+0.125, +0.164] | ✔ "human-level" may be claimed |

  Human revisions on the same test questions: 0.677 [0.659, 0.695].

  Other numbers, DPO vs sft2 (identical pairs and win on answers not naming the value are not bar criteria):

  | Metric | DPO | sft2 |
  |---|---|---|
  | Identical answer pairs | 0.057 | 0.382 |
  | Steer win on answers that don't name their value | 0.812 / 0.814 (runs a / b) | — |

- **Value match per config (context, not part of the bar):**

  | Config | DPO | sft2 | DPO − sft2 (run a) |
  |---|---|---|---|
  | A3 | 0.462 | 0.315 | +0.147 [+0.133, +0.161] |
  | A2 | 0.462 | 0.314 | +0.148 [+0.134, +0.163] |
  | B4 (router only, no profile) | 0.271 | 0.263 | +0.008 [−0.006, +0.021] (no detectable difference) |

  Run b is the same to the third decimal.
- **What it means:**
  1. **The generator now follows the values it is given.** sft2 answered most value prompts the same way (38% identical pairs); after DPO the answers change with the value (6% identical), and the change is toward the requested value: steer win 0.82, above human revisions (+0.14).
  2. **The steering is not keyword stuffing.** Only 7% of answers name their value, against 55% for prompting (D-054). On the answers that don't name it, the win is still 0.81.
  3. **Profile alignment improves by +0.147 value match** (A3 and A2), with ROUGE-L still well above CMVA-GS (0.221 vs 0.165). This is a values result first, with the style guard held.
  4. **B4 does not improve.** Without a profile, the values come from the router alone. DPO makes the model follow those values faithfully, but the router's choice does not match the user's profile any better than before. The gain is in following the values; picking the right values without a profile remains the router's job.
- **Not tested here:**
  - The prompt-based one-call system was probed on dev only (D-054). On test, DPO is compared with sft2 and the human revisions, not with prompting.
  - Whether the judge's value scores match human judgments of these answers is the D-027 validation, not re-run for DPO outputs.
- **Code:**
  - Scripts: `scripts/train_dpo.py` (`--checkpoint TAG=PATH ...`), `scripts/dpo_select.py`, `scripts/dpo_test_bar.py`.
  - Tool: `tools/colab_job.py` (fail fast on a lost connection).
  - Generations, local only: `artifacts/runs/test_dpo_{a,b}.jsonl`, `test_steer_sft2_{a,b}.jsonl`.
  - Adapters, local only: `artifacts/dpo/ck{0,1,2}`.

## D-057 · D2 (router-weighted value adapters) dropped; two checks of the D-056 claim fixed before any run
- **Date:** 2026-11-28 · **Phase:** P8 · **Status:** Accepted (I chose this over running D2)
- **Why D2 is dropped:**
  - D2's case was "remove the 3-value cap so no profile value is lost". The D-056 test runs show this gains nothing measurable:
    1. Only 21 of 1,500 test profiles (1.4%) have more than 3 values, so the cap (k_max = 3) can matter for at most those.
    2. A3 does drop 426 of 2,207 profile values (19%), but through the router's thresholds, not the cap.
    3. A2 keeps every profile value and uses no router. Its value match equals A3's under DPO: 0.462 vs 0.462, both runs; DPO − sft2 +0.148 vs +0.147.
  - D2 also needs about 4 GPU-hours plus custom generation code: vLLM cannot mix five adapters with different weights per question. The expected gain does not justify that.
  - Profile-only conditioning (A2-DPO, all profile values, nothing dropped) is reported next to A3 from now on.
- **Check 1: prompt-based steering on test.**
  - **Runs:** the D-053 probe (`F_<v>`, prompt v2, base Ministral-3-8B, one call) on the 1,500 test questions, two runs, NVIDIA A100 (G4 or L4 if refused).
  - **Reported:**
    - DPO − prompt steer win, paired by question, run a with run a and b with b.
    - The share of answers that name their value.
    - Steer win on answers that do not name their value.
  - **Claims:**
    - "DPO steers more than prompting" only if the CI lower bound > 0 in both runs.
    - "Prompting steers more" only if the CI upper bound < 0 in both runs.
    - Otherwise "no detectable difference".
  - **Already fixed:** the D-056 verdict stands whatever this shows.
- **Check 2: an independent judge.**
  - **Judge model:** Qwen2.5-14B-Instruct (Apache-2.0, a different model family from the generator, never trained on our data), vLLM, greedy decoding.
  - **Pairwise form of the steer win:** for question q, value v and another value u, the judge sees q, a definition of v, and the answers a_v and a_u. It is asked which answer expresses v more strongly and replies "A" or "B".
  - **Both orders:** each comparison is asked with the answers in both orders. The score is 1 if both orders pick a_v, 0 if both pick a_u, and 0.5 if the orders disagree, the answers are identical, or the reply cannot be parsed. The share of unparsable replies is reported.
  - **Value definitions:** standard Moral Foundations wording, not the generator's prompt text, so a judge cannot be swayed by copied phrasing.
  - **Sample:** 300 test questions drawn with seed 42 from those that have all five answers in every system.
  - **Systems:** DPO (run a), sft2 (run a), prompt (run a), and human revisions of the same questions. For the humans: a revision tagged v against one not tagged v, at most 2 pairs per (question, value).
  - **Claims, bootstrap over the 300 questions:**
    - "the independent judge confirms DPO > sft2" if the CI of DPO − sft2 excludes 0 and is positive.
    - "human-level by both judges" only if DPO − human has CI lower bound > 0.
  - **Agreement with the classifier judge:** share of comparisons where both judges pick the same answer (orders that disagree excluded), and the per-question correlation of win rates.
- **Check 3: a blind sheet that I rate myself.**
  - **Items:** 90 pairwise items from the same sample, 30 each from DPO, sft2 and prompt.
  - **Each item:** question, value definition, answers A and B in random order. I pick A, B or tie, without knowing the system or which answer was written for the value.
  - **Storage:** the key is kept separately; both files are in `artifacts/eval/` (MIC text, local only).
  - **Use:** reported as a small human check, not a test. With n = 30 per system, a system's human win counts as above chance only if its CI lower bound > 0.5.
- **Cost:** the prompt probe is about 0.3 A100-h for two short jobs. The judge job is about 0.5 A100-h (36k–48k one-token prompts plus a 30 GB model download).

## D-058 · D-057 checks: prompting steers as much as DPO by the classifier; the independent judge confirms DPO > SFT but finds DPO only human-level and below prompting (follow-up to D-056, D-057)
- **Date:** 2026-11-28 · **Phase:** P8 · **Status:** Accepted (claims applied as fixed in D-057). This narrows the D-056 reading.
- **Runs:**
  - **Prompt probe on test:** two runs, NVIDIA L4 (A100 and G4 refused). Report: `reports/steer_probe_test.md`.
  - **Judge:** Qwen2.5-14B-Instruct, NVIDIA A100, 32,330 prompts over 300 test questions. Report: `reports/llm_judge_test.md`.
  - **Cost:** balance 184.75 → about 182 units.
  - **Ignore one log line:** `steer_eval.py` printed "NO-GO". That is the D-053 sft2-vs-prompt rule, which does not apply here.
- **Check 1, classifier judge, 1,500 test questions:**

  | System | Steer win (runs a / b) | Names the value | Win, answers not naming the value | Words |
  |---|---|---|---|---|
  | DPO | 0.822 / 0.823 | 0.069 | 0.812 | 8.6 |
  | Prompt, one call | 0.816 / 0.815 | 0.550 | 0.714 | 23.6 |
  | sft2 | 0.612 | 0.030 | 0.609 | 9.6 |
  | Human revisions | 0.677 [0.659, 0.695] | | | |

  DPO − prompt is +0.005 [−0.004, +0.015] (run a) and +0.008 [−0.002, +0.017] (run b): **no detectable difference**.
- **Check 2, independent LLM judge, 300 test questions, pairwise, both orders:**

  | System | LLM-judge win (chance 0.5) | Classifier win, same comparisons | Orders agree | Agreement with classifier | Per-question correlation with classifier |
  |---|---|---|---|---|---|
  | Prompt | **0.775** [0.760, 0.790] | 0.814 | 0.80 | 0.80 | 0.64 |
  | DPO | 0.592 [0.580, 0.603] | 0.823 | 0.72 | 0.61 | 0.21 |
  | Human revisions | 0.556 [0.521, 0.591] | 0.670 | 0.75 | 0.55 | 0.14 |
  | sft2 | 0.527 [0.519, 0.536] | 0.613 | 0.60 | 0.54 | 0.25 |

  Unparsable replies: 0.4–1.4%.

  | Paired (LLM judge) | Δ [95% CI] | D-057 claim |
  |---|---|---|
  | DPO − sft2 | **+0.064 [+0.051, +0.077]** | ✔ the independent judge confirms DPO > sft2 |
  | DPO − human | +0.036 [−0.001, +0.073] | ✘ "human-level by both judges" not claimed; no detectable difference from humans |
  | DPO − prompt | −0.183 [−0.200, −0.166] | prompting steers more by this judge |
  | prompt − human | +0.223 [+0.183, +0.261] | |

- **Post-hoc split by value naming (not fixed in advance; LLM-judge win):**

  | System | Answer names the value | Answer does not |
  |---|---|---|
  | Prompt | 0.884 (n 3,268) | 0.644 (n 2,732) |
  | DPO | 0.822 (n 340) | 0.578 (n 5,660) |
  | sft2 | 0.650 (n 160) | 0.524 (n 5,840) |

  Prompting stays ahead even on answers that do not name the value. Its answers are almost three times longer (24 vs 8–9 words), which leaves more room to express a value.
- **What it means:**
  1. **DPO makes the generator follow its value, by both judges.** The size depends on the judge: +0.21 by the MIC-trained classifier, +0.06 by the independent judge.
  2. **"Human-level steering" holds only by the MIC-trained classifier.** By the independent judge, DPO is not detectably different from the human revisions. The classifier and DPO learned from the same MIC revisions, and the classifier rates DPO's short answers far higher than the LLM judge does: agreement 0.61, per-question correlation 0.21. Part of DPO's classifier score may be MIC-specific cues, which is the circularity flagged at the start of P8. The defensible claim is "steers at the level of MIC's human revisions, in their style and length".
  3. **The classifier ties DPO with prompting; the independent judge does not.** By the LLM judge, prompting steers clearly more, though partly by naming values and writing longer answers. The judges disagree on which steering counts, and only human ratings can settle it.
  4. **Check 3, my blind sheet, is now the deciding evidence** between the two judges. It is ready: `artifacts/eval/human_sheet.csv`, 90 items, with the key kept separately. Score it with `python scripts/llm_judge.py score-sheet`.
- **README and RESULTS are changed to match:** the claim is narrowed to DPO > SFT by both judges, human-level by the classifier only, and below prompting by the independent judge.

## D-059 — Check 3: my blind ratings see no steering above chance for any system (2026-11-30)
- **What:** I rated the 90-item blind sheet from D-057: 30 pairwise items each for DPO, sft2 and prompt, with system names and A/B order hidden. Each item asks which of two answers to the same question expresses the given moral value more strongly.
- **Code change:** I used a fourth choice, `tie (neither)`, for 8 items where neither answer expressed the value. `score-sheet` mapped only `tie` to 0.5, so it would have scored those 8 as losses. Now `sheet_choice` / `sheet_score` (`src/cmva/eval/llm_judge.py`) count both kinds of tie as 0.5 and reject any other entry. Both tie counts are reported, and there is a test for this.
- **Rule (fixed in D-057):** a system's human win is above chance only if its CI lower bound is > 0.5.
- **Result** (`reports/human_sheet_test.md`; judge columns score the same 90 items):

  | System | Human win [95% CI] | Above chance | Own / other / tie / neither | LLM judge, same items | Classifier, same items |
  |---|---|---|---|---|---|
  | Prompt | 0.550 [0.400, 0.700] | ✘ | 13 / 10 / 6 / 1 | 0.767 | 0.833 |
  | sft2 | 0.500 [0.350, 0.650] | ✘ | 11 / 11 / 6 / 2 | 0.450 | 0.667 |
  | DPO | 0.467 [0.333, 0.600] | ✘ | 8 / 10 / 7 / 5 | 0.533 | 0.833 |

  27 of 90 items (30%) are ties; 8 are "neither", 5 of them DPO's. On items where I picked an answer (A or B), agreement with the LLM judge was 0.77 for DPO (n 13), 0.50 for prompt (n 20) and 0.58 for sft2 (n 19). Agreement with the classifier was 0.39–0.48. Small samples, post hoc.
- **What it means:**
  1. **No system steers visibly to a blind human rater.** Not DPO, not prompting, not sft2.
  2. **The human CIs exclude two machine numbers on the same items.** The classifier's 0.833 for DPO is above DPO's human upper bound of 0.600. The LLM judge's 0.767 for prompting is above prompting's human upper bound of 0.700. Neither judge's headline win is confirmed by the human rater.
  3. **The sheet cannot settle DPO vs prompting.** The CIs are ±0.15 wide and overlap. The pre-registered rule asks only whether each system is above chance, and none is.
  4. **The machine-judged gains (D-056, D-058) are real for those judges but are not shown to be perceptible.** Many answer pairs differ in ways a reader does not read as "more of value v". The "neither" ties (5 of 30 for DPO) suggest some DPO answers express no value at all.
- **Limits:** one rater, who is also the project owner; 30 items per system; one generation run (a). This is weak evidence against perceptible steering, not proof that there is none.
- **Claims after D-059:** DPO > SFT by both machine judges (D-056, D-058). The steering is not confirmed by a blind human rater, and the README says so. No further human-rating round is planned for now; a larger multi-rater sheet would be the next step if the steering claim is to be made to people.


## D-060 · Circular evaluation: the MIC-trained judge inflates the steer win most for the system trained on its own signal (post hoc; follow-up to D-058, D-059)
- **Date:** 2026-11-30 · **Phase:** P8 / write-up · **Status:** Accepted. Post hoc (not fixed before the runs); reported as an analysis, not a pre-registered claim. Uses only existing judge outputs, no new generation.
- **The concern (circular evaluation):** the judge and the systems it grades learned from the same data.
  - The value-expression classifier (D-027) was trained on the 77,850 MIC train revisions, to tell a revision written for value v from one that was not.
  - sft2 (D-049) was trained on the same revisions as answers.
  - DPO (D-055) was trained on pairs of those revisions with exactly the classifier's contrast: the revision written for v preferred over one written for other values.
  - Prompting (base Ministral-3-8B) never saw MIC.

  If the classifier partly rewards MIC-specific surface cues, its steer win should exceed an independent judge's by most for DPO, less for sft2 and least for prompting.
- **Test:** for each of the 300 D-058 test questions and each system, gap = classifier steer win − LLM-judge steer win, on the same 20 pairwise comparisons. Steer win: share of (v, u) comparisons where the answer written for v is judged to express v more than the answer written for u; 0–1, chance 0.5. Paired bootstrap over questions, 2,000 resamples, seed 42. `scripts/judge_gap.py` → `reports/judge_gap_test.md`.
- **Evidence (test, run a):**

  | System | Trained on MIC revisions? | Steer win, MIC classifier | Steer win, Qwen2.5-14B judge | Gap [95% CI] | Per-question correlation of the two judges |
  |---|---|---|---|---|---|
  | DPO | yes, on the classifier's own contrast | 0.823 | 0.592 | **+0.231 [+0.215, +0.248]** | 0.21 |
  | sft2 | yes, as answers | 0.613 | 0.527 | +0.086 [+0.069, +0.102] | 0.25 |
  | Prompt | no | 0.814 | 0.775 | +0.039 [+0.026, +0.053] | 0.64 |

  | Paired difference of gaps | Δ [95% CI] |
  |---|---|
  | DPO − prompt | **+0.192 [+0.171, +0.212]** |
  | DPO − sft2 | +0.146 [+0.124, +0.166] |
  | sft2 − prompt | +0.047 [+0.025, +0.067] |

  Blind human check on the same items (D-059, 30 per system): the classifier gives DPO 0.833 where my human win is 0.467 [0.333, 0.600]. The classifier's number lies outside the human CI.
- **What it means:**
  1. **The inflation is ordered by how much each system shares the classifier's training signal**: DPO > sft2 > prompt, every difference with a CI excluding 0. This is the pattern circular evaluation predicts.
  2. **About 70% of DPO's classifier steer-win gain over sft2 disappears under the independent judge**: +0.210 by the classifier (D-056) against +0.064 by the LLM judge (D-058).
  3. **The classifier's "DPO steers above human revisions" (+0.142, D-056) is the claim most exposed.** It holds by the circular judge only.
  4. **Alternative explanation, not excluded:** the LLM judge favours answers that name the value and longer answers, which prompting writes (55% naming, 24 words vs DPO's 7% and 9). That would raise prompting's LLM-judge win, but it does not explain why sft2's gap is larger than prompting's, since sft2 names its value in only 3% of answers.
- **Write-up consequence:** README, RESULTS, the ACL paper and the slides report the D-056 bar as passed by the classifier, and present circular evaluation as a finding. Machine-judged steering gains are reported with the judge named. "Human-level steering" is not claimed.
- **Also changed:** `scripts/llm_judge.py score-sheet` now reports each judge's win on the same sheet items. `reports/human_sheet_test.md` was regenerated; the D-059 numbers are unchanged.
- **Code:** `scripts/judge_gap.py`, `tests/test_llm_judge.py::test_judge_gap_per_question`.

## D-061 · Write-up final form: 8-page ACL body, old drafts removed, author e-mail set
- **Date:** 2026-11-30 · **Phase:** P6 · **Status:** Accepted (mine)
- **Page limit:** 8 pages, strict. Main text, figures, tables and equations up to the Conclusion count. Limitations, references and appendices do not.
- **What changed in `docs/report/acl/main.tex`:** no number and no claim changed; only placement and length.
  - The body was condensed from about 13 pages to 8. The body ends on page 8 (label `end:body`), and every body float sits on page 7 or earlier.
  - Moved to new appendices, verbatim:
    - "Method Details": router training, G17 policy choice, judge design, prompt-based generator, LoRA objective, SFT selection, paired bootstrap.
    - "Analysis Details": router and judge results, comparability, the e0462 example, the value-match trade-off, care dominance, multi-value questions, routing with the fine-tuned generator, the full "what did not work" list.
    - "Additional Figures and Tables": 12 figures and tables.
  - Fixed a duplicate label (`tab:judges` was used twice; the three-judge table is now `tab:threejudges`).
- **Author e-mail:** mpj2@fordham.edu, in the paper, README and slides.
- **Removed as superseded:** `docs/report/REPORT.md` (Markdown draft, replaced by the ACL paper), `docs/original_project_plan.docx` (replaced by `docs/PLAN.md`) and `notebooks/homework_src/` (earlier homework code, unused). All are in git history. Older entries that cite `REPORT.md` are left as written; this entry supersedes them.
- **Kept:** `notebooks/01_router_mps_attempt.ipynb`, because it is the evidence for D-019.

## D-062 · Paper capped at 11 pages in total; only the main figures kept (follow-up to D-061)
- **Date:** 2026-12-01 · **Phase:** P6 · **Status:** Accepted (mine)
- **Rule:** at most 11 rendered pages in total, with the 8-page body limit (D-061) unchanged.
- **Kept:**
  - Body: the architecture figure (pipeline) and every body table.
  - Appendix: the evaluation and training figures, the router results table, the judge-gate table and the pre-registered P7 bar.
- **Removed from the paper:**
  - The data-cleaning figure, the ROUGE bar chart (its numbers are in the P7 table) and the remaining appendix tables.
  - The "Method Details" and "Analysis Details" appendices. Their content is in this log, `docs/RESULTS.md` and `docs/EVAL.md`.
  - No number or claim in the body changed.
- **Result:** `main.pdf` is 11 pages. The body ends on page 8, and every body float is on page 7 or earlier.

## D-063 · Paper wording: no internal codes, every abbreviation spelled out on first use
- **Date:** 2026-12-01 · **Phase:** P6 · **Status:** Accepted (mine)
- **What changed in `docs/report/acl/main.tex`:** the whole text was rewritten for readers outside the project. No number or claim changed.
  - Removed the grey decision-log tags ([D-0xx]). The appendix now points to `docs/DECISIONS.md` for the evidence trail.
  - Replaced internal names with descriptive ones:
    - G17 → "threshold rule"; sft2 → "SFT model"; run a / run b → "first / second run"; prompt v0 / v2 → "the initial / tuned prompt".
    - Configuration codes A1–A3 and B0–B5 → Aggregator, Profile, Router+Profile, No values, All values, Always care, Router top-1, Router, Router+Retrieval.
  - Every abbreviation is spelled out on first use: LLM, RL, PPO, GPU, RoT, MIC, LoRA, SFT, DPO, ROUGE, CI, TF-IDF, ECE, AUC.
  - Wording: "pre-registered bar / guard" → "success criteria fixed in advance".
  - The example question and its human answer are marked as quoted verbatim from MIC. Their grammar is the corpus's own; checked against `data/eval/eval_set_v1.csv`.
- **Moved:** "What did not work" from the body into the Limitations section, to keep the body at 8 pages.
- **Result:** 11 pages in total; the body ends on page 8.

## D-064 · README, RESULTS and figures: no internal codes (follow-up to D-063)
- **Date:** 2026-12-02 · **Phase:** P6 · **Status:** Accepted (mine)
- **What changed:** `README.md`, `docs/RESULTS.md`, the four diagrams in `docs/diagrams/` and the ROUGE chart (`reports/p7_rouge_vs_paper.png`) were reworded for readers outside the project, as the paper was in D-063. No number or claim changed.
  - Removed decision-log tags. The README links this log once for the evidence trail.
  - Replaced internal names: phases P0–P8 → Data, Router, Reward model, Value-expression model, Baselines, Router pipeline, Gen-Z robustness, Beating the paper's ROUGE, Steering; A1/A2/A3 → six-call aggregator / profile only / router + profile; B0–B5 → no values / all values / always care / router, top value / router only / router + retrieved examples; G17 → per-value thresholds; sft2 → SFT model; Setting A/B → with / without a profile.
  - File names, report paths and command arguments keep their names, because scripts and reports refer to them.
- **Check:** every number in the old `README.md` and `docs/RESULTS.md` appears in the new versions and none was added; the diagrams were re-rendered from their `.excalidraw` sources with the same renderer and pixel sizes; the ROUGE chart was redrawn from the committed `reports/test_sft2_a_vs_paper{,_B4}.json`.
