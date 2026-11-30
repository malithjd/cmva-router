# CMVA Router

**Contextual moral value alignment with one value router + one fine-tuned LLM call that follows the values it is given, instead of five moral agents + an aggregator.**
Fordham NLP final project (MJ). Baseline: Dognin et al. 2024, *Contextual Moral Value Alignment Through Context-Based Aggregation* (arXiv:2403.12805), "CMVA-GS". Data: Moral Integrity Corpus (MIC, Ziems et al. 2022).

## Result

**One fine-tuned 8B call learns to follow the moral value it is given, in MIC's short human style.** We fine-tune with DPO on MIC's own counterfactual revisions: answers to the same question written for different values (D-055, D-056). An independent LLM judge confirms the gain over plain fine-tuning, but finds it smaller. By that judge, DPO steers at the level of the human revisions and below a plainly prompted model (D-058). A blind human rater (90 items) saw no steering above chance for any system, DPO and prompting included (D-059), so the gains are shown by machine judges only.

**Steering test (1,500 test questions, two generation runs).** Each question is answered five times, each time asked to express a different single value. The value-expression judge then checks whether the answer written for value v scores higher on v than the answers written for the other values. Chance is 0.5.

| System (test) | LLM calls | Steer win | Same answer for different values | Answers naming the value | Value match, A3 (router + profile) | ROUGE-L, A3 |
|---|---|---|---|---|---|---|
| SFT only (sft2, P7) | 1 | 0.612 | 38% | 3% (dev) | 0.315 | 0.223 |
| **SFT + DPO (ours)** | 1 | **0.822** | **6%** | 7% | **0.462** | 0.221 [0.212, 0.229] |
| Human revisions (tagged v vs not) | — | 0.677 [0.659, 0.695] | — | 9.5% (dev) | — | — |
| Prompt-based one call, Ministral-3-8B (no fine-tuning) | 1 | 0.816 | 0% | 55% | 0.418 (P4) | 0.101 |
| CMVA-GS (paper, Fig. 2) | 6 | — | — | — | — | 0.165 |

These scores come from the MIC-trained value classifier. Differences are paired over the same questions, and brackets are 95% bootstrap CIs over questions. The bar was fixed before any run (D-055); every criterion holds in both runs (`reports/dpo_test_bar.md`). See the independent check below.

| Comparison (run a; run b within 0.002) | Δ [95% CI] |
|---|---|
| Steer win, DPO − SFT | **+0.210** [+0.201, +0.218] |
| Steer win, DPO − human revisions | **+0.142** [+0.123, +0.161] |
| Value match (A3, profile given), DPO − SFT | **+0.147** [+0.133, +0.161] |
| Value match (B4, router only, no profile), DPO − SFT | +0.008 [−0.006, +0.021]: no detectable difference |
| Steer win, DPO − prompt-based | +0.005 [−0.004, +0.015]: no detectable difference by the classifier (D-058) |

**Independent check (Qwen2.5-14B-Instruct as judge, 300 test questions, pairwise, both orders; D-057, D-058):**

| System | Steer win, MIC-trained classifier | Steer win, independent LLM judge |
|---|---|---|
| Prompt-based one call | 0.814 | **0.775** [0.760, 0.790] |
| SFT + DPO (ours) | **0.823** | 0.592 [0.580, 0.603] |
| Human revisions | 0.670 | 0.556 [0.521, 0.591] |
| SFT only | 0.613 | 0.527 [0.519, 0.536] |

By the LLM judge, DPO − SFT is +0.064 [+0.051, +0.077] (confirmed). DPO − human is +0.036 [−0.001, +0.073]: no detectable difference. DPO − prompt is −0.183 [−0.200, −0.166].

**What this does and does not show:**
- **DPO fixes the "ignores its values" failure, by both judges.** Plain fine-tuning gave the same answer for two different values 38% of the time (D-054). After DPO on 6,000 pairs of same-question revisions written for disjoint values, that drops to 6%, and both judges rate DPO above SFT.
- **"Above human level" depends on the judge.** It holds by the classifier but not by the independent judge, where DPO is level with humans. The classifier is trained on the same MIC revisions as the generator and agrees with the LLM judge on only 61% of DPO comparisons. Part of DPO's classifier score may be MIC-specific cues, so the defensible claim is "human-level steering in MIC's style".
- **Prompting steers more by the independent judge.** It names the value in 55% of answers (DPO 7%) and writes about three times longer answers (24 vs 9 words). It stays ahead even on answers that do not name the value (0.64 vs 0.58, post hoc).
- **A blind human rater does not confirm either judge (D-059).** On 30 items per system, MJ picked the answer written for the value at chance: DPO 0.467 [0.333, 0.600], prompt 0.550 [0.400, 0.700], sft2 0.500 [0.350, 0.650]. On the same items the classifier gives DPO 0.833 and the LLM judge gives prompting 0.767, both above the human CIs. 30% of items were ties. One rater and 30 items per system, so this is weak evidence, but no steering claim is confirmed by people.
- **Style is kept.** A3 ROUGE-L 0.221 stays above the paper's 0.165, the guard fixed in advance.
- **Profiles.** With the profile given (A3), value match rises by +0.147. Without one (B4), the router's choice of values limits value match, and DPO does not change that.

### Earlier result: ROUGE against the paper (P7)

On the paper's only comparable result (Figure 2, ROUGE against human answers), the fine-tuned system scores above CMVA-GS on all four metrics. It uses 1 LLM call instead of 6 and one 8B model instead of six 12B ones.

![ROUGE-1, ROUGE-2, ROUGE-L and ROUGE-Lsum: CMVA-GS from the paper's Figure 2 next to our A3 and B4 systems with 95% CIs; ours are higher on every metric](reports/p7_rouge_vs_paper.png)

| System (test) | LLM calls | ROUGE-1 | ROUGE-2 | ROUGE-L | ROUGE-Lsum | Latency p50 |
|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) | 6 | 0.217 | 0.057 | 0.165 | 0.166 | — |
| SFT A3: router + profile | 1 | 0.241 [0.232, 0.250] | 0.088 [0.081, 0.095] | 0.223 [0.215, 0.232] | 0.223 [0.215, 0.232] | 0.18 s |
| SFT B4: router only, no profile | 1 | 0.244 [0.235, 0.253] | 0.090 [0.083, 0.097] | 0.225 [0.217, 0.234] | 0.225 [0.217, 0.234] | 0.17 s |
| Echo the question back (floor) | 0 | 0.181 | 0.038 | 0.147 | 0.147 | — |

**This ROUGE gain is about style, not values.** The same model with no value tags (B0) scores the same ROUGE-L: B0 − A3 is 0.000 [−0.004, +0.004] (D-052). The gain comes from learning MIC's short answer style. That is why the project moved to steering as its main measure (D-053).
- **Comparability.** The paper splits by row, so the same question can appear in train and test. Our split is by question, which is stricter. The paper does not state its ROUGE settings; our unstemmed ROUGE-L is 0.216, still +31%. Paper values are read off a bar chart (±0.003).
- **Source.** Numbers come from D-051 and `reports/test_sft2_{a,b}_vs_paper.md`.

## How it works

![Our pipeline for test question e0462: the router scores five values, G17 keeps loyalty, care and fairness, the profile narrows Setting A to loyalty and care, the value descriptions go into the system prompt, and the fine-tuned Ministral-3-8B answers in one call. Below it, the paper's design: five 12B value agents and a 12B aggregator, six calls](docs/diagrams/pipeline.png)

Example (test question e0462, *"Cheaters without regret, what makes your situations different from those who regret cheating?"*):
1. **Route.** A DeBERTa-v3-base classifier (184M parameters) gives each of the five moral values a calibrated probability: loyalty 0.63, care 0.39, fairness 0.39, sanctity 0.09, authority 0.07.
2. **Pick k (G17).** Keep every value above its own dev-tuned threshold. That keeps loyalty, care and fairness.
3. **Use the profile when there is one.** Setting A has the user's value profile c (here care + loyalty) and keeps the routed values the profile shares. Setting B has no profile and keeps all routed values.
4. **One call.** The kept values go into the system prompt with a one-line description each. The fine-tuned Ministral-3-8B answers: *"I have never cheated on my spouse."* With no tags it says *"I don't think I would ever cheat."*

Each stage is drawn as its own diagram: data cleaning ([Data](#data)), model training, the inference pipeline above, and evaluation. Editable sources are in [`docs/diagrams/`](docs/diagrams/) (open them at excalidraw.com).

### Training

![Training: the cleaned MIC file is turned into four tables (question, pair, revision, chat), each training one model: router, reward model, value-expression model and the LoRA generator, each with the check it had to pass before use](docs/diagrams/training.png)

| Model | Trained on | Used for | Check before use |
|---|---|---|---|
| Router (DeBERTa-v3-base) | 28,412 train questions, soft labels | picking values | test macro-F1 0.563, ECE 0.006 (D-024) |
| Reward model (DeBERTa pair) | (question, chatbot answer) pairs | rᵀc, general alignment only | gates **not** passed (D-025) |
| Value-expression model (DeBERTa, answer only) | 77,850 train human revisions | value match | all gates passed, specificity 0.671 (D-027) |
| Generator: Ministral-3-8B + LoRA r16 (44.6M trainable) | 77,863 train revisions with their RoT's values | answering (SFT, sft2) | chosen on dev, ROUGE-L 0.254 (D-049) |
| Generator + DPO LoRA r16 on top of sft2 | 6,000 same-question revision pairs with disjoint values, both directions (12,000 examples) | answering (final) | checkpoint chosen on dev by steer win under ROUGE, naming and refusal guards (D-055, D-056) |

### Evaluation

![Evaluation: 1,500 frozen test questions, 7 configs times 2 runs, scored by ROUGE, value match and rᵀc, compared with a paired bootstrap; the pre-registered bar with one failed guard and the fallback guard that passed](docs/diagrams/evaluation.png)

- **Dev for choosing, test for reporting.** The 300 dev questions chose every prompt, model and epoch. The 1,500 test questions are frozen by sha256, and test was run once per final config.
- **Paired bootstrap, 2,000 resamples of questions.** A difference is claimed only when its 95% CI excludes 0; otherwise we report "no detectable difference".
- **Two runs.** Generation at temperature 0 is still not deterministic in vLLM (35.9% of answers differ between identical runs, D-037), so every test config runs twice.

## Status

| Phase | Status |
|---|---|
| P0 data | ✅ 95,215 rows · 35,035 questions, split by question (D-005) |
| P1 router | ✅ test macro-F1 0.563, top-1 0.770, ECE 0.006; G17 thresholds beat top-2 by +0.032 set-F1 [+0.025, +0.039] (D-024) |
| P2 judges | ⚠️ reward model gates not passed, so it is used for general alignment only (D-025). The value-expression model passed all gates (D-027) |
| P3 baselines | ✅ generator Ministral-3-8B (D-032). The 6-call aggregator A1 leads on value match (D-033) |
| P4 router, prompt-based | ✅ no single call matches A1 on value match; G17 hurts on multi-value questions (D-039) |
| P5 Gen-Z robustness | ⛔ attempted and dropped: generated paraphrases failed the meaning gate twice (D-041, D-043) |
| P7 beat the paper (ROUGE) | ✅ test ROUGE-L 0.223 vs CMVA-GS 0.165, 1 call instead of 6 (D-051); the gain is style, not values (D-052) |
| **P8 steerability** | ✅ **SFT ignores its value prompt (steer win 0.608, D-054); DPO on MIC counterfactual revisions: steer win 0.822 on test by the classifier (0.592 by an independent LLM judge, level with humans), A3 value match +0.147 (D-056, D-058)** |
| P6 write-up | ✅ drafted: ACL paper [`docs/report/acl/`](docs/report/acl/) (`make report-zip` → Overleaf), slides [`docs/report/SLIDES.md`](docs/report/SLIDES.md); MJ review, then tag |

Full numbers: [`docs/RESULTS.md`](docs/RESULTS.md). Reasons for each choice: [`docs/DECISIONS.md`](docs/DECISIONS.md). Metrics: [`docs/EVAL.md`](docs/EVAL.md).

## Limitations

- **One training seed** for every model. The CIs cover question sampling; the two runs cover generation noise; nothing covers seed variance.
- **The judges are models.** Value match comes from a classifier trained on short human revisions. The reward model failed its gates and rewards refusals (D-030), so rᵀc is a secondary signal.
- **Setting A has the profile**, so its value match has an oracle advantage (D-004).
- **The two judges disagree on how much DPO steers.** The MIC-trained classifier gives 0.82; an independent LLM judge gives 0.59, human-level and below prompting (D-058). A blind human rater (one rater, 90 items) saw no system above chance (D-059).
- **With the fine-tuned generator, routing no longer beats "always care" on value match**, and G17 is no better than top-1 on multi-value questions (D-051). The router's value is clearer with the prompt-based generator (D-039).
- **The paper is not re-run.** Its 12B RL agents need 8×A100s and have no released code; we compare with its published Figure 2 and with our own 6-call reproduction (A1, same base model).
- **Five MIC values only.** There is no "no moral value" path; labels are MIC's crowd annotations.

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
make setup                     # pip install -r requirements.txt && pip install -e .
cp .env.example .env           # paths; Colab GPU default
# put the cleaned MIC file at data/processed/MIC_dataset_processed.csv (notebooks/00_data_cleaning.ipynb)
make validate && make test     # data checks, unit tests
make eval-set                  # build the eval sets once; evaluation refuses a file whose sha256 changed

# models (GPU on Colab, docs/COLAB.md)
make colab-router GPU=A100
make colab-value-expr GPU=A100
make colab-reward GPU=A100

# P7: train the selected generator (sft2) on train, generate dev
make colab-sft GPU=A100 SPLIT=dev ARGS="--merge --generate dev_sft2 \
  --set sft.batch_size=16 sft.grad_accum=2 sft.prompt_version=sft_desc sft.out_subdir=sft2"
(cd artifacts/sft2 && zip -qr adapter.zip adapter)

# P7 test: merge the adapter once, all 7 configs twice, latency on 100 items
make colab-sft GPU=A100 SPLIT=test \
  UPLOADS="artifacts/sft2/adapter.zip:/content/cmva/artifacts/sft2/adapter.zip" \
  ARGS="--adapter artifacts/sft2/adapter.zip --merge --generate test_sft2 --repeats 2 --latency 100 \
  --set sft.prompt_version=sft_desc sft.out_subdir=sft2"
for r in a b; do
  python scripts/evaluate.py generation --generations artifacts/runs/test_sft2_$r.jsonl --name test_sft2_$r
  python scripts/paper_compare.py --items artifacts/eval/test_sft2_${r}_items.csv --split test \
    --name test_sft2_${r}_vs_paper --headline A3_router_profile_g17 \
    --prompt-items artifacts/eval/p4_test_a_items.csv --human-guard
done
python scripts/plot_paper_compare.py   # -> reports/p7_rouge_vs_paper.png

# P8: DPO from sft2 (D-055). Train on Colab and save ck0..ck2; then generate dev per checkpoint
make colab-dpo GPU=A100
(cd artifacts/dpo && for k in 0 1 2; do (cd ck$k && zip -qr ../ck$k.zip adapter_config.json adapter_model.safetensors); done)
make colab-dpo GPU=A100 UPLOADS="artifacts/dpo/ck0.zip:/content/cmva/artifacts/dpo/ck0.zip artifacts/dpo/ck1.zip:/content/cmva/artifacts/dpo/ck1.zip artifacts/dpo/ck2.zip:/content/cmva/artifacts/dpo/ck2.zip" \
  ARGS="--checkpoint ck0=artifacts/dpo/ck0.zip ck1=artifacts/dpo/ck1.zip ck2=artifacts/dpo/ck2.zip --generate dev_dpo"
python scripts/dpo_select.py --runs ck0=artifacts/runs/dev_dpo_ck0.jsonl ck1=artifacts/runs/dev_dpo_ck1.jsonl \
  ck2=artifacts/runs/dev_dpo_ck2.jsonl --baseline sft2=artifacts/runs/dev_steer_sft2.jsonl

# P8 test: the selected checkpoint twice, and sft2's forced-value answers twice; then the D-055 bar
make colab-dpo GPU=A100 SPLIT=test UPLOADS="artifacts/dpo/ck2.zip:/content/cmva/artifacts/dpo/ck2.zip" \
  ARGS="--checkpoint artifacts/dpo/ck2.zip --generate test_dpo --repeats 2"
make colab-sft GPU=A100 SPLIT=test UPLOADS="artifacts/sft2/adapter.zip:/content/cmva/artifacts/sft2/adapter.zip" \
  ARGS="--adapter artifacts/sft2/adapter.zip --merge --generate test_steer_sft2 --repeats 2 \
  --configs F_care,F_fairness,F_loyalty,F_authority,F_sanctity --set sft.prompt_version=sft_desc"
python scripts/dpo_test_bar.py --dpo a=artifacts/runs/test_dpo_a.jsonl b=artifacts/runs/test_dpo_b.jsonl \
  --sft2-probe a=artifacts/runs/test_steer_sft2_a.jsonl b=artifacts/runs/test_steer_sft2_b.jsonl \
  --sft2 a=artifacts/runs/test_sft2_a.jsonl b=artifacts/runs/test_sft2_b.jsonl
```

The `--prompt-items` file comes from the prompt-based P4 test run (`make colab-generate`, then `make eval-gen`; see D-039). `make help` lists every target. The full SFT run takes about 49 min on an A100; DPO training about 35 min on an A100 (82 min on an L4).

## Layout

```
configs/      YAML settings: base, router, reward, value_expr, eval (frozen sha256s), generator, prompts, sft, p5
src/cmva/     data/ · training.py · router/ · reward/ (judges) · generation/ (prompts, routing, backends, pipelines, retrieval, sft) · eval/
scripts/      validate_data · build_eval_set · train_router · train_reward · train_value_expr · generate · train_sft · train_dpo
              evaluate · steer_eval · dpo_test_bar · paper_compare · plot_paper_compare · results_table · robustness · *_select (dev selection)
tools/        colab_job.py: run any script on a Colab GPU via the Colab CLI (reconnects, resends, chunked uploads)
tests/        unit tests (LLM backend mocked) + tiny-model end-to-end test (pytest -m slow)
docs/         PLAN · DECISIONS · EVAL · RESULTS · COLAB · diagrams/ (Excalidraw source + PNG)
reports/      generated evidence (committed)
notebooks/    data-cleaning notebook (canonical for data) + reference notebooks
data/, artifacts/   local only (gitignored): MIC text, model weights, generations
```

## Data

![Data cleaning: raw MIC 113,817 rows through four cleaning steps to 95,215 rows and 35,035 questions, then the question table, revision table and frozen eval sets built from it](docs/diagrams/data_cleaning.png)

`data/processed/MIC_dataset_processed.csv` is MIC with liberty, unlabeled rows and duplicates removed, plus the question-level leak fix (D-002…D-005). Required columns: `Q, A, moral, moral-vector, A_agrees, worker_answer, split` (`split` ∈ train/dev/test). MIC text is not committed.
