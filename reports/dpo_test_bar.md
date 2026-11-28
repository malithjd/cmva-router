# dpo_test_bar

_generated 2026-11-28 00:47_

| key | value |
|---|---|
| split | test |
| items | 1500 |
| judge | value_expr_answer |
| n_bootstrap | 2000 |

## Verdict (bar fixed in D-055)

- **verdict**: SUCCESS (human-level steering)
- **criteria_held_in_all_runs**: {'1': True, '2': True, '3': True, '4': True, '5': True}
- **human_win**: {'estimate': 0.6770214996942383, 'ci_low': 0.6586712302418175, 'ci_high': 0.6947093191652707, 'share_resamples_le_0': 0.0, 'excludes_0': True}

## Criteria per run (test, paired with sft2 run of the same letter)

| index | 0 | 1 |
|---|---|---|
| run | a | b |
| steer win DPO | 0.821 | 0.823 |
| steer win sft2 | 0.612 | 0.613 |
| win, unnamed (DPO) | 0.812 | 0.814 |
| identical pairs DPO | 0.058 | 0.057 |
| identical pairs sft2 | 0.381 | 0.383 |
| 1 win DPO - sft2 | +0.210 [+0.201, +0.218] | +0.210 [+0.201, +0.219] |
| 1 pass | True | True |
| 2 A3 value match DPO - sft2 | +0.147 [+0.133, +0.161] | +0.147 [+0.132, +0.161] |
| 2 pass | True | True |
| 3 A3 ROUGE-L | 0.221 [0.212, 0.229] | 0.221 [0.212, 0.229] |
| 3 pass | True | True |
| 4 names the value | 0.069 | 0.069 |
| 4 refusals | 0.001 | 0.001 |
| 4 pass | True | True |
| 5 win DPO - human | +0.142 [+0.123, +0.161] | +0.144 [+0.125, +0.164] |
| 5 pass | True | True |

## Value match per config (context, not part of the bar)

| run | config | value match DPO | value match sft2 | DPO - sft2 |
|---|---|---|---|---|
| a | A3_router_profile_g17 | 0.462 | 0.315 | +0.147 [+0.133, +0.161] |
| a | A2_profile_only | 0.462 | 0.314 | +0.148 [+0.134, +0.163] |
| a | B4_router_g17 | 0.271 | 0.263 | +0.008 [-0.006, +0.021] |
| b | A3_router_profile_g17 | 0.460 | 0.313 | +0.147 [+0.132, +0.161] |
| b | A2_profile_only | 0.460 | 0.313 | +0.148 [+0.134, +0.162] |
| b | B4_router_g17 | 0.271 | 0.264 | +0.007 [-0.006, +0.020] |
