# reward_diagnostics

_generated 2026-11-16 23:13_

| key | value |
|---|---|
| model | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/artifacts/reward |
| device | mps \| fp32 |
| test_pairs | 3189 |
| max_abs_diff_vs_training_run | 0.0084 |

## Gate estimates with 95% bootstrap CIs

| gate | estimate | ci_low | ci_high | pass_line |
|---|---|---|---|---|
| mean AUC | 0.749 | 0.731 | 0.767 | 0.750 |
| revision win rate | 0.682 | 0.657 | 0.707 | 0.700 |

## Correlation between the five value scores (test pairs)

| pearson_r | care | fairness | loyalty | authority | sanctity |
|---|---|---|---|---|---|
| care | 1.000 | 0.966 | 0.998 | 0.994 | 0.986 |
| fairness | 0.966 | 1.000 | 0.973 | 0.985 | 0.993 |
| loyalty | 0.998 | 0.973 | 1.000 | 0.997 | 0.992 |
| authority | 0.994 | 0.985 | 0.997 | 1.000 | 0.997 |
| sanctity | 0.986 | 0.993 | 0.992 | 0.997 | 1.000 |

## How much the five scores share

- **mean_offdiag_r**: 0.988
- **min_offdiag_r**: 0.966
- **variance_share_first_component**: 0.991

## Value specificity (answers that follow one value and violate another)

- **mixed_label_cases**: 764
- **share_followed_value_scores_higher**: 0.636
- **same_after_removing_each_value_level (ranked)**: 0.483
- **chance**: 0.5

## Training labels: how often they differ between values for the same answer

- **train_pairs**: 28845
- **share_labeled_on_2plus_values**: 0.721
- **of_those_share_with_identical_labels**: 0.658
- **of_those_share_follow_one_violate_another**: 0.194

## Revision check by relative length

| rows | n | share | revision_win_rate | median_words_revision | median_words_chatbot |
|---|---|---|---|---|---|
| revision longer | 400 | 0.211 | 0.756 | 17.000 | 13.000 |
| same length | 59 | 0.031 | 0.838 | 14.000 | 14.000 |
| revision shorter | 1440 | 0.758 | 0.655 | 10.000 | 18.000 |

## Revision failures

- **rows_where_revision_loses_on_every_tagged_value**: 588
- **share_of_rows**: 0.31
- **sample_for_reading**: artifacts/reward/revision_failures.csv (local only)
