# p3_baselines_handcheck

_generated 2026-11-17 12:49_

| key | value |
|---|---|
| sheet | artifacts/eval/p3_baselines_handcheck.csv |
| n | 30 |

## Human labels by config (share of sampled answers)

| config | human_ok | human_fits_values | human_refusal | human_degenerate |
|---|---|---|---|---|
| A1_aggregator | 0.875 | 0.875 | 0.000 | 0.000 |
| A2_profile_only | 0.875 | 0.750 | 0.000 | 0.000 |
| B1_single_all_values | 1.000 | 0.571 | 0.000 | 0.000 |
| B2_always_care | 1.000 | 0.286 | 0.000 | 0.000 |

## Do the judges agree with the human labels? (mean judge score by human label)

| human_label | judge_metric | mean_if_1 | mean_if_0 | n_1 | n_0 |
|---|---|---|---|---|---|
| human_ok | rtc_profile | 0.909 | 0.857 | 28 | 2 |
| human_fits_values | vmatch_profile | 0.382 | -0.113 | 19 | 11 |
| human_ok | vmatch_profile | 0.213 | 0.031 | 28 | 2 |

## Refusal detector check

- **refusal: regex vs human, agreement**: 1.0
