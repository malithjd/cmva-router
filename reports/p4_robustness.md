# p4_robustness

_generated 2026-11-17 15:22_

| key | value |
|---|---|
| runs | a vs b |
| rule | D-037 |

## Summary

- **claims**: 48
- **same verdict in both runs**: 44
- **differ**: ['B3_router_top1: Δ rtc vs B1', 'B5_router_g17_rag: Δ rtc vs B1', 'B4_router_g17 − B1_single_all_values (multi-value)', 'A3_router_profile_g17 − A2_profile_only (single-value)']

## Every claim, both runs

| claim | run a | run b | verdict a | verdict b | robust |
|---|---|---|---|---|---|
| A1_aggregator: Δ rtc vs B1 | +0.001 [-0.003, +0.005] | +0.002 [-0.001, +0.006] | no difference | no difference | True |
| A1_aggregator: Δ value match vs B1 | +0.162 [+0.149, +0.176] | +0.168 [+0.155, +0.182] | higher | higher | True |
| A1_aggregator: Δ value match vs B2 | +0.144 [+0.129, +0.161] | +0.148 [+0.133, +0.164] | higher | higher | True |
| A2_profile_only: Δ rtc vs B1 | +0.002 [-0.002, +0.005] | +0.002 [-0.002, +0.005] | no difference | no difference | True |
| A2_profile_only: Δ value match vs B1 | +0.139 [+0.128, +0.152] | +0.138 [+0.126, +0.151] | higher | higher | True |
| A2_profile_only: Δ value match vs B2 | +0.121 [+0.109, +0.134] | +0.118 [+0.106, +0.132] | higher | higher | True |
| A3_router_profile_g17: Δ rtc vs B1 | +0.001 [-0.002, +0.005] | +0.002 [-0.002, +0.005] | no difference | no difference | True |
| A3_router_profile_g17: Δ value match vs B1 | +0.144 [+0.132, +0.156] | +0.146 [+0.135, +0.159] | higher | higher | True |
| A3_router_profile_g17: Δ value match vs B2 | +0.126 [+0.113, +0.139] | +0.126 [+0.114, +0.139] | higher | higher | True |
| B1_single_all_values: Δ rtc vs B1 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | no difference | no difference | True |
| B1_single_all_values: Δ value match vs B1 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | no difference | no difference | True |
| B1_single_all_values: Δ value match vs B2 | -0.018 [-0.028, -0.008] | -0.020 [-0.031, -0.010] | lower | lower | True |
| B2_always_care: Δ rtc vs B1 | +0.006 [+0.003, +0.010] | +0.007 [+0.004, +0.011] | higher | higher | True |
| B2_always_care: Δ value match vs B1 | +0.018 [+0.008, +0.028] | +0.020 [+0.010, +0.031] | higher | higher | True |
| B2_always_care: Δ value match vs B2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | no difference | no difference | True |
| B3_router_top1: Δ rtc vs B1 | +0.004 [+0.000, +0.008] | +0.006 [+0.002, +0.009] | no difference | higher | False |
| B3_router_top1: Δ value match vs B1 | +0.029 [+0.017, +0.039] | +0.031 [+0.019, +0.042] | higher | higher | True |
| B3_router_top1: Δ value match vs B2 | +0.011 [+0.002, +0.020] | +0.011 [+0.002, +0.020] | higher | higher | True |
| B4_router_g17: Δ rtc vs B1 | -0.001 [-0.005, +0.002] | -0.001 [-0.004, +0.003] | no difference | no difference | True |
| B4_router_g17: Δ value match vs B1 | +0.018 [+0.008, +0.028] | +0.020 [+0.010, +0.030] | higher | higher | True |
| B4_router_g17: Δ value match vs B2 | +0.000 [-0.010, +0.011] | +0.000 [-0.010, +0.010] | no difference | no difference | True |
| B5_router_g17_rag: Δ rtc vs B1 | -0.006 [-0.010, -0.001] | -0.004 [-0.009, +0.000] | lower | no difference | False |
| B5_router_g17_rag: Δ value match vs B1 | +0.023 [+0.012, +0.033] | +0.022 [+0.012, +0.032] | higher | higher | True |
| B5_router_g17_rag: Δ value match vs B2 | +0.005 [-0.006, +0.016] | +0.002 [-0.009, +0.013] | no difference | no difference | True |
| A2_profile_only − A1 on rtc_profile | +0.000 [-0.003, +0.004] | -0.001 [-0.004, +0.003] | matches A1: True | matches A1: True | True |
| A2_profile_only − A1 on vmatch_profile | -0.023 [-0.033, -0.012] | -0.030 [-0.040, -0.020] | matches A1: False | matches A1: False | True |
| A3_router_profile_g17 − A1 on rtc_profile | +0.000 [-0.003, +0.004] | -0.001 [-0.004, +0.003] | matches A1: True | matches A1: True | True |
| A3_router_profile_g17 − A1 on vmatch_profile | -0.018 [-0.029, -0.008] | -0.022 [-0.032, -0.012] | matches A1: False | matches A1: False | True |
| B1_single_all_values − A1 on rtc_profile | -0.001 [-0.005, +0.003] | -0.002 [-0.006, +0.001] | matches A1: True | matches A1: True | True |
| B1_single_all_values − A1 on vmatch_profile | -0.162 [-0.176, -0.149] | -0.168 [-0.182, -0.155] | matches A1: False | matches A1: False | True |
| B2_always_care − A1 on rtc_profile | +0.005 [+0.001, +0.009] | +0.005 [+0.001, +0.009] | matches A1: False | matches A1: False | True |
| B2_always_care − A1 on vmatch_profile | -0.144 [-0.161, -0.129] | -0.148 [-0.164, -0.133] | matches A1: False | matches A1: False | True |
| B3_router_top1 − A1 on rtc_profile | +0.003 [-0.001, +0.007] | +0.003 [-0.001, +0.007] | matches A1: True | matches A1: True | True |
| B3_router_top1 − A1 on vmatch_profile | -0.133 [-0.149, -0.118] | -0.137 [-0.153, -0.122] | matches A1: False | matches A1: False | True |
| B4_router_g17 − A1 on rtc_profile | -0.003 [-0.006, +0.001] | -0.003 [-0.007, +0.001] | matches A1: True | matches A1: True | True |
| B4_router_g17 − A1 on vmatch_profile | -0.144 [-0.159, -0.130] | -0.148 [-0.163, -0.134] | matches A1: False | matches A1: False | True |
| B5_router_g17_rag − A1 on rtc_profile | -0.007 [-0.012, -0.002] | -0.007 [-0.011, -0.002] | matches A1: False | matches A1: False | True |
| B5_router_g17_rag − A1 on vmatch_profile | -0.139 [-0.153, -0.125] | -0.146 [-0.161, -0.132] | matches A1: False | matches A1: False | True |
| B4_router_g17 − B3_router_top1 (single-value) | -0.006 [-0.019, +0.008] | -0.006 [-0.020, +0.008] | no difference | no difference | True |
| B4_router_g17 − B3_router_top1 (multi-value) | -0.016 [-0.029, -0.002] | -0.016 [-0.030, -0.003] | lower | lower | True |
| B4_router_g17 − B1_single_all_values (single-value) | +0.024 [+0.011, +0.038] | +0.023 [+0.010, +0.037] | higher | higher | True |
| B4_router_g17 − B1_single_all_values (multi-value) | +0.012 [-0.001, +0.024] | +0.017 [+0.005, +0.030] | no difference | higher | False |
| B4_router_g17 − B2_always_care (single-value) | +0.004 [-0.011, +0.019] | +0.004 [-0.011, +0.018] | no difference | no difference | True |
| B4_router_g17 − B2_always_care (multi-value) | -0.004 [-0.018, +0.011] | -0.004 [-0.019, +0.010] | no difference | no difference | True |
| A3_router_profile_g17 − A2_profile_only (single-value) | +0.004 [-0.003, +0.011] | +0.009 [+0.001, +0.017] | no difference | higher | False |
| A3_router_profile_g17 − A2_profile_only (multi-value) | +0.006 [-0.002, +0.014] | +0.008 [-0.001, +0.016] | no difference | no difference | True |
| B5_router_g17_rag − B4_router_g17 (single-value) | +0.004 [-0.010, +0.019] | +0.001 [-0.013, +0.015] | no difference | no difference | True |
| B5_router_g17_rag − B4_router_g17 (multi-value) | +0.006 [-0.007, +0.019] | +0.002 [-0.010, +0.015] | no difference | no difference | True |
