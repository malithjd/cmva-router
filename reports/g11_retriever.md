# g11_retriever

_generated 2026-11-17 14:38_

| key | value |
|---|---|
| rule | D-036 |
| prompt_version | v2 |

## B5 per retriever (dev, 300 questions)

| version | vmatch_profile | rtc_profile | rougeL_multi | refusal | ai_deflection | over_words | words_mean | answers |
|---|---|---|---|---|---|---|---|---|
| tfidf | 0.276 | 0.862 | 0.163 | 0.000 | 0.000 | 0.040 | 21.373 | 300 |
| encoder | 0.277 | 0.867 | 0.163 | 0.000 | 0.000 | 0.033 | 21.597 | 300 |

## Encoder vs TF-IDF

| candidate | guard_refusal | guard_rouge | guard_length | vmatch_diff_estimate | vmatch_diff_ci_low | vmatch_diff_ci_high | vmatch_diff_excludes_0 | vmatch_diff_pairs |
|---|---|---|---|---|---|---|---|---|
| encoder | True | True | True | 0.001 | -0.020 | 0.023 | False | 300 |

## Decision

- **incumbent**: tfidf
- **winner**: tfidf
- **why**: best passing candidate encoder: value-match gain CI includes 0 (or is negative) -> incumbent stays

## B5 − B4 on value match, per retriever (reported, not used)

| retriever | B5 − B4 estimate | B5 − B4 ci_low | B5 − B4 ci_high | B5 − B4 excludes_0 | B5 − B4 pairs |
|---|---|---|---|---|---|
| tfidf | 0.002 | -0.019 | 0.022 | False | 300 |
| encoder | 0.003 | -0.017 | 0.023 | False | 300 |
