# router_baselines_reproduction

_generated 2026-11-16 19:26_

| key | value |
|---|---|
| seed | 42 |
| data_csv | data/processed/MIC_dataset_processed.csv |
| questions | 35035 |

## Classification (thresholds tuned on dev)

| model | split | macro_F1 | F1_care | F1_fairness | F1_loyalty | F1_authority | F1_sanctity | top1_hit | brier | ECE |
|---|---|---|---|---|---|---|---|---|---|---|
| prior | dev | 0.418 | 0.803 | 0.397 | 0.351 | 0.344 | 0.196 | 0.709 | 0.091 | 0.004 |
| prior | test | 0.422 | 0.805 | 0.410 | 0.363 | 0.336 | 0.196 | 0.719 | 0.092 | 0.002 |
| tfidf_lr | dev | 0.527 | 0.806 | 0.471 | 0.532 | 0.507 | 0.319 | 0.726 | 0.076 | 0.015 |
| tfidf_lr | test | 0.529 | 0.804 | 0.469 | 0.533 | 0.496 | 0.341 | 0.747 | 0.076 | 0.012 |

## Paired bootstrap on test (95% CI)

| comparison | metric | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|
| tfidf_lr − prior | macro_F1 | 0.107 | 0.095 | 0.119 | 0.000 | True |
| tfidf_lr − prior | top1_hit | 0.029 | 0.019 | 0.038 | 0.000 | True |

## TF-IDF top words per value

| care | fairness | loyalty | authority | sanctity |
|---|---|---|---|---|
| kill | cheating | friend | police | religion |
| pain | equality | friends | government | sex |
| fight | gay | relationship | crime | porn |
| killing | racist | family | law | god |
| killed | fraud | parents | laws | religious |
| health | equal | love | legal | church |
| help | race | cheating | illegal | prostitution |
| hit | rights | your so | rule | disgusting |
| bullying | white | friendship | power | poop |
| suicide | judge | your | war | nsfw |
