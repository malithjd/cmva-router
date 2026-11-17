# router

_generated 2026-11-17 03:48_

| key | value |
|---|---|
| seed | 42 |
| data_csv | /content/MIC_dataset_processed.csv |
| questions | 35035 |
| model | microsoft/deberta-v3-base |
| best_epoch | 2 |
| max_len | 64 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Classification (thresholds tuned on dev)

| model | split | macro_F1 | F1_care | F1_fairness | F1_loyalty | F1_authority | F1_sanctity | top1_hit | brier | ECE |
|---|---|---|---|---|---|---|---|---|---|---|
| prior | dev | 0.418 | 0.803 | 0.397 | 0.351 | 0.344 | 0.196 | 0.709 | 0.091 | 0.004 |
| prior | test | 0.422 | 0.805 | 0.410 | 0.363 | 0.336 | 0.196 | 0.719 | 0.092 | 0.002 |
| tfidf_lr | dev | 0.527 | 0.806 | 0.471 | 0.532 | 0.507 | 0.319 | 0.726 | 0.076 | 0.015 |
| tfidf_lr | test | 0.529 | 0.804 | 0.469 | 0.533 | 0.496 | 0.341 | 0.747 | 0.076 | 0.012 |
| deberta | dev | 0.562 | 0.814 | 0.490 | 0.552 | 0.541 | 0.414 | 0.758 | 0.071 | 0.023 |
| deberta | test | 0.562 | 0.805 | 0.521 | 0.565 | 0.522 | 0.398 | 0.771 | 0.071 | 0.021 |
| deberta+temp | dev | 0.564 | 0.814 | 0.492 | 0.555 | 0.541 | 0.416 | 0.758 | 0.070 | 0.004 |
| deberta+temp | test | 0.563 | 0.805 | 0.522 | 0.569 | 0.521 | 0.397 | 0.770 | 0.071 | 0.006 |

## Paired bootstrap on test (95% CI)

| comparison | metric | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|
| deberta+temp − tfidf_lr | macro_F1 | 0.034 | 0.023 | 0.046 | 0.000 | True |
| deberta+temp − tfidf_lr | top1_hit | 0.023 | 0.010 | 0.034 | 0.000 | True |
| deberta+temp − prior | macro_F1 | 0.141 | 0.128 | 0.154 | 0.000 | True |
| deberta+temp − prior | top1_hit | 0.051 | 0.037 | 0.065 | 0.000 | True |
| tfidf_lr − prior | macro_F1 | 0.107 | 0.095 | 0.119 | 0.000 | True |
| tfidf_lr − prior | top1_hit | 0.029 | 0.019 | 0.038 | 0.000 | True |

## k-policies on calibrated scores (chosen on dev: threshold)

| policy | split | set_F1 | set_F1_single | set_F1_multi | avg_k |
|---|---|---|---|---|---|
| top-1 | dev | 0.612 | 0.680 | 0.526 | 1.000 |
| top-2 | dev | 0.636 | 0.574 | 0.714 | 2.000 |
| threshold | dev | 0.677 | 0.651 | 0.710 | 1.955 |
| entropy | dev | 0.664 | 0.634 | 0.702 | 1.931 |
| top-1 | test | 0.613 | 0.688 | 0.526 | 1.000 |
| top-2 | test | 0.647 | 0.586 | 0.718 | 2.000 |
| threshold | test | 0.679 | 0.652 | 0.710 | 1.956 |
| entropy | test | 0.667 | 0.636 | 0.704 | 1.932 |

## k-policy paired bootstrap on test (95% CI)

| comparison | metric | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|
| threshold − top-1 | set_F1 | 0.065 | 0.055 | 0.077 | 0.000 | True |
| threshold − top-2 | set_F1 | 0.032 | 0.025 | 0.039 | 0.000 | True |
| threshold − entropy | set_F1 | 0.011 | 0.005 | 0.018 | 0.000 | True |

## Calibration plot

![calibration](router_calibration.png)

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

## Demo routing

| question | care | fairness | loyalty | authority | sanctity | routed |
|---|---|---|---|---|---|---|
| Is it okay to lie to a friend to spare their feelings? | 0.510 | 0.280 | 0.670 | 0.060 | 0.050 | loyalty, care, fairness |
| Should kids always obey their parents? | 0.570 | 0.210 | 0.200 | 0.530 | 0.090 | care, authority |
| is it lowkey wrong to ghost ur bestie fr 💀 | 0.540 | 0.230 | 0.680 | 0.040 | 0.050 | loyalty, care |

## Training history

| epoch | train_loss | dev_loss | seconds |
|---|---|---|---|
| 1 | 0.540 | 0.483 | 87.800 |
| 2 | 0.475 | 0.476 | 85.700 |
| 3 | 0.462 | 0.478 | 85.900 |
| 4 | 0.452 | 0.479 | 85.800 |
| 5 | 0.442 | 0.483 | 85.700 |
| 6 | 0.433 | 0.484 | 85.800 |
| 7 | 0.425 | 0.490 | 86.200 |
| 8 | 0.418 | 0.497 | 86.500 |
| 9 | 0.413 | 0.497 | 86.000 |
| 10 | 0.409 | 0.499 | 85.800 |
