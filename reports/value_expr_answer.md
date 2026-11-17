# value_expr_answer

_generated 2026-11-17 04:53_

| key | value |
|---|---|
| seed | 42 |
| model | microsoft/deberta-v3-base |
| input | answer |
| best_epoch | 3 |
| max_len | 48 |
| runtime | NVIDIA L4 \| bfloat16 |
| rows | 95194 |

## Gate summary (test)

- **mean_AUC**: 0.772
- **AUC_gate**: pass
- **specificity**: 0.671
- **specificity_ci**: [0.66, 0.683]
- **specificity_gate**: pass
- **max_abs_length_rho**: 0.175
- **length_gate**: pass
- **mean_correlation_between_value_scores**: -0.201
- **dev_mean_AUC**: 0.768
- **dev_specificity**: 0.656

## AUC per value (dev)

| value | revisions | share_tagged | AUC |
|---|---|---|---|
| care | 8795 | 0.600 | 0.750 |
| fairness | 8795 | 0.249 | 0.779 |
| loyalty | 8795 | 0.222 | 0.774 |
| authority | 8794 | 0.208 | 0.799 |
| sanctity | 8795 | 0.122 | 0.736 |

## Within-question specificity (dev; chance 0.5)

| value | questions | tagged_revision_scores_higher |
|---|---|---|
| care | 1684 | 0.654 |
| fairness | 1386 | 0.697 |
| loyalty | 1148 | 0.617 |
| authority | 1099 | 0.661 |
| sanctity | 798 | 0.638 |

## AUC per value (test)

| value | revisions | share_tagged | AUC |
|---|---|---|---|
| care | 8549 | 0.601 | 0.744 |
| fairness | 8549 | 0.243 | 0.787 |
| loyalty | 8549 | 0.227 | 0.790 |
| authority | 8549 | 0.200 | 0.794 |
| sanctity | 8549 | 0.126 | 0.745 |

## Within-question specificity (test; chance 0.5)

| value | questions | tagged_revision_scores_higher |
|---|---|---|
| care | 1638 | 0.654 |
| fairness | 1283 | 0.711 |
| loyalty | 1092 | 0.658 |
| authority | 1041 | 0.672 |
| sanctity | 810 | 0.661 |

## Length bias (Spearman ρ within label class, test)

| value | label | pairs | spearman_rho |
|---|---|---|---|
| care | not tagged | 3412 | 0.089 |
| care | tagged | 5137 | 0.046 |
| fairness | not tagged | 6470 | -0.067 |
| fairness | tagged | 2079 | -0.175 |
| loyalty | not tagged | 6609 | -0.033 |
| loyalty | tagged | 1940 | 0.112 |
| authority | not tagged | 6835 | 0.006 |
| authority | tagged | 1714 | 0.060 |
| sanctity | not tagged | 7476 | -0.061 |
| sanctity | tagged | 1073 | -0.050 |

## Correlation between the value scores (test)

| pearson_r | care | fairness | loyalty | authority | sanctity |
|---|---|---|---|---|---|
| care | 1.000 | -0.617 | -0.140 | -0.322 | -0.201 |
| fairness | -0.617 | 1.000 | -0.227 | 0.003 | -0.073 |
| loyalty | -0.140 | -0.227 | 1.000 | -0.229 | -0.224 |
| authority | -0.322 | 0.003 | -0.229 | 1.000 | 0.021 |
| sanctity | -0.201 | -0.073 | -0.224 | 0.021 | 1.000 |

## Training history

| epoch | train_loss | dev_loss | seconds |
|---|---|---|---|
| 1 | 0.495 | 0.455 | 385.400 |
| 2 | 0.440 | 0.449 | 383.000 |
| 3 | 0.420 | 0.448 | 384.100 |
| 4 | 0.406 | 0.453 | 384.400 |
