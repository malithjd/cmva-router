# p7_audit

_generated 2026-11-18 19:54_

| key | value |
|---|---|
| reward_device | mps \| fp32 |

## 1. rᵀc: A3 vs the human reference, test (profile)

| run | n | mean_a | mean_b | a_minus_b | ci_low | ci_high | excludes_0 |
|---|---|---|---|---|---|---|---|
| a | 1500 | 0.754 | 0.750 | 0.004 | -0.005 | 0.014 | False |
| b | 1500 | 0.753 | 0.750 | 0.003 | -0.007 | 0.012 | False |

## 2-3. Value match over all test questions (paired)

| items | comparison | n | mean_a | mean_b | a_minus_b | ci_low | ci_high | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| test_sft2_a | A3_router_profile_g17 − A2_profile_only | 1500 | 0.315 | 0.314 | 0.001 | -0.003 | 0.005 | False |
| test_sft2_b | A3_router_profile_g17 − A2_profile_only | 1500 | 0.313 | 0.313 | 0.001 | -0.004 | 0.005 | False |
| p4_test_a | A3_router_profile_g17 − A2_profile_only | 1500 | 0.417 | 0.413 | 0.005 | -0.000 | 0.010 | False |
| p4_test_a | B5_router_g17_rag − B4_router_g17 | 1500 | 0.297 | 0.292 | 0.005 | -0.004 | 0.015 | False |
| p4_test_b | A3_router_profile_g17 − A2_profile_only | 1500 | 0.419 | 0.410 | 0.008 | 0.003 | 0.014 | True |
| p4_test_b | B5_router_g17_rag − B4_router_g17 | 1500 | 0.294 | 0.292 | 0.002 | -0.007 | 0.011 | False |

## 4. B0 (no tags) − A3, single-reference ROUGE (paired)

| run | metric | n | mean_a | mean_b | a_minus_b | ci_low | ci_high | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| a | rouge1 | 1500 | 0.243 | 0.241 | 0.001 | -0.003 | 0.006 | False |
| a | rouge2 | 1500 | 0.087 | 0.088 | -0.002 | -0.005 | 0.002 | False |
| a | rougeL | 1500 | 0.224 | 0.223 | 0.000 | -0.004 | 0.004 | False |
| a | rougeLsum | 1500 | 0.224 | 0.223 | 0.000 | -0.004 | 0.004 | False |
| b | rouge1 | 1500 | 0.242 | 0.241 | 0.001 | -0.004 | 0.006 | False |
| b | rouge2 | 1500 | 0.087 | 0.088 | -0.001 | -0.005 | 0.002 | False |
| b | rougeL | 1500 | 0.223 | 0.223 | 0.000 | -0.004 | 0.004 | False |
| b | rougeLsum | 1500 | 0.223 | 0.223 | 0.000 | -0.004 | 0.004 | False |
