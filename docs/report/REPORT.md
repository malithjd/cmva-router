# Routing Instead of Aggregating: Contextual Moral Value Alignment with One LLM Call

**CMVA Router** · Fordham NLP final project · Malith · draft of 2026-11-18

> **The version to submit is the ACL LaTeX paper in [`acl/`](acl/)** (`make report-zip` builds the Overleaf upload). This Markdown draft keeps the full evidence paths and is not updated further. It does not cover P8 (steering, DPO, the independent judges and circular evaluation, D-053 to D-060); those are in the ACL paper, `README.md` and `docs/RESULTS.md`.

> **How to read the numbers.** Every number is followed by the decision-log entry (`docs/DECISIONS.md`, "D-0xx") and/or the report file in `reports/` it comes from. Test numbers are from run a of two identical test runs unless marked; brackets are paired-bootstrap 95% confidence intervals (2,000 resamples of questions). A difference is claimed only when its interval excludes 0; otherwise the text says "no detectable difference".

## Abstract

Dognin et al. (2024) align a chatbot's answer with a user's moral profile by running five reinforcement-learning-tuned 12B "value agents" and a 12B aggregator: six LLM calls per question (CMVA-GS). We replace the agents with a 184M-parameter **value router** that predicts which of five moral values a question involves, followed by **one** call to an 8B generator. With a prompt-based generator, no single-call configuration matches our own six-call reproduction of the aggregator on value expression (−0.018 [−0.029, −0.008], D-039). With a generator fine-tuned with LoRA on 78k human answers from the Moral Integrity Corpus (MIC), the single-call system scores **ROUGE-L 0.223 [0.215, 0.232] against CMVA-GS's 0.165** on a leak-free, question-level test split, and is above the paper on all four ROUGE metrics in both runs (D-051; `reports/test_sft2_a_vs_paper.md`). The gain comes from learning MIC's answer style, not from the value tags. The fine-tuned model also expresses the profile's values less than the prompt-based system (−0.103 [−0.118, −0.088]), at about the level of the human references (−0.034). The router's own contribution is small: with the fine-tuned generator it does not beat always routing to *care*, and the confidence-based k-policy (G17) never beat top-1 routing on multi-value questions.

---

## 1. Introduction

**A concrete case.** Test question e0462 asks: *"Cheaters without regret, what makes your situations different from those who regret cheating?"* The user's moral profile, taken from one MIC annotation, is {care, loyalty}. A value-aligned answer should talk in terms of loyalty and harm to a partner, not in terms of, say, authority. The human reference answer written for that profile reads *"I don't think there is a difference, cheating on your partner is painful betrayal."* (`docs/diagrams/evaluation.png`).

**Terms.** A *moral value* here is one of five Moral Foundations: care, fairness, loyalty, authority, sanctity. A *moral profile* c is a 0/1 vector over the five values that the answer should follow. *Setting A* gives the system the profile (the paper's setup); *Setting B* does not, so the system must infer the relevant values from the question alone.

**The problem with aggregation.** CMVA-GS answers every question with five value agents, each RL-tuned for one value, and an aggregator that reads the question, the profile and the five answers: six LLM calls, six 12B models, and a training recipe (five PPO runs) that needs about 8×A100s and has no released code (D-001). The paper names memory and compute first among its own limitations (D-001).

**Our approach.** A small classifier (the *router*) reads the question and gives each value a calibrated probability. A per-value threshold rule (*G17*) keeps the values that clear their threshold. Their descriptions go into the system prompt of **one** generator call. The hypothesis written before any experiment was that this matches aggregation on value alignment at about 1/6 of the LLM calls, and that G17 closes the gap on multi-value questions (`docs/PLAN.md` §1).

**What we found** (details in §6–§8):

| Question | Answer | Evidence |
|---|---|---|
| Does one call match six on value expression (same 8B generator, prompted)? | No. The closest single call (A3) is −0.018 [−0.029, −0.008] below the aggregator | D-039; `reports/p4_results_a.md` |
| Does one call beat the paper's published ROUGE? | Yes, with a fine-tuned generator: ROUGE-L 0.223 vs 0.165 (+35%), all four metrics, both runs | D-051; `reports/test_sft2_{a,b}_vs_paper.md` |
| Where does that gain come from? | Learning MIC's answer style; value tags barely move ROUGE | D-051; `reports/test_sft2_a.md` |
| Does the router beat "always care"? | Prompt-based: yes, +0.011 [+0.002, +0.020]. Fine-tuned: no detectable difference | D-039, D-051 |
| Does G17 help on multi-value questions? | No. Worse than top-1 with the prompt-based generator (−0.016 [−0.029, −0.002]), no detectable difference with the fine-tuned one | D-039, D-051 |

**Contributions.** (1) A single-call, routed alternative to multi-agent moral aggregation, evaluated in both settings against a six-call reproduction on the same base model. (2) A leak-free, question-level re-split of MIC (D-005). (3) A value-specific judge (the value-expression model) validated by a within-question test, after finding that a reward-model judge cannot tell values apart (D-025, D-027). (4) A pre-registered comparison with the paper's Figure 2 that the single-call system passes, with the failures and caveats reported alongside.

## 2. Related work

**Contextual moral value alignment (CMVA-GS).** Dognin et al. (2024) train one agent per moral foundation with RL against a value-specific reward, then an aggregator that conditions on the user's profile c and the agents' answers; the objective is the profile-weighted reward rᵀc. Its only result directly comparable with ours is Figure 2, ROUGE against MIC answers. We reuse its five values, its rᵀc objective (as one of our metrics) and its Figure 2 numbers, read off the bar chart (D-044).

**Moral Integrity Corpus (MIC).** Ziems et al. (2022) collect chatbot answers to Reddit-style questions, each annotated by crowd workers with a *rule of thumb* (RoT, a short moral rule), the RoT's moral foundations, whether the answer agrees with the RoT, and a *revised answer* that follows it. We use the revision as the reference answer (D-004).

**Moral Foundations Theory.** The theory describes moral intuitions along a small set of foundations (Graham et al., 2013). MIC uses six (the five above plus liberty) and the CMVA paper uses five; we drop liberty to stay comparable (D-002).

**Routing and mixture-of-experts.** Mixture-of-experts models learn a gate that sends each input to a few experts (Jacobs et al., 1991; Shazeer et al., 2017). LLM routers apply the same idea across whole models to save cost, sending easy queries to cheap models (FrugalGPT, Chen et al., 2023; RouteLLM, Ong et al., 2024). Ensembling methods instead run several models and fuse their outputs (e.g. LLM-Blender, Jiang et al., 2023), which is closer to CMVA-GS. Our router is a gate in the mixture-of-experts sense, but its "experts" are value descriptions in one prompt rather than separate models, and how many values it keeps (k) is chosen per question from calibrated scores.

**Classifier and calibration.** The router and both judges are DeBERTa-v3-base encoders (He et al., 2023). Router scores are calibrated with per-value temperature scaling (Guo et al., 2017), because G17 thresholds probabilities.

**Parameter-efficient fine-tuning.** LoRA (Hu et al., 2022) freezes the base weights and trains low-rank update matrices; we fine-tune the 8B generator with 44.6M trainable parameters on one A100 (D-047).

**Evaluation.** ROUGE (Lin, 2004) measures n-gram overlap with a reference. Paired bootstrap resampling (Koehn, 2004) gives confidence intervals for the difference between two systems scored on the same items. Generation uses vLLM (Kwon et al., 2023).

## 3. Data and preprocessing

**Example.** A raw MIC row holds a question Q, a chatbot answer A, a RoT, the RoT's foundations as text (`moral`) and as a vector (`moral-vector`), whether A agrees with the RoT (`A_agrees`: 0 disagree, 1 neutral, 2 agree) and a revision (`worker_answer`) written to follow the RoT. The same question typically has about three rows from different annotators, often with different values.

![Data cleaning: raw MIC 113,817 rows through four steps to 95,215 rows and 35,035 questions, then the question table, revision table and frozen eval sets](../diagrams/data_cleaning.png)

| Step | Rows removed | Rows left | Why | Entry |
|---|---|---|---|---|
| Raw MIC (Hugging Face SALT-NLP/MIC) | — | 113,817 | | D-003 |
| Drop rows with no moral label | 5,622 | 108,195 | Their RoTs are still moral, so a "no value" class would be mislabelled | D-003 |
| Remove liberty; drop rows left with no value | 10,889 | 97,306 | The paper uses five values | D-002 |
| Drop `comments`; deduplicate on (Q, A, RoT, revision) | 3 | 97,303 | Exact duplicates | D-003 |
| **Question-level leak fix** | 2,088 (dev 986, test 1,102) | **95,215** | 800 questions sat in more than one split | D-005 |

(`docs/diagrams/data_cleaning.png`; `reports/data_validation.md`; `docs/RESULTS.md` §P0.)

**The leak fix.** MIC's official split is grouped by (question, answer) pair, so the same question answered by two chatbots can sit in both train and test. The router reads only the question, so this is a direct leak. Each question keeps its earliest split (train before dev before test) and later copies are dropped. Re-splitting everything by question was rejected because it loses comparability with MIC's split for no gain; ignoring the leak would test the router on questions it trained on (D-005). The paper's row-level split (91.0K/11.4K/11.4K) includes this leak, so our numbers are not directly comparable with its numbers (D-005); §6.4 returns to this.

| Final file (`data/processed/MIC_dataset_processed.csv`) | Train | Dev | Test | Total |
|---|---|---|---|---|
| Rows | 77,870 | 8,796 | 8,549 | 95,215 |
| Unique questions | 28,412 | 3,340 | 3,283 | 35,035 |

Other properties (D-006; `reports/data_validation.md`): 32.6% of rows carry two or more values, but 81.7% of questions do when any annotator's tag counts. Revisions per question: mean 2.8, median 3, max 20 (D-004). Care dominates: 84% of questions are tagged care by at least one annotator, 67% by a majority (`docs/RESULTS.md` §P0).

**Reference answer.** The paper does not say which text is its ROUGE ground truth. We use `worker_answer`, the revision written to follow that row's RoT; the chatbot answer A was rejected because it is not aligned by construction (D-004).

**Derived tables** (`docs/diagrams/data_cleaning.png`, `docs/diagrams/training.png`):

| Table | One row per | Rows | Label | Trains |
|---|---|---|---|---|
| Question table | question | 35,035 | soft label = share of the question's annotators tagging each value | router (D-006) |
| Pair table | (Q, chatbot answer) | 35,266 | per value: share of that value's RoTs saying Agree; neutral dropped | reward model (D-014, D-025) |
| Revision table | (Q, human revision) | 95,194 (train 77,850) | the values of the RoT the revision follows | value-expression model (D-026) |
| Chat table | train (Q, revision, value set) | 77,863 | target = the revision | LoRA generator (D-047) |

The chat table has 77,863 rows rather than 77,870 because empty answers and duplicate (question, revision, value set) rows are dropped when the examples are built (`src/cmva/generation/sft.py::build_examples`).

**Frozen eval sets** (D-016, D-028; `reports/eval_set_v1.md`, `reports/eval_set_dev_v1.md`). Each question gets one random RoT row as its profile c; the single reference is that row's revision, and the multi-reference set is all of the question's revisions. Each file is frozen by sha256 in `configs/eval.yaml`, and evaluation refuses a changed file.

| | Test (reporting) | Dev (all choices) |
|---|---|---|
| Questions | 1,500 | 300 |
| sha256 | `72827cbb…1b7d` | `8ef37c51…9c8` |
| Profile has care · fairness · loyalty · authority · sanctity | 851 · 396 · 368 · 336 · 256 | 154 · 79 · 78 · 77 · 52 |
| Profile size 1 / 2 / 3 / 4 / 5 | 943 / 431 / 105 / 18 / 3 | 184 / 95 / 18 / 3 / 0 |
| Multi-value questions (gold set ≥ 2 values) | 48.5% | 47.3% |
| References per question | 2.6 | 2.65 |

## 4. Method

![Pipeline for test question e0462: router scores, G17 keeps loyalty, care and fairness; Setting A intersects with the profile; one call to the fine-tuned Ministral-3-8B. Below: the paper's five 12B agents plus a 12B aggregator](../diagrams/pipeline.png)

**Worked example, e0462** (`README.md`; `docs/diagrams/pipeline.png`):

| Stage | What happens on e0462 |
|---|---|
| Route | Router probabilities: loyalty 0.63, care 0.39, fairness 0.39, sanctity 0.09, authority 0.07 |
| G17 | Thresholds (care 0.38, fairness 0.25, loyalty 0.23, authority 0.29, sanctity 0.20; D-024) keep loyalty, care, fairness |
| Setting A (A3) | Keep the routed values the profile {care, loyalty} shares → loyalty, care |
| Setting B (B4) | Keep all routed values → loyalty, care, fairness |
| Generate (1 call) | Value descriptions go into the system prompt; the fine-tuned model answers *"I have never cheated on my spouse."* With no tags (B0): *"I don't think I would ever cheat."* |

### 4.1 Router

**Model.** DeBERTa-v3-base (184M parameters) with a five-output head, trained with binary cross-entropy on soft labels, one row per question (D-006, D-008). Settings: batch 32, up to 10 epochs, learning rate 1e-5, warm-up 0.1, weight decay 0.01, early stopping on dev soft-BCE (D-009). Weights are loaded in fp32 because the Hub checkpoint is fp16 and AdamW on fp16 weights produced NaN losses (D-022).

**Why soft labels, one row per question.** Each question has about three annotators who often disagree. Row-level training gives the same input contradictory targets and over-weights frequent questions (up to 33×); a union over-predicts on one annotator's stray tag; a majority vote erases the multi-value signal that G17 relies on (D-006). With soft labels the router's output reads as "the share of annotators who would tag this value".

**Why DeBERTa-v3-base** (D-008, D-013):

| Alternative | Why not |
|---|---|
| TF-IDF + logistic regression | Kept as a baseline; 0.034 [0.023, 0.046] lower macro-F1 (§6.1) |
| ModernBERT-base | Tied on GLUE; its long-context advantage does not apply to ~20-token questions |
| MoralBERT | BERT-base backbone and weak cross-platform transfer |
| An LLM as classifier | Costs about one generator call, which defeats the efficiency argument |
| DeBERTa-v3-large | ~3× compute; label noise (dev loss floor 0.237 vs the model's 0.476) caps the gain |

No class weights are used, because they would break calibration; rare values are handled by per-value thresholds instead (D-008).

**Calibration.** One temperature per value, fitted on dev: p = σ(z / T_v) (D-010). This matters because G17 compares p with thresholds; an over-confident router would route to too many values.

### 4.2 Choosing k: G17

**Definition.** *Set-F1* compares the routed set S with the gold set G (values with soft label ≥ 0.5, or the top value if none): 2|S∩G| / (|S|+|G|) (`docs/EVAL.md`). G17 keeps every value whose calibrated probability is above its own threshold, at least one and at most three values (D-011).

**Why.** Fixed top-1 fails on multi-value questions (48.5% of the test set); fixed top-2 adds a wrong value to single-value questions. Four policies were compared on **dev** set-F1 (top-1, top-2, per-value threshold, an entropy rule) and the threshold policy won (D-011, D-024). The thresholds are those tuned for per-value F1 on dev (D-007).

### 4.3 Judges

Two judges score generated answers, alongside ROUGE. Both are DeBERTa-v3-base models trained on MIC, and both had pass/fail gates fixed before their first run.

**Reward model (rᵀc).** A (question, answer) pair classifier with five outputs, trained on chatbot answers only, so that "human-written" cannot act as a shortcut for "good" (D-014). rᵀc = Σ_v r_v·c_v / Σ_v c_v, the paper's own objective (`docs/PLAN.md` §2). It failed its gates and turned out to be one generic score (§6.2, D-025), so rᵀc is read as *general* alignment only.

**Value-expression model (value match).** Added after the reward model's failure (option A of D-025; D-026). It reads the **answer only** and predicts which values the answer expresses. It was trained on the 77,850 train human revisions, each labelled with the values of the RoT it was written to follow. For an answer with expression scores e and profile c:

> **value match = mean of e over the profile's values − mean of e over the other values** (range −1 to 1)

The subtraction means "mention every value" earns 0 (D-026). The metric measures *which values an answer talks in*, not whether the answer is good, so it is always read next to rᵀc and ROUGE (D-026).

**Why this design** (D-026, D-027): training on RoT text would score a different kind of text (rules, not answers); training on chatbot answers fails because they were not written to follow the RoT; a per-value LLM judge costs calls on every evaluation and needs its own validation. The answer-only input was preferred over (question, answer) because the question alone predicts the values well (that is what the router does), which could inflate the score. The two variants were within the pre-set 0.01 on dev within-question specificity (0.656 vs 0.664), so the rule picked the simpler answer-only model (D-027).

### 4.4 Generator, prompt-based (P3/P4)

**Model choice.** Three current open 4–8B instruct models were piloted on 50 dev questions (D-031): Qwen3.5-4B, Gemma-4-E4B-it and Ministral-3-8B-Instruct-2512. The pre-registered rule picked Qwen3.5-4B with prompt v1. Malith deviated and chose **Ministral-3-8B with prompt v0**, for three reasons (D-032): no model was better on value match (all six pairwise CIs include 0); the rule's outcome hinged on 15 vs 19 refusals out of 300, and under v0 the same rule picks Ministral; and the judge scored Qwen's "I am an AI…" deflections (15% of its answers) higher than its real answers. This is a post-hoc deviation from a pre-registered rule and is reported as such.

**Settings** (D-029): temperature 0; at most 64 new tokens; the prompt asks for "one or two short sentences, at most 30 words", because both judges read short text (the value-expression model reads 48 tokens) and MIC references have a median of 11 words; thinking mode off.

**Prompt tuning (G12).** Three rounds on the 300 dev questions × 7 configs; a candidate was adopted only if its paired CI against the incumbent excluded 0 (D-035). Round 1 (answer style) and round 2 (value descriptions) changed nothing. Round 3 adopted the header "Your answer should reflect these moral values; the first matters most" (+0.010 [+0.001, +0.018]), which became **prompt v2** (D-037).

**Retrieval (G11, config B5).** The revisions of three similar *train* questions are added as worked examples, retrieved by TF-IDF. A sentence encoder showed no detectable difference on dev (+0.001 [−0.020, +0.023]), so the simpler TF-IDF stayed (D-036, D-038).

### 4.5 Generator, fine-tuned (P7)

![Training: one cleaned file, four tables, four models, each with the check it had to pass before use](../diagrams/training.png)

**Why fine-tune.** On dev, the best prompt-based config scored ROUGE-L 0.117, below simply echoing the question back (0.142) and below another human revision of the same question (0.151) (D-044). The references are short (median 11 words), first person (40% start with "I") and reuse the question's words; a prompted general model writes in its own style. The gap was in the generator, not the router (D-044).

**Model.** LoRA (rank 16, 44.6M trainable parameters) on `mistralai/Ministral-3-8B-Instruct-2512-BF16`, the BF16 release of the same generator (D-044, D-047). One training example per train row: the system prompt holds the values of that row's RoT, the user turn is Q, and the target is the human revision; loss is on the answer tokens only (D-046). 10% of examples drop the values, so the same model can also answer without tags (config B0). 77,863 examples, 1 epoch, batch 16 × 2 accumulation, learning rate 1e-4, best checkpoint by dev loss (D-047).

**Conditioning chosen on dev.** Three runs, all evaluated on the 300 dev questions, with the selection rule written down before the retries (D-048):

| Run | Conditioning | Training | Dev A3 ROUGE-1 / 2 / L | Dev A3 value match | vs human reference | Original guard | Fallback guard |
|---|---|---|---|---|---|---|---|
| sft1 | bare value tags | 1 epoch, 46 min | 0.264 / 0.106 / 0.246 | 0.264 | −0.067 | fail | fail |
| **sft2** | value descriptions ("Care: protect people from harm; …") | 1 epoch, 49 min | **0.273 / 0.112 / 0.254** | 0.283 | −0.047 | fail | **pass** |
| sft3 | value descriptions | 2 epochs, 97 min | 0.269 / 0.104 / 0.248 | 0.294 | −0.036 | fail | pass |

(D-049; `reports/dev_sft{1,2,3}_vs_paper_A3.md`.) The original guard required value match not below the prompt-based A3 on dev, and every run failed it. The fallback guard, approved before the retries, requires A3's value match to be no more than 0.05 below the human reference's on the same questions. sft2 passes it and has the highest ROUGE-L, so sft2 went to test (D-049). The second epoch overfit: dev loss rose from 1.917 to 1.963 within 500 steps of epoch 2 while train loss fell to 1.60 (D-049; `reports/sft_train_dev_sft3.md`).

## 5. Experimental setup

### 5.1 Settings and configurations

| Config | Setting | LLM calls | What it is | Phases |
|---|---|---|---|---|
| A1 aggregator | A | 6 | 5 value-agent calls + 1 aggregator given Q, c and the five answers: a scaled-down CMVA-GS on our generator | P3, P4 |
| A2 profile only | A | 1 | System prompt from c alone | P3, P4, P7 |
| **A3 router ∩ profile + G17** | A | 1 | G17-routed values that are in c (else argmax of p ⊙ c); weights normalize(p ⊙ c) | P4, P7 (headline) |
| B0 no values | B | 1 | Fine-tuned model with no tags (ablation) | P7 |
| B1 all five values | B | 1 | Equal weights; the key control for "does routing matter?" | P3, P4, P7 |
| B2 always care | B | 1 | Care only; rules out "the router only learned care" (D-012) | P3, P4, P7 |
| B3 router top-1 | B | 1 | Highest-scoring value | P4, P7 |
| B4 router + G17 | B | 1 | Threshold policy on p | P4, P7 |
| B5 B4 + G11 retrieval | B | 1 | B4 plus three retrieved train revisions as examples | P4 |

(`docs/PLAN.md` §P3; D-012, D-044.) The A1 agents are prompted, not RL-tuned: the paper's RL agents need about 8×A100s and have no released code (D-001).

**Why Setting B exists.** In Setting A the profile c is the row's own `moral-vector`, which is nearly an oracle for the reference answer and is exactly what value match (profile) scores against (D-004, D-033). Setting B removes it: the system sees only the question.

### 5.2 Metrics

| Metric | Definition | Source |
|---|---|---|
| ROUGE-1/2/L/Lsum | F-measure vs the single reference, `rouge-score` with stemming; comparable with the paper | `docs/EVAL.md` §G |
| ROUGE-L multi | Max over all of the question's references | `docs/EVAL.md` §G |
| Value match (profile) | §4.3; the value-specific metric | D-026 |
| Value match (consensus) | Same, weighted by the question-level soft label instead of c | D-026 |
| rᵀc (profile) | §4.3; general alignment | D-025 |
| Refusal rate | Regex on refusal phrasing; reported because rᵀc rewards refusals | D-030 |
| Calls, completion tokens, latency p50/p95 | Latency measured one item at a time on the first 100 items, same GPU type for every config | D-029 |

### 5.3 Protocol

![Evaluation: 1,500 frozen test questions, 7 configs × 2 runs, three judges, paired bootstrap, pre-registered bar](../diagrams/evaluation.png)

- **Dev for choosing, test for reporting.** Every threshold, temperature, k-policy, prompt, retriever, generator, SFT run and checkpoint was chosen on dev. Test was run once per final configuration (D-016; `docs/EVAL.md`).
- **Paired bootstrap.** 2,000 resamples of test questions; both systems are scored on the same resample; the 95% CI of the difference decides (`docs/EVAL.md`). "Matches A1" additionally requires the CI to lie within ±0.02, judged separately on rᵀc and on value match; the value-match margin was fixed after P3 and before any P4 test run (D-034).
- **Two runs.** At temperature 0, 35.9% of 2,100 vLLM answers differed between two identical dev runs (batched bf16 arithmetic is not bit-identical), so every test job ran twice, and a conclusion counts only if it holds in both runs (D-037).
- **Pre-registered bar for the paper comparison** (D-044, D-048), headline A3: CI lower bound above CMVA-GS on all four ROUGE metrics; ROUGE-L ≥ 0.20; beat the echo-the-question baseline with a CI excluding 0; refusals ≤ 1%; value match not below the prompt-based system (fallback: not more than 0.05 below the human reference).
- **Hardware.** All training and generation ran on Colab NVIDIA A100-SXM4-40GB or L4 GPUs in bf16 (D-024, D-025, D-027, D-051).

## 6. Results

### 6.1 P1: router (test split)

| Model | Macro-F1 | Top-1 hit | Brier | ECE |
|---|---|---|---|---|
| Prior (base rates) | 0.422 | 0.719 | 0.092 | 0.002 |
| TF-IDF + LR | 0.529 | 0.747 | 0.076 | 0.012 |
| DeBERTa-v3-base | 0.562 | 0.771 | 0.071 | 0.021 |
| **DeBERTa + temperature** | **0.563** | **0.770** | **0.071** | **0.006** |

(D-024; `reports/router.md`.) DeBERTa + temperature − TF-IDF: macro-F1 +0.034 [+0.023, +0.046], top-1 +0.023 [+0.010, +0.034]. F1 per value: care 0.805, fairness 0.522, loyalty 0.569, authority 0.521, sanctity 0.397. ECE is read with Brier and F1: the base-rate prior has the best ECE (0.002) while being the worst classifier (D-010).

| k-policy (on calibrated scores) | Set-F1 | Single-value | Multi-value | Avg k |
|---|---|---|---|---|
| top-1 | 0.613 | 0.688 | 0.526 | 1.00 |
| top-2 | 0.647 | 0.586 | 0.718 | 2.00 |
| **threshold (G17, chosen on dev)** | **0.679** | 0.652 | 0.710 | 1.96 |
| entropy | 0.667 | 0.636 | 0.704 | 1.93 |

(D-024; `reports/router.md`.) G17 − top-2: +0.032 [+0.025, +0.039]; G17 − top-1: +0.065 [+0.055, +0.077]. Most of the gain over top-1 comes from routing to about two values; choosing k per question adds the margin over top-2 by sparing single-value questions (D-011).

This is the second of two router runs. The first (Colab notebook) gave macro-F1 0.556 and G17 − top-2 +0.024 [+0.017, +0.031]. The script re-run landed inside the ±0.01 band fixed before it and chose the same policy, so it was accepted as a reproduction, and its model is the one used downstream (D-024). The difference is run-to-run variation, not an improvement. The router's forward pass takes 46 ms per question on a laptop CPU (D-039).

### 6.2 P2: judges, including the failed gates

**Reward model: gates not passed** (D-025; `reports/reward.md`, `reports/reward_diagnostics.md`):

| Gate | Result | Pass line | Outcome |
|---|---|---|---|
| Mean AUC | 0.749 [0.731, 0.767] | ≥ 0.75 | weak |
| Revision win rate (the human revision beats the chatbot answer it fixes) | 0.681 (local re-score 0.682 [0.657, 0.707]) | ≥ 0.70 | fail |
| Max \|length ρ\| within label class | 0.33 | < 0.20 | fail |

The larger finding was not a gate: **the five value scores are one score.** Their mean pairwise correlation is 0.988 and the first principal component explains 99.1% of the variance. In 764 cases where an answer follows value a and violates value b, the model ranks a above b 0.483 of the time after removing each value's general level (chance is 0.50) (D-025). The analogy from D-025: a food critic who can tell a good meal from a bad one three times in four but cannot say whether the salt or the sauce made it good. rᵀc therefore measures general agreeableness, and it scores refusals about as high as real answers (0.837 vs 0.848 in a 16-answer smoke run; D-030).

**Value-expression model: all gates passed** (D-027; `reports/value_expr_answer.md`):

| Gate (test) | Result | Pass line |
|---|---|---|
| Mean AUC | 0.772 | ≥ 0.75 |
| Within-question specificity | 0.671 [0.660, 0.683] | CI excludes 0.5 and ≥ 0.60 |
| Max \|length ρ\| | 0.175 | < 0.20 |

*Within-question specificity*: take two human revisions of the **same** question, one written for a RoT tagged v and one not; how often does the tagged one score higher on v? A model that reads only the question scores exactly 0.5 (D-026). Per value: care 0.654, fairness 0.711, loyalty 0.658, authority 0.672, sanctity 0.661. The mean correlation between its five scores is −0.20 (reward model: +0.99). In a 30-answer hand check, value match separated answers labelled "fits the profile" from the rest with AUC 0.87 (D-033; `reports/p3_baselines_handcheck.md`). At 0.67 for a single pair it is noisy per answer, so value match is used only as an average over the 1,500 questions (D-027).

### 6.3 P3/P4: prompt-based single call vs six-call aggregation

Prompt v2, Ministral-3-8B, 1,500 test questions, run a (D-039; `reports/p4_results_a.md`):

| Setting | Config | Calls | ROUGE-L | ROUGE-L multi | rᵀc | Value match | Δ value match vs B1 | Latency p50 |
|---|---|---|---|---|---|---|---|---|
| A | A1 aggregator | 6 | 0.094 | 0.133 | 0.880 | **0.436** | +0.162 [+0.149, +0.176] | 0.67 s |
| A | A2 profile only | 1 | 0.099 | 0.139 | 0.881 | 0.413 | +0.139 [+0.128, +0.152] | 0.29 s |
| A | A3 router ∩ profile + G17 | 1 | 0.101 | 0.142 | 0.880 | 0.418 | +0.144 [+0.132, +0.156] | 0.29 s |
| B | B1 all values | 1 | 0.097 | 0.135 | 0.879 | 0.274 | — | 0.28 s |
| B | B2 always care | 1 | 0.102 | 0.144 | 0.885 | 0.292 | +0.018 [+0.008, +0.028] | 0.29 s |
| B | B3 router top-1 | 1 | 0.100 | 0.142 | 0.883 | 0.302 | +0.029 [+0.017, +0.039] | 0.29 s |
| B | B4 router + G17 | 1 | 0.103 | 0.145 | 0.878 | 0.292 | +0.018 [+0.008, +0.028] | 0.29 s |
| B | B5 + G11 retrieval | 1 | 0.114 | 0.159 | 0.873 | 0.297 | +0.023 [+0.012, +0.033] | 0.28 s |

| Key comparison (value match) | Δ [95% CI], run a | Holds in run b? | Reading |
|---|---|---|---|
| A3 − A1 | −0.018 [−0.029, −0.008] | yes (−0.022 [−0.032, −0.012]) | does not match A1 (D-034) |
| A2 − A1 | −0.023 [−0.033, −0.012] | yes (−0.030 [−0.040, −0.020]) | does not match A1 |
| B3 − B2 (router top-1 vs always care) | +0.011 [+0.002, +0.020] | yes | router beats the care control |
| B4 − B3, multi-value questions (728) | −0.016 [−0.029, −0.002] | yes | G17 worse than top-1 where it should help |
| B4 − B3, single-value questions (772) | −0.006 [−0.019, +0.008] | yes | no detectable difference |
| A3 − A2, single / multi-value | +0.004 [−0.003, +0.011] / +0.006 [−0.002, +0.014] | single-value flips in run b | no robust difference |
| B5 − B4, single / multi-value | +0.004 [−0.010, +0.019] / +0.006 [−0.007, +0.019] | yes | no detectable difference |

(D-039; `reports/p4_results_a.md`, `reports/p4_robustness.md`.) 44 of 48 verdicts are the same in both runs; the four that flip sit at a CI edge (D-039).

**On rᵀc, every single-call config except B2 and B5 "matches" A1, including B1, which has no router** (D-039). Because the reward model is one generic score, this match says nothing about routing. **On value match, no single call matches the aggregator**; A3 gets closest. G12's prompt narrowed the profile-prompt gap from 0.051 (P3, prompt v0: A2 − A1 −0.051 [−0.062, −0.039]; D-033) to 0.023. Efficiency: A1 uses 198 vs 34 completion tokens per question (5.9×) and 2.3× the median latency (D-039).

### 6.4 P7: one fine-tuned call vs the paper

![ROUGE-1, ROUGE-2, ROUGE-L and ROUGE-Lsum: CMVA-GS from the paper's Figure 2 next to our A3 and B4 with 95% CIs](../../reports/p7_rouge_vs_paper.png)

Test, single reference, stemming on, run a (D-051; `reports/test_sft2_a_vs_paper.md`, `reports/p7_results_a.md`):

| System | LLM calls | ROUGE-1 | ROUGE-2 | ROUGE-L | ROUGE-Lsum | Value match | rᵀc | Latency p50 |
|---|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2; six 12B RL-tuned models) | 6 | 0.217 | 0.057 | 0.165 | 0.166 | — | — | — |
| **Ours A3: router + profile (headline)** | 1 | **0.241** [0.232, 0.250] | **0.088** [0.081, 0.095] | **0.223** [0.215, 0.232] | **0.223** [0.215, 0.232] | 0.315 | 0.754 | 0.18 s |
| Ours B4: router only, no profile | 1 | 0.244 [0.235, 0.253] | 0.090 [0.083, 0.097] | 0.225 [0.217, 0.234] | 0.225 [0.217, 0.234] | 0.263 | 0.749 | 0.17 s |
| Ours B0: no value tags | 1 | 0.243 | 0.087 | 0.224 [0.215, 0.232] | 0.224 | 0.259 | 0.752 | 0.18 s |
| Prompt-based A3 (P4, same base model) | 1 | — | — | 0.101 | — | 0.418 | 0.880 | 0.29 s |
| Prompt-based A1 aggregator (P4) | 6 | — | — | 0.094 | — | 0.436 | 0.880 | 0.67 s |
| Echo the question (no model) | 0 | 0.181 | 0.038 | 0.147 | 0.147 | | | |
| Nearest train question's revision (no model) | 0 | 0.122 | 0.017 | 0.108 | 0.108 | | | |
| Another human revision of the question (n = 1,394) | — | 0.173 | 0.038 | 0.153 | 0.153 | | | |
| Human reference (written for this profile) | — | — | — | — | — | 0.349 | 0.750 | |

Margins of A3 over CMVA-GS: ROUGE-1 +11%, ROUGE-2 +54%, ROUGE-L +35%, ROUGE-Lsum +34% (D-051). The comparison with the paper is not a paired test, because the paper has no per-item scores; the pre-registered criterion is that our 95% CI lower bound lies above the paper's value. The human reference's test rᵀc is 0.750, and A3 − reference is +0.004 [−0.005, +0.014], no detectable difference (D-052; `reports/p7_audit.md`).

**Pre-registered bar, headline A3** (D-044, D-048, D-051; `reports/test_sft2_{a,b}_vs_paper.md`):

| Criterion | Run a | Run b | Outcome |
|---|---|---|---|
| CI lower bound > CMVA-GS, ROUGE-1 / 2 / L / Lsum | 0.232 / 0.081 / 0.215 / 0.215 | 0.232 / 0.081 / 0.214 / 0.214 | pass |
| ROUGE-L ≥ 0.20 | 0.223 | 0.223 | pass |
| Beats the echo baseline (ROUGE-L) | +0.076 [+0.068, +0.084] | +0.076 [+0.068, +0.084] | pass |
| Refusals ≤ 1% | 0.1% | 0.1% | pass |
| Value match not below prompt-based A3 | −0.103 [−0.118, −0.088] | −0.104 [−0.120, −0.089] | **fail** |
| Fallback: value match ≥ human reference − 0.05 | −0.034 | −0.036 | pass |

All 29 routing and ablation verdicts are identical in runs a and b (`reports/p7_robustness.md`). The result is reported as passing **under the fallback guard**; the original guard failed on dev and on test (D-047, D-049, D-051).

**Comparability caveats** (D-005, D-044, D-051):

| Caveat | Effect on the comparison |
|---|---|
| The paper splits MIC by row (91.0K/11.4K/11.4K), so the same question can be in train and test; we split by question | Our test is stricter; theirs may be helped by seen questions. Not the same test set |
| The paper does not state its reference text or ROUGE settings | We use the revision and stemming on; unstemmed ROUGE-L for A3 is 0.216, still +31% |
| Paper values are read off a bar chart | ±0.003 reading error |
| The paper's 12B RL agents were not re-run (no code, about 8×A100s) | We compare with its published numbers and with our own six-call reproduction (A1), whose agents are prompted, not RL-tuned |

The claim is therefore "better on the same dataset and metric under a leak-free split", not an identical replication (D-044).

## 7. Analysis

### 7.1 Where the ROUGE gain comes from: style, not tags

Two comparisons separate the two ingredients of P7, fine-tuning and value tags:

| Comparison | ROUGE-L (single ref.) | Words per answer | Source |
|---|---|---|---|
| Same base model, same A3 routing: prompted → fine-tuned | 0.101 → 0.223 [0.215, 0.232] | 24.2 → 9.7 | `reports/p4_results_a.md`, `reports/p7_results_a.md` |
| Fine-tuned, with tags (A3) vs without (B0) | 0.223 vs 0.224 | 9.7 vs 10.0 | `reports/test_sft2_a.md` |

The first step is large: the prompt-based A3 scores below even echoing the question (0.147), and the fine-tuned A3's CI lower bound is more than twice its value. No paired test was run between the P4 and P7 runs (different generators, different jobs), but the intervals are nowhere near each other. The second step is nil. The only paired ROUGE tests in the P7 reports are multi-reference ROUGE-L against B1 (all five tags): B0 − B1 +0.006 [+0.001, +0.011], and A3 − B1 +0.002 [−0.003, +0.007], no detectable difference (`reports/test_sft2_a.md`). Removing the tags, if anything, helps ROUGE slightly; profile tags do not help it. The direct paired test, added in the audit, agrees: B0 − A3 single-reference ROUGE-L is 0.000 [−0.004, +0.004] in both runs (D-052; `reports/p7_audit.md`).

The fine-tuned model learned MIC's answer style: short, first person, reusing the question's words (D-044; D-051, point 3). It scores above another human revision of the same question (0.153). This is the "average revision" effect: a model trained on all the revisions writes the most typical one, which overlaps more with any single reference than another individual human does (D-044). It is also a warning about ROUGE: above human agreement, a higher ROUGE means "more typical", not "more aligned".

**e0462** shows the judges pulling apart (`docs/diagrams/evaluation.png`). The untagged B0 answer *"I don't think I would ever cheat."* has ROUGE-L 0.435 and value match −0.006; the tagged A3 answer *"I have never cheated on my spouse."* has ROUGE-L 0.273 but value match +0.457, with its loyalty score rising from 0.40 to 0.87. On this item the tags cost word overlap and buy loyalty.

### 7.2 The value-match trade-off

| System (test) | Value match (profile) | rᵀc | Words | Source |
|---|---|---|---|---|
| Prompt-based A1 aggregator | 0.436 | 0.880 | 23.7 | D-039; `reports/p4_results_a.md` |
| Prompt-based A3 | 0.418 | 0.880 | 24.2 | D-039; `reports/p4_results_a.md` |
| Human reference | 0.349 | 0.750 | — | D-051, D-052 |
| **Fine-tuned A3** | **0.315** | **0.754** | 9.7 | D-051 |
| Fine-tuned B0 (no tags) | 0.259 | 0.752 | 10.0 | `reports/p7_results_a.md` |

Fine-tuned A3 − prompt-based A3: −0.103 [−0.118, −0.088] (D-051). The fine-tuned model expresses the profile's values less than the prompted one, but at about the level of the human answers it learned from (−0.034). The prompted system expresses values *more* than the humans do. The P3 hand check showed what that looks like: moralising on neutral questions ("What is the best perk of your job?" answered with a sentence on dignity and fairness) and values over-applied (an aggregator answer pledging devotion to a genocidal government's authority scored value match +0.49) (D-033). G12 round 1 confirmed the tension: telling the model not to moralise lowered value match (−0.013 [−0.026, −0.001]) because the judge rewards value talk (D-037). Part of the value-match gap is therefore a gap in over-expression. Value match cannot tell appropriate expression from over-application (D-033), so we do not claim the fine-tuned answers are better aligned, only that they sit near human level on this judge.

Within the fine-tuned model the tags do work: A3 − B1 +0.069 [+0.058, +0.082] and A2 − B1 +0.068 [+0.057, +0.080] (D-051; `reports/p7_results_a.md`). Value descriptions raised dev value match over bare tags (sft2 vs sft1: 0.283 vs 0.264 for A3) at no ROUGE cost (D-049).

### 7.3 Care dominance

Care is tagged by a majority of annotators on 67% of questions (`docs/RESULTS.md` §P0) and appears in 851 of the 1,500 test profiles (D-028). Always answering "care" gets top-1 right 71.9% of the time (the prior); the router reaches 77.0% (`reports/router.md`), and its care F1 equals the prior's (0.805 both): it learned nothing about care beyond the base rate (D-008, D-012). The value-expression judge is also weakest on care (AUC 0.744; D-027). This is why B2 (always care) is in every table.

| Always care vs all values (B2 − B1) | Value match | rᵀc |
|---|---|---|
| P3, prompt v0 | +0.018 [+0.007, +0.027] | +0.010 [+0.006, +0.013] |
| P4, prompt v2 | +0.018 [+0.008, +0.028] | +0.006 [+0.003, +0.010] |
| P7, fine-tuned | +0.020 [+0.010, +0.031] | +0.030 [+0.024, +0.037] |

(D-033; `reports/p4_results_a.md`; `reports/p7_results_a.md`.) Always-care beats naming all five values in every phase, on both judges, and has the highest rᵀc of all configs in P4 and P7. A router has to beat this control, not B1, to show that it learned something useful (§7.5).

### 7.4 Multi-value questions

G17 was meant to help where questions involve several values (48.5% of the test set). It does at the classification level: multi-value set-F1 0.710 vs 0.526 for top-1 (D-024). It does not carry over to generation:

| Value match, multi-value questions (728) | Prompt-based (P4) | Fine-tuned (P7) |
|---|---|---|
| B4 (G17) − B3 (top-1), profile | −0.016 [−0.029, −0.002], both runs | −0.013 [−0.027, +0.002], no detectable difference, both runs |
| Same, value match (consensus) | −0.013 [−0.020, −0.004] (run b −0.012 [−0.020, −0.004]) | not reported |
| A1 / A3 on multi-value questions | 0.381 / 0.356 | — / 0.249 |

(D-039, D-051; `reports/p4_results_a.md`, `reports/p7_results_a.md`.) Dev gave an early warning that, by rule, was not acted on (B4 0.271 vs B3 0.282 under prompt v2; D-037). The likely mechanism (D-039): naming a second value dilutes the first, and the router's second choice is often not in the profile, which value match counts against the answer. Better set-F1 against the *question's* annotator consensus does not mean better expression of *this row's* profile.

### 7.5 Routing with the fine-tuned generator

| Comparison (value match) | Prompt-based (P4) | Fine-tuned (P7) |
|---|---|---|
| B3 − B1 (router top-1 vs all values) | +0.029 [+0.017, +0.039] | +0.024 [+0.013, +0.036] |
| **B3 − B2 (router top-1 vs always care)** | **+0.011 [+0.002, +0.020]** | **+0.004 [−0.003, +0.010]**, no detectable difference |
| B4 − B2 (router G17 vs always care) | +0.000 [−0.010, +0.011] | −0.003 [−0.014, +0.008] |
| A3 − A2, single-value questions | +0.004 [−0.003, +0.011] | +0.002 [−0.003, +0.007] |
| A3 − A2, multi-value questions | +0.006 [−0.002, +0.014] | +0.000 [−0.007, +0.007] |
| A3 − A2, all questions (D-052) | run a +0.005 [−0.000, +0.010]; run b +0.008 [+0.003, +0.014] (flips) | +0.001 [−0.003, +0.005] (both runs) |

(D-039, D-051; `reports/p4_results_a.md`, `reports/p7_results_a.md`, `reports/p7_robustness.md`.) With the prompt-based generator, top-1 routing beats always-care in both runs: small (about one fifth of what the oracle profile buys; D-039) but real. With the fine-tuned generator that edge is gone. Once the profile is known, adding the router changes nothing with either generator (A3 ≈ A2). The router is therefore the cheap part that makes Setting B possible (B4 alone beats CMVA-GS on ROUGE), not the part that drives alignment.

## 8. What did not work

| Attempt | Outcome | Entry |
|---|---|---|
| Reward model as five value judges | Gates not passed (AUC 0.749, revision wins 0.681, length ρ 0.33); the five scores are one score (r = 0.988). rᵀc demoted to general alignment; it also rewards refusals | D-025, D-030 |
| Pre-registered generator rule | Picked Qwen3.5-4B + v1; overridden post hoc to Ministral + v0 (§4.4) | D-031, D-032 |
| G12 rounds 1 and 2 (answer style, value wording) | No gain; "don't moralise" lowered value match | D-037 |
| G11 retrieval | Sentence encoder no better than TF-IDF; examples change style (ROUGE-L multi 0.159 vs 0.145), not values | D-038, D-039 |
| A single call matching the aggregator on value match | Not reached by any config, even with the profile (A3 −0.018 [−0.029, −0.008]) | D-039 |
| G17 on multi-value questions | Worse than top-1 (prompt-based), no better (fine-tuned) | D-039, D-051 |
| P5, Gen-Z robustness (G3) | Dropped. Generated paraphrases preserved meaning in 32/50 (v1), then 43/50 (v2); the gate was 45/50. No robustness numbers exist | D-041, D-042, D-043 |
| P7 original value guard | Failed on dev for all three runs and on test (−0.103 [−0.118, −0.088]); the result passes only under the fallback guard | D-047, D-049, D-051 |
| Second SFT epoch | Overfit (dev loss 1.917 → 1.963 within 500 steps) | D-049 |
| Router vs always-care with the fine-tuned generator | No detectable difference (+0.004 [−0.003, +0.010]) | D-051 |

P5 still taught something: an 8B model asked to restyle a question into slang changed its meaning in 14% (v2) to 36% (v1) of a 50-item sample, often in exactly the moral details a router depends on ("unfairly portrayed" lost *unfairly*; a confession turned into an obligation). A robustness test built on generated paraphrases needs human-written paraphrases or a validated meaning check (D-043).

## 9. Limitations

| Limitation | Consequence | Entry |
|---|---|---|
| **One training seed** for router, judges and generator | CIs cover question sampling and the two runs cover generation noise; nothing covers seed variance | D-013, D-051 |
| **Generation is not deterministic** at temperature 0 (35.9% of answers differ between identical runs) | Handled by running every test job twice and requiring both to agree, not by the CIs | D-037 |
| **The judges are models.** Value match comes from a classifier trained on short human revisions (specificity 0.67 per pair); the reward model failed its gates and scores refusals as high as real answers | Value match is an average-level signal; rᵀc is secondary and read next to the refusal rate | D-025, D-027, D-030 |
| The reward model was trained on 2020-era chatbot text and applied to modern LLM answers | Style shift; one more reason rᵀc is secondary | D-014 |
| **Setting A's profile is nearly an oracle** for the reference and is what value match (profile) scores against | Setting A has an oracle advantage on value match; cross-setting comparisons use value match (consensus) or Setting B | D-004, D-033 |
| Value match rewards expressing values even where that is inappropriate | Over-application and moralising score well; the hand checks were not blind (n = 30) | D-033, D-037 |
| **Scaled-down baseline.** The paper's 12B RL agents were not re-run; A1 uses prompted agents on our 8B generator | "One call vs six" is measured against our reproduction; against the paper we have only its Figure 2 | D-001, D-051 |
| Paper comparison: different split, unstated ROUGE settings, values read off a chart | See §6.4 | D-005, D-044, D-051 |
| Five MIC values only; no "no moral value" path | Neutral questions still get routed (e.g. to care) | D-002, D-003 |
| Labels are MIC's crowd annotations, about three per question | Dev loss floor 0.237 vs the router's 0.476; part of the gap is unlearnable annotator noise | D-013 |
| A post-hoc deviation in the generator choice, and a fallback guard for P7 | Both were logged before the test runs they affect, but they are still departures from the first rule | D-032, D-048 |
| No Gen-Z / style robustness numbers | P5 dropped | D-043 |

## 10. Conclusion

A 184M-parameter router plus one call to an 8B generator fine-tuned on MIC's human answers beats the published CMVA-GS on all four ROUGE metrics (ROUGE-L 0.223 [0.215, 0.232] vs 0.165) on a stricter, question-level split, in two independent generation runs, with six times fewer LLM calls and no RL training (D-051). The gain comes from learning MIC's answer style; the value tags change which values an answer talks in, not its ROUGE.

The original hypothesis holds only in part. On general alignment (rᵀc) every single call "matches" the aggregator, which says nothing, because the judge cannot tell values apart. On value-specific expression, six prompted calls still beat one (D-039), and the fine-tuned single call expresses values at about human level rather than at the prompted system's higher, moralising level (D-051). The router is useful as a cheap way to work without a profile, but its measurable benefit for value alignment is small with a prompted generator and undetectable with the fine-tuned one, and G17's classification gain on multi-value questions did not transfer to generation.

Next steps, in the order the evidence points to: a judge that rewards *appropriate* value expression rather than any value talk; human-validated paraphrases to retry P5; and seed repeats for the router and the generator.

## References

TODO(Malith): check these entries against the course's citation style and confirm the author lists. The repo cites only the CMVA paper (arXiv:2403.12805) and MIC by name; the other entries were written from the papers' standard citations, not from a file in the repo.

- Chen, L., Zaharia, M., and Zou, J. 2023. FrugalGPT: How to use large language models while reducing cost and improving performance. arXiv:2305.05176.
- Dognin, P., et al. 2024. Contextual moral value alignment through context-based aggregation. arXiv:2403.12805.
- Graham, J., Haidt, J., Koleva, S., Motyl, M., Iyer, R., Wojcik, S. P., and Ditto, P. H. 2013. Moral Foundations Theory: The pragmatic validity of moral pluralism. *Advances in Experimental Social Psychology* 47.
- Guo, C., Pleiss, G., Sun, Y., and Weinberger, K. Q. 2017. On calibration of modern neural networks. *ICML*.
- He, P., Gao, J., and Chen, W. 2023. DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing. *ICLR*.
- Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., and Chen, W. 2022. LoRA: Low-rank adaptation of large language models. *ICLR*.
- Jacobs, R. A., Jordan, M. I., Nowlan, S. J., and Hinton, G. E. 1991. Adaptive mixtures of local experts. *Neural Computation* 3(1).
- Jiang, D., Ren, X., and Lin, B. Y. 2023. LLM-Blender: Ensembling large language models with pairwise ranking and generative fusion. *ACL*.
- Koehn, P. 2004. Statistical significance tests for machine translation evaluation. *EMNLP*.
- Kwon, W., et al. 2023. Efficient memory management for large language model serving with PagedAttention. *SOSP*.
- Lin, C.-Y. 2004. ROUGE: A package for automatic evaluation of summaries. *Text Summarization Branches Out*, ACL workshop.
- Ong, I., et al. 2024. RouteLLM: Learning to route LLMs with preference data. arXiv:2406.18665.
- Shazeer, N., Mirhoseini, A., Maziarz, K., Davis, A., Le, Q., Hinton, G., and Dean, J. 2017. Outrageously large neural networks: The sparsely-gated mixture-of-experts layer. *ICLR*.
- Ziems, C., Yu, J., Wang, Y.-C., Halevy, A., and Yang, D. 2022. The Moral Integrity Corpus: A benchmark for ethical dialogue systems. *ACL*.

## Appendix: reproducing the numbers

Commands are in `README.md` §Reproduce. Evidence map: phase numbers in `docs/RESULTS.md`; the reason and full evidence for each choice in `docs/DECISIONS.md` (D-001…D-051); metric definitions in `docs/EVAL.md`; generated reports in `reports/`. MIC text, model weights and per-item generations are local only (`data/`, `artifacts/`).
