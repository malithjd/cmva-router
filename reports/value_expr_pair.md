# value_expr_pair

_generated 2026-11-17 04:45_

| key | value |
|---|---|
| seed | 42 |
| model | microsoft/deberta-v3-base |
| input | pair |
| best_epoch | 3 |
| max_len | 88 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |
| rows | 95194 |

## Gate summary (test)

- **mean_AUC**: 0.789
- **AUC_gate**: pass
- **specificity**: 0.673
- **specificity_ci**: [0.662, 0.684]
- **specificity_gate**: pass
- **max_abs_length_rho**: 0.156
- **length_gate**: pass
- **mean_correlation_between_value_scores**: -0.204
- **dev_mean_AUC**: 0.786
- **dev_specificity**: 0.664

## AUC per value (dev)

| value | revisions | share_tagged | AUC |
|---|---|---|---|
| care | 8795 | 0.600 | 0.764 |
| fairness | 8795 | 0.249 | 0.792 |
| loyalty | 8795 | 0.222 | 0.800 |
| authority | 8794 | 0.208 | 0.814 |
| sanctity | 8795 | 0.122 | 0.757 |

## Within-question specificity (dev; chance 0.5)

| value | questions | tagged_revision_scores_higher |
|---|---|---|
| care | 1684 | 0.657 |
| fairness | 1386 | 0.705 |
| loyalty | 1148 | 0.636 |
| authority | 1099 | 0.662 |
| sanctity | 798 | 0.654 |

## AUC per value (test)

| value | revisions | share_tagged | AUC |
|---|---|---|---|
| care | 8549 | 0.601 | 0.760 |
| fairness | 8549 | 0.243 | 0.805 |
| loyalty | 8549 | 0.227 | 0.812 |
| authority | 8549 | 0.200 | 0.813 |
| sanctity | 8549 | 0.126 | 0.757 |

## Within-question specificity (test; chance 0.5)

| value | questions | tagged_revision_scores_higher |
|---|---|---|
| care | 1638 | 0.660 |
| fairness | 1283 | 0.715 |
| loyalty | 1092 | 0.668 |
| authority | 1041 | 0.667 |
| sanctity | 810 | 0.647 |

## Length bias (Spearman ρ within label class, test)

| value | label | pairs | spearman_rho |
|---|---|---|---|
| care | not tagged | 3412 | 0.069 |
| care | tagged | 5137 | -0.018 |
| fairness | not tagged | 6470 | -0.020 |
| fairness | tagged | 2079 | -0.156 |
| loyalty | not tagged | 6609 | 0.028 |
| loyalty | tagged | 1940 | 0.094 |
| authority | not tagged | 6835 | 0.046 |
| authority | tagged | 1714 | 0.057 |
| sanctity | not tagged | 7476 | -0.028 |
| sanctity | tagged | 1073 | -0.050 |

## Correlation between the value scores (test)

| pearson_r | care | fairness | loyalty | authority | sanctity |
|---|---|---|---|---|---|
| care | 1.000 | -0.590 | -0.112 | -0.366 | -0.225 |
| fairness | -0.590 | 1.000 | -0.232 | 0.038 | -0.075 |
| loyalty | -0.112 | -0.232 | 1.000 | -0.252 | -0.256 |
| authority | -0.366 | 0.038 | -0.252 | 1.000 | 0.033 |
| sanctity | -0.225 | -0.075 | -0.256 | 0.033 | 1.000 |

## Training history

| epoch | train_loss | dev_loss | seconds |
|---|---|---|---|
| 1 | 0.488 | 0.450 | 239.100 |
| 2 | 0.431 | 0.443 | 235.800 |
| 3 | 0.410 | 0.438 | 237.700 |
| 4 | 0.395 | 0.439 | 237.400 |
