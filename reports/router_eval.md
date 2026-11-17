# router_eval

_generated 2026-11-16 22:51_

| key | value |
|---|---|
| artifacts | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/artifacts/router |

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

![calibration](router_eval_calibration.png)
