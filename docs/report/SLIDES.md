# CMVA Router: slide outline

About 10 slides, about 12 minutes. Every number cites its D-entry or report file (`docs/DECISIONS.md`, `reports/`). Figures are the committed PNGs; paths are relative to this file. Full write-up: [`REPORT.md`](REPORT.md).

---

## Slide 1 · One call beats six: ROUGE-L 0.223 vs the paper's 0.165

- CMVA-GS (Dognin et al. 2024): 5 RL-tuned 12B value agents + a 12B aggregator = **6 LLM calls** per question
- Ours: a 184M router + **1 call** to a LoRA-fine-tuned 8B model
- Test ROUGE-L **0.223 [0.215, 0.232] vs 0.165 (+35%)**; above the paper on ROUGE-1/2/L/Lsum, in both generation runs
- On a stricter, question-level split; the bar (ROUGE-L ≥ 0.20, CI lower bounds above the paper) was fixed before the test run

**Shows:** `../../reports/p7_rouge_vs_paper.png`, plus a one-line table: paper 6 calls / 0.165 · ours 1 call / 0.223 (D-051; `reports/test_sft2_a_vs_paper.md`).

**Speaker notes:** This is the result first: on the paper's only comparable number, one call to a fine-tuned 8B model beats six calls to 12B RL-tuned models. The rest of the talk is where that gain comes from, what the router does and does not add, and what failed on the way. The bar was written down in D-044 before test was touched.

---

## Slide 2 · The task: answer in the user's moral values

- Five Moral Foundations: care, fairness, loyalty, authority, sanctity (liberty removed to match the paper, D-002)
- Moral profile c = the values the answer should follow; **Setting A** gives c, **Setting B** does not
- Example e0462: *"Cheaters without regret, what makes your situations different from those who regret cheating?"*, profile {care, loyalty}
- Data: Moral Integrity Corpus (MIC); reference = the human revision written for that RoT (D-004)

**Shows:** the e0462 box and question/profile panel from `../diagrams/evaluation.png` (left side).

**Speaker notes:** Define the profile and the two settings with one real question. Setting A is the paper's setup; Setting B is harder and is the case a router is really for. The reference answer is the human revision MIC collected for that rule of thumb.

---

## Slide 3 · Data: a leak-free, question-level split

- 113,817 raw rows → 95,215 rows, 35,035 questions (D-002…D-005)
- **800 questions sat in more than one split** under MIC's (question, answer) split; dropped dev 986, test 1,102 rows (D-005)
- 81.7% of questions have 2+ values when any annotator counts; care tagged on 67% by majority (`docs/RESULTS.md` §P0)
- Frozen eval sets: 1,500 test, 300 dev questions, sha256-checked (D-028)

**Shows:** `../diagrams/data_cleaning.png`.

**Speaker notes:** The paper splits by row, so the same question can appear in train and test; we fixed that, which makes our test stricter and our numbers not directly comparable. Note the care skew, because it comes back on slide 8.

---

## Slide 4 · Method: route, pick k, one call

- Router: DeBERTa-v3-base, soft labels (share of annotators per value), per-value temperature scaling (D-006, D-008, D-010)
- G17: keep every value above its own dev-tuned threshold; e0462 → loyalty 0.63, care 0.39, fairness 0.39 kept (README)
- Setting A keeps routed values in the profile (A3); Setting B keeps all routed values (B4)
- Generator: Ministral-3-8B, LoRA r16 (44.6M trainable) on 77,863 MIC train revisions with their values as descriptions (D-047, D-049)

**Shows:** `../diagrams/pipeline.png`.

**Speaker notes:** Walk e0462 through the diagram: scores, thresholds, intersection with the profile, one call. Why DeBERTa and not an LLM classifier: an LLM classifier costs about a generator call and defeats the point (D-008). Why soft labels: annotators disagree, and a majority vote would erase the multi-value signal G17 needs (D-006).

---

## Slide 5 · Judges: one failed, one passed

| Judge | Key check | Outcome |
|---|---|---|
| Reward model → rᵀc | AUC 0.749, revision wins 0.681, length ρ 0.33; five scores correlate 0.988 | gates not passed; general alignment only (D-025) |
| Value-expression → value match | AUC 0.772; within-question specificity 0.671 [0.660, 0.683] | all gates passed (D-027) |

- rᵀc also scores refusals as high as real answers (D-030)
- Value match = mean expression on profile values − mean on the others; "mention everything" earns 0 (D-026)

**Shows:** the table above, and `../diagrams/training.png` (the "checked before use" column).

**Speaker notes:** The paper's own objective, rᵀc, needs a judge that tells values apart, and ours could not: its five outputs are one score. So we trained a second judge on human revisions and tested it on pairs of answers to the same question, where reading the question alone gives exactly 0.5.

---

## Slide 6 · Prompted single call vs six-call aggregation

| Config (prompted, test) | Calls | Value match | Latency p50 |
|---|---|---|---|
| A1 aggregator | 6 | 0.436 | 0.67 s |
| A3 router ∩ profile | 1 | 0.418 | 0.29 s |
| B3 router top-1 | 1 | 0.302 | 0.29 s |
| B2 always care | 1 | 0.292 | 0.29 s |

- **No single call matches A1**: A3 − A1 −0.018 [−0.029, −0.008], both runs (D-039)
- Router top-1 beats always-care: +0.011 [+0.002, +0.020] (D-039)
- On rᵀc everything "matches" A1, including the no-router control: uninformative (D-039)

**Shows:** the table above (`reports/p4_results_a.md`).

**Speaker notes:** This is the original hypothesis tested fairly, with the same 8B model in every config. Aggregation still expresses values better, and one call gets most of the way at 0.43× the latency. The router's signal is real but small.

---

## Slide 7 · Fine-tuning: the gain is style, not tags

| Test | ROUGE-L | Words | Value match |
|---|---|---|---|
| Prompted A3 | 0.101 | 24.2 | 0.418 |
| Fine-tuned A3 | 0.223 | 9.7 | 0.315 |
| Fine-tuned B0, no tags | 0.224 | 10.0 | 0.259 |
| Another human revision | 0.153 | — | — |

- Tags vs no tags: no ROUGE gain (A3 − B1 multi-ref +0.002 [−0.003, +0.007]); tags move values (A3 − B1 +0.069 [+0.058, +0.082]) (`reports/test_sft2_a.md`, D-051)
- The model writes the "average" MIC revision: short, first person, the question's words (D-044)
- e0462: B0 ROUGE-L 0.435 / value match −0.006; A3 0.273 / +0.457 (`../diagrams/evaluation.png`)

**Shows:** the table above, and the e0462 judge panel from `../diagrams/evaluation.png`.

**Speaker notes:** Be explicit that the ROUGE win is a style win: the untagged model scores the same. Above human-vs-human agreement, ROUGE rewards typicality, not alignment. The e0462 example shows the tags trading word overlap for loyalty.

---

## Slide 8 · Trade-off and care dominance

- Fine-tuned A3 expresses values less than prompted A3: −0.103 [−0.118, −0.088] → **original guard failed** (D-051)
- But at human level: −0.034 vs the human reference; the pre-set fallback guard (≥ −0.05) passed in both runs (D-048, D-051)
- Prompted answers over-express: moralising on neutral questions (D-033)
- Always-care beats all-five-values in every phase (+0.018 / +0.018 / +0.020); router care F1 = prior's 0.805 (D-008, D-033, D-039, D-051)

**Shows:** the pre-registered bar panel from `../diagrams/evaluation.png` (one FAIL, fallback pass).

**Speaker notes:** Say plainly that the first guard failed and that we pass only under a fallback that was fixed before the retries and before test. The judge rewards any value talk, so the prompted system's higher score is partly moralising. Care is the default answer the router has to beat.

---

## Slide 9 · What did not work

- Reward model gates (D-025); post-hoc generator choice (D-032)
- G17 on multi-value questions: worse than top-1 prompted (−0.016 [−0.029, −0.002]), no better fine-tuned (D-039, D-051)
- Router vs always-care with the fine-tuned model: no detectable difference (+0.004 [−0.003, +0.010]) (D-051)
- P5 Gen-Z robustness dropped: paraphrases kept meaning in 32/50, then 43/50; gate 45 (D-041, D-043)
- Second SFT epoch overfit (D-049)

**Shows:** the "What did not work" table from `REPORT.md` §8.

**Speaker notes:** G17's set-F1 gain in P1 did not transfer to generation: a second routed value dilutes the first and is often not in the profile. P5 failed at the data stage, so there are no robustness numbers; the finding is that LLM-generated slang paraphrases change moral content in 14–36% of cases.

---

## Slide 10 · Caveats, limitations, conclusion

- Paper comparison: row vs question split; ROUGE settings unstated (unstemmed 0.216, still +31%); values read off a bar chart (±0.003); its RL agents not re-run (D-005, D-044, D-051)
- One seed; nondeterministic generation covered by two runs, not CIs (D-013, D-037)
- Judges are models; Setting A's profile is near-oracle for value match (D-004, D-027, D-030)
- Conclusion: one fine-tuned call beats the published six-call system on ROUGE; the router enables profile-free use but adds little alignment

**Shows:** the comparability table from `REPORT.md` §6.4.

**Speaker notes:** Close with what the evidence supports and what it does not: a leak-free win on the paper's metric at 1/6 of the calls, from style learning. The router's measurable value is small, and the next step is a judge that rewards appropriate value expression rather than any value talk.
