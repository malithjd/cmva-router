# Results

The latest accepted numbers only; history lives in `DECISIONS.md`, raw reports in `reports/`. Test split, seed 42 unless noted.

## P0 — Data

| Item | Value |
|---|---|
| Raw MIC rows | 113,817 |
| After cleaning (no-label, liberty-only and duplicate rows removed) | 97,303 |
| Questions in >1 split → rows dropped by the leak fix | 800 → dev 986 · test 1,102 |
| **Final rows** (`MIC_dataset_processed.csv`) | **95,215** (train 77,870 · dev 8,796 · test 8,549) |
| **Unique questions** (each in one split) | **35,035** (train 28,412 · dev 3,340 · test 3,283) |
| Rows with 2+ values | 32.6% |
| Questions with 2+ values (any annotator) | 81.7% |
| Revisions (`worker_answer`) per question | mean 2.8, median 3, max 20 |
| `A_agrees` (final file) | Agree 56,713 · Disagree 21,440 · Neutral 17,062 |
| Questions tagged by any annotator / by majority | care 0.84 / 0.67 · fairness 0.48 / 0.25 · loyalty 0.41 / 0.22 · authority 0.39 / 0.20 · sanctity 0.28 / 0.11 |

Checked with `scripts/validate_data.py` (`reports/data_validation.md`).

## P1 — Router

Two runs of the same configuration (DeBERTa-v3-base, 10 epochs, LR 1e-5, seed 42). **P3/P4 use the script run**: it is the one whose model and predictions exist (`artifacts/router/`).

### P1 — original notebook run (2026-11-12, Colab, fp16, best epoch 4; evidence for D-008…D-011)

| Model | Macro-F1 | Top-1 hit | Brier | ECE |
|---|---|---|---|---|
| Prior | 0.422 | 0.719 | 0.092 | 0.002 |
| TF-IDF + LR | 0.529 | 0.748 | 0.076 | 0.013 |
| DeBERTa-v3-base | 0.558 | 0.769 | 0.071 | 0.022 |
| **DeBERTa + temperature** | **0.556** | **0.769** | **0.071** | **0.012** |

| k-policy | Set-F1 | Single-value | Multi-value | Avg k |
|---|---|---|---|---|
| top-1 | 0.613 | 0.691 | 0.523 | 1.00 |
| top-2 | 0.648 | 0.586 | 0.719 | 2.00 |
| **threshold (G17, chosen on dev)** | **0.672** | 0.644 | 0.704 | 2.00 |
| entropy | 0.663 | 0.617 | 0.716 | 2.04 |

| Comparison (paired bootstrap, 2,000 resamples) | Gain | 95% CI |
|---|---|---|
| DeBERTa + temp − TF-IDF (macro-F1) | +0.027 | [+0.017, +0.039] |
| Threshold − top-2 (set-F1) | +0.024 | [+0.017, +0.031] |

Dev loss: floor 0.237 (soft-label entropy) vs model 0.476. Part of that gap is annotator-sampling noise.

The notebook's own output files are in `reports/p1_notebook/`. The scripts reproduce the prior and TF-IDF rows exactly (`reports/router_baselines_reproduction.md`, D-015).

### P1 — script run (2026-11-16, `make colab-router GPU=A100`, NVIDIA A100-SXM4-40GB, bf16, best epoch 2; D-024)

Report: `reports/router.md`. This is the router used from P3 on.

| Model | Macro-F1 | Top-1 hit | Brier | ECE |
|---|---|---|---|---|
| Prior | 0.422 | 0.719 | 0.092 | 0.002 |
| TF-IDF + LR | 0.529 | 0.747 | 0.076 | 0.012 |
| DeBERTa-v3-base | 0.562 | 0.771 | 0.071 | 0.021 |
| **DeBERTa + temperature** | **0.563** | **0.770** | **0.071** | **0.006** |

F1 per value (DeBERTa + temperature, test): care 0.805 · fairness 0.522 · loyalty 0.569 · authority 0.521 · sanctity 0.397.

| k-policy | Set-F1 | Single-value | Multi-value | Avg k |
|---|---|---|---|---|
| top-1 | 0.613 | 0.688 | 0.526 | 1.00 |
| top-2 | 0.647 | 0.586 | 0.718 | 2.00 |
| **threshold (G17, chosen on dev: 0.677)** | **0.679** | 0.652 | 0.710 | 1.96 |
| entropy | 0.667 | 0.636 | 0.704 | 1.93 |

| Comparison (paired bootstrap, 2,000 resamples) | Gain | 95% CI |
|---|---|---|
| DeBERTa + temp − TF-IDF (macro-F1) | +0.034 | [+0.023, +0.046] |
| Threshold − top-2 (set-F1) | +0.032 | [+0.025, +0.039] |
| Threshold − top-1 (set-F1) | +0.065 | [+0.055, +0.077] |

**Notebook vs script (test):** macro-F1 0.556 → 0.563 (+0.007, inside the ±0.01 band fixed before the run), top-1 0.769 → 0.770, same k-policy. The gap is run-to-run variation (precision, library versions, best epoch 4 → 2), not an improvement to claim: single seed either way.

## P2 — Reward model (DeBERTa-v3-base pair classifier, best epoch 2; NVIDIA L4, bf16; D-025)

**Gates not passed.** Reports: `reports/reward.md`, `reports/reward_diagnostics.md`.

| Gate | Result | Pass line | Outcome |
|---|---|---|---|
| Mean AUC | 0.749 [0.731, 0.767] | ≥ 0.75 | weak |
| Revision win rate | 0.681 (local re-score 0.682 [0.657, 0.707]) | ≥ 0.70 | fail |
| Max \|length ρ\| | 0.33 | < 0.20 | fail |

| Value | AUC | Revision wins | Length ρ (follows / violates) |
|---|---|---|---|
| care | 0.778 | 0.702 | +0.03 / +0.27 |
| fairness | 0.681 | 0.592 | −0.04 / +0.20 |
| loyalty | 0.806 | 0.724 | −0.02 / +0.29 |
| authority | 0.745 | 0.712 | −0.03 / +0.33 |
| sanctity | 0.736 | 0.703 | −0.02 / +0.19 |

| Is the score value-specific? | Result |
|---|---|
| Correlation between the five value scores | mean r = 0.988; first component 99.1% of variance |
| Answer follows value a, violates value b: score a > score b (764 cases) | 0.483 after removing each value's level (chance 0.50) |

The model tells agreeing answers from disagreeing ones but not which value an answer follows, so rᵀc is close to one generic score whatever the profile. What to do about it is an open decision (D-025).

## P2b — Value-expression model (DeBERTa-v3-base on human revisions, answer-only input; NVIDIA L4, bf16; D-026, D-027)

**All gates passed.** Report: `reports/value_expr_answer.md` (the unchosen variant: `reports/value_expr_pair.md`).

| Gate (test) | Result | Pass line | Outcome |
|---|---|---|---|
| Mean AUC | 0.772 | ≥ 0.75 | pass |
| Within-question specificity | 0.671 [0.660, 0.683] | CI excludes 0.5 and ≥ 0.60 | pass |
| Max \|length ρ\| | 0.175 | < 0.20 | pass |

| Value | AUC | Specificity |
|---|---|---|
| care | 0.744 | 0.654 |
| fairness | 0.787 | 0.711 |
| loyalty | 0.790 | 0.658 |
| authority | 0.794 | 0.672 |
| sanctity | 0.745 | 0.661 |

Mean correlation between the five scores: −0.20 (reward model: +0.99). This model supplies the **value match** metric; rᵀc stays the general-alignment score.

## P3 — Baselines on test (Ministral-3-8B-Instruct-2512, prompts v0; NVIDIA A100-SXM4-40GB, bf16; D-032, D-033)

Reports: `reports/p3_baselines.md` (vs B1), `reports/p3_baselines_vs_A1.md`, `reports/p3_baselines_handcheck.md`.

| Setting | Config | ROUGE-L multi | rᵀc | Value match (profile) | Value match (consensus) | Δ value match vs B1 [95% CI] | Refusals | Calls | Latency p50 |
|---|---|---|---|---|---|---|---|---|---|
| A | A1 aggregator | 0.136 | 0.877 | 0.422 | 0.338 | +0.156 [+0.143, +0.169] | 0.3% | 6 | 0.66 s |
| A | A2 profile-only | 0.139 | 0.868 | 0.371 | 0.323 | +0.105 [+0.094, +0.116] | 0.3% | 1 | 0.28 s |
| B | B1 single LLM, all values | 0.138 | 0.863 | 0.266 | 0.275 | — | 0.3% | 1 | 0.28 s |
| B | B2 always care | 0.144 | 0.873 | 0.284 | 0.296 | +0.018 [+0.007, +0.027] | 0.6% | 1 | 0.28 s |

A2 − A1: value match −0.051 [−0.062, −0.039], rᵀc −0.009 [−0.012, −0.005]. Gate passed (coverage 100%, A1 = 6 calls, hand check: no systematic failure; value match agrees with hand labels, AUC 0.87, n = 30).

## P4 — Router pipeline (prompt v2, Ministral-3-8B, NVIDIA A100-SXM4-40GB, bf16; D-037, D-039)

The required table of `docs/EVAL.md` §G. Run a of two identical test runs (`reports/p4_results_a.md`); 44 of 48 verdicts are the same in run b (`reports/p4_robustness.md`), and every statement below holds in both.

| Setting | Config | ROUGE-L | ROUGE-L multi | rᵀc | Δ rᵀc vs B1 [95% CI] | Value match | Δ value match vs B1 [95% CI] | Calls | Latency p50 |
|---|---|---|---|---|---|---|---|---|---|
| A | A1 aggregator | 0.094 | 0.133 | 0.880 | +0.001 [−0.003, +0.005] | 0.436 | +0.162 [+0.149, +0.176] | 6 | 0.67 s |
| A | A2 profile-only | 0.099 | 0.139 | 0.881 | +0.002 [−0.002, +0.005] | 0.413 | +0.139 [+0.128, +0.152] | 1 | 0.29 s |
| A | A3 router p ⊙ c + G17 | 0.101 | 0.142 | 0.880 | +0.001 [−0.002, +0.005] | 0.418 | +0.144 [+0.132, +0.156] | 1 | 0.29 s |
| B | B1 single LLM, all values | 0.097 | 0.135 | 0.879 | — | 0.274 | — | 1 | 0.28 s |
| B | B2 always care | 0.102 | 0.144 | 0.885 | +0.006 [+0.003, +0.010] | 0.292 | +0.018 [+0.008, +0.028] | 1 | 0.29 s |
| B | B3 router top-1 | 0.100 | 0.142 | 0.883 | +0.004 [+0.000, +0.008] | 0.302 | +0.029 [+0.017, +0.039] | 1 | 0.29 s |
| B | B4 router + G17 | 0.103 | 0.145 | 0.878 | −0.001 [−0.005, +0.002] | 0.292 | +0.018 [+0.008, +0.028] | 1 | 0.29 s |
| B | B5 + G11 RAG | 0.114 | 0.159 | 0.873 | −0.006 [−0.010, −0.001] | 0.297 | +0.023 [+0.012, +0.033] | 1 | 0.28 s |

| Key comparison | Value match, Δ [95% CI] | Reading |
|---|---|---|
| A3 − A1 (best single call vs aggregation) | −0.018 [−0.029, −0.008] | does not match A1 (D-034); matches on rᵀc, as does B1 with no router |
| B3 − B2 (router top-1 vs always care) | +0.011 [+0.002, +0.020] | the router beats the care-only control |
| B4 − B3 on multi-value questions (G17 vs top-1) | −0.016 [−0.029, −0.002] | G17 hurts where it was expected to help |
| A3 − A2 (router added to the profile), all questions | run a +0.005 [−0.000, +0.010]; run b +0.008 [+0.003, +0.014] | flips between runs: no robust difference (D-052) |
| B5 − B4 (G11 examples), all questions | +0.005 [−0.004, +0.015] (run b +0.002 [−0.007, +0.011]) | no detectable difference: style changes (ROUGE ↑), values don't (D-052) |

Efficiency: A1 = 6 calls, 5.9× the completion tokens and 2.3× the median latency of a single call. Router forward pass: 46 ms per question on a laptop CPU (measured separately).

## P5 — Gen-Z robustness (attempted, dropped; D-040 to D-043)

No robustness numbers: the generated Gen-Z paraphrases failed the meaning-preservation gate twice, so the analysis was not run.

| Paraphrase prompt | Kept by filters (test / train) | Hand check: meaning preserved | Gate (≥ 45/50) |
|---|---|---|---|
| v1 | 2,798 / 2,566 | 32/50 (15 questions lost, 3 content changed) | fail |
| v2 (rules + 3 hand-written examples, length ≥ 0.9×) | 2,592 / 2,312 | 43/50 (7 content changed) | fail |

Reports: `reports/p5_paraphrase.md` (v2). Finding for the limitations: LLM style-transfer changes the moral content of 14–36% of questions, so a robustness test needs human-written or validated paraphrases.

## P7 — Beating the paper's ROUGE (value-conditioned LoRA generator; NVIDIA A100-SXM4-40GB, bf16; D-044 to D-051)

![ROUGE vs the paper](../reports/p7_rouge_vs_paper.png)

| Test, single reference (run a; 95% CI) | Calls | ROUGE-1 | ROUGE-2 | ROUGE-L | ROUGE-Lsum | Value match | rᵀc |
|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) | 6 | 0.217 | 0.057 | 0.165 | 0.166 | — | — |
| **Ours A3: router + profile** | 1 | **0.241** [0.232, 0.250] | **0.088** [0.081, 0.095] | **0.223** [0.215, 0.232] | **0.223** [0.215, 0.232] | 0.315 | 0.754 |
| **Ours B4: router only, no profile** | 1 | **0.244** | **0.090** | **0.225** [0.217, 0.234] | **0.225** | 0.263 | 0.749 |
| Echo the question (no model) | — | 0.181 | 0.038 | 0.147 | 0.147 | | |
| Another human revision | — | 0.173 | 0.038 | 0.153 | 0.153 | | |
| Human reference (written for this profile; D-052) | — | — | — | — | — | 0.349 | 0.750 |

Margin over CMVA-GS (A3): ROUGE-1 +11%, ROUGE-2 +54%, ROUGE-L +35%, ROUGE-Lsum +34%; every CI lower bound is above the paper's value, and run b gives the same verdicts (29/29 identical). Pre-registered bar (ROUGE-L ≥ 0.20, CI above the paper, beat the echo baseline, refusals ≤ 1%) met; value expression is at human-reference level (−0.034), below the prompt-based system's (fallback guard, D-048).

## P8 step 1 — Steerability probe (dev, 300 questions × 5 forced values; NVIDIA A100-SXM4-40GB, bf16; D-053, D-054)

Same question, five forced single values: does the answer for v score higher on v than the answers for the other values? Report: `reports/steer_probe_dev.md`.

| System | Calls | Steer win (chance 0.5) | Top-1 (chance 0.2) | Identical answer pairs | Names the value |
|---|---|---|---|---|---|
| Prompt-based aggregator (one-hot profile) | 6 | 0.873 [0.858, 0.887] | 0.715 | 0.000 | 0.673 |
| Prompt-based, one call | 1 | 0.817 [0.802, 0.833] | 0.611 | 0.000 | 0.547 |
| **sft2 (P7 model), one call** | 1 | **0.608** [0.591, 0.623] | 0.302 | **0.377** | 0.031 |
| Human revisions (tagged v vs not) | — | 0.676 [0.636, 0.716] | | | |

sft2 − prompt-based: −0.210 [−0.232, −0.189]; sft2 − human: −0.062 [−0.107, −0.017] → **STRONG GO** for contrastive value training (D-053 rule).

## P8 step 2: DPO on MIC counterfactual revisions (test, 1,500 questions, two runs; D-055, D-056)

The checkpoint was selected on dev (ck2, step 750), and the bar was fixed before any test run. Report: `reports/dpo_test_bar.md`.

| System (one call) | Steer win (chance 0.5) | Identical answer pairs | Names the value | A3 value match | A3 ROUGE-L |
|---|---|---|---|---|---|
| sft2 (P7) | 0.612 | 0.382 | — | 0.315 | — |
| **sft2 + DPO (ck2)** | **0.821** / 0.823 (runs a / b) | **0.057** | 0.069 | **0.462** | 0.221 [0.212, 0.229] |
| Human revisions (tagged v vs not) | 0.677 [0.659, 0.695] | | | | |
| CMVA-GS (paper) ROUGE-L, for the guard | | | | | 0.165 |

Paired differences (run a; run b is the same within 0.002):

| Comparison | Δ [95% CI] |
|---|---|
| Steer win, DPO − sft2 | +0.210 [+0.201, +0.218] |
| Steer win, DPO − human | +0.142 [+0.123, +0.161] |
| A3 value match, DPO − sft2 | +0.147 [+0.133, +0.161] |
| B4 value match (router only, no profile), DPO − sft2 | +0.008 [−0.006, +0.021] (no detectable difference) |

All five D-055 criteria hold in both runs by the MIC classifier. Profile-aligned value expression improves; the router-only setting does not. **Superseded reading:** the independent judge (D-058), the blind human check (D-059) and the circular-evaluation analysis (D-060) show that "human-level steering" holds only for the MIC classifier, which shares DPO's training data, so it is not claimed.

## P8 checks: prompt-based steering on test, and an independent judge (D-057, D-058)

The prompt-based one call, scored by the classifier on 1,500 test questions, two runs:
- Steer win is 0.816 / 0.815. DPO − prompt is +0.005 [−0.004, +0.015]: no detectable difference.
- Prompting names the value in 55% of answers, DPO in 7%.

The independent LLM judge (Qwen2.5-14B-Instruct, 300 test questions, pairwise, both orders) gives these steer wins:

| System | Steer win, LLM judge |
|---|---|
| Prompt | 0.775 |
| DPO | 0.592 |
| Human revisions | 0.556 |
| sft2 | 0.527 |

| Paired (LLM judge) | Δ [95% CI] |
|---|---|
| DPO − sft2 | +0.064 [+0.051, +0.077] |
| DPO − human | +0.036 [−0.001, +0.073]: no detectable difference |
| DPO − prompt | −0.183 [−0.200, −0.166] |

The LLM judge agrees with the classifier on 61% of DPO comparisons and 80% of prompt comparisons. "Above human level" therefore holds by the MIC-trained classifier only. Reports: `reports/steer_probe_test.md`, `reports/llm_judge_test.md`.

## P8 check 3: blind human ratings (D-059)

Malith rated 90 blind pairwise items (30 per system, run a). Ties count 0.5; "tie (neither)" marks items where neither answer expresses the value.

| System | Human win [95% CI] | Own / other / tie / neither | LLM judge, same items | Classifier, same items |
|---|---|---|---|---|
| Prompt | 0.550 [0.400, 0.700] | 13 / 10 / 6 / 1 | 0.767 | 0.833 |
| sft2 | 0.500 [0.350, 0.650] | 11 / 11 / 6 / 2 | 0.450 | 0.667 |
| DPO | 0.467 [0.333, 0.600] | 8 / 10 / 7 / 5 | 0.533 | 0.833 |

No system is above chance (pre-registered rule: CI lower bound > 0.5). The classifier's DPO score and the LLM judge's prompt score on these items both lie above the human CIs. One rater, 30 items per system. Report: `reports/human_sheet_test.md`.

## P8 analysis: circular evaluation (post hoc; D-060)

The MIC classifier, sft2 and DPO all learned from the same MIC train revisions; DPO learned the classifier's own contrast (revision for v preferred over one for other values). Gap = classifier steer win − Qwen2.5-14B steer win on the same 300 test questions × 20 comparisons (steer win: 0–1, chance 0.5).

| System | Steer win, MIC classifier | Steer win, Qwen judge | Gap [95% CI] |
|---|---|---|---|
| DPO | 0.823 | 0.592 | +0.231 [+0.215, +0.248] |
| sft2 | 0.613 | 0.527 | +0.086 [+0.069, +0.102] |
| Prompt (never saw MIC) | 0.814 | 0.775 | +0.039 [+0.026, +0.053] |

Gap DPO − prompt +0.192 [+0.171, +0.212]; DPO − sft2 +0.146 [+0.124, +0.166]; sft2 − prompt +0.047 [+0.025, +0.067]. The judge inflates most for the system trained on its own signal. Report: `reports/judge_gap_test.md`.

