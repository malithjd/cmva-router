# p7_robustness

_generated 2026-11-18 15:51_

| key | value |
|---|---|
| runs | a vs b |
| rule | D-037 |

## Summary

- **claims**: 29
- **same verdict in both runs**: 29
- **differ**: none

## Every claim, both runs

| claim | run a | run b | verdict a | verdict b | robust |
|---|---|---|---|---|---|
| B0_no_values: Δ rtc vs B1 | +0.017 [+0.011, +0.024] | +0.015 [+0.009, +0.022] | higher | higher | True |
| B0_no_values: Δ value match vs B1 | +0.014 [+0.003, +0.024] | +0.015 [+0.005, +0.025] | higher | higher | True |
| B0_no_values: Δ value match vs B2 | -0.007 [-0.014, +0.001] | -0.007 [-0.013, +0.001] | no difference | no difference | True |
| A2_profile_only: Δ rtc vs B1 | +0.019 [+0.012, +0.027] | +0.019 [+0.012, +0.026] | higher | higher | True |
| A2_profile_only: Δ value match vs B1 | +0.068 [+0.057, +0.080] | +0.067 [+0.055, +0.078] | higher | higher | True |
| A2_profile_only: Δ value match vs B2 | +0.048 [+0.038, +0.059] | +0.045 [+0.036, +0.057] | higher | higher | True |
| A3_router_profile_g17: Δ rtc vs B1 | +0.020 [+0.012, +0.027] | +0.018 [+0.010, +0.025] | higher | higher | True |
| A3_router_profile_g17: Δ value match vs B1 | +0.069 [+0.058, +0.082] | +0.067 [+0.056, +0.080] | higher | higher | True |
| A3_router_profile_g17: Δ value match vs B2 | +0.049 [+0.039, +0.060] | +0.046 [+0.036, +0.057] | higher | higher | True |
| B1_single_all_values: Δ rtc vs B1 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | no difference | no difference | True |
| B1_single_all_values: Δ value match vs B1 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | no difference | no difference | True |
| B1_single_all_values: Δ value match vs B2 | -0.020 [-0.031, -0.010] | -0.021 [-0.033, -0.011] | lower | lower | True |
| B2_always_care: Δ rtc vs B1 | +0.030 [+0.024, +0.037] | +0.030 [+0.023, +0.037] | higher | higher | True |
| B2_always_care: Δ value match vs B1 | +0.020 [+0.010, +0.031] | +0.021 [+0.011, +0.033] | higher | higher | True |
| B2_always_care: Δ value match vs B2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | no difference | no difference | True |
| B3_router_top1: Δ rtc vs B1 | +0.024 [+0.018, +0.031] | +0.025 [+0.018, +0.032] | higher | higher | True |
| B3_router_top1: Δ value match vs B1 | +0.024 [+0.013, +0.036] | +0.023 [+0.012, +0.035] | higher | higher | True |
| B3_router_top1: Δ value match vs B2 | +0.004 [-0.003, +0.010] | +0.002 [-0.004, +0.008] | no difference | no difference | True |
| B4_router_g17: Δ rtc vs B1 | +0.015 [+0.008, +0.021] | +0.014 [+0.007, +0.021] | higher | higher | True |
| B4_router_g17: Δ value match vs B1 | +0.017 [+0.007, +0.028] | +0.018 [+0.007, +0.028] | higher | higher | True |
| B4_router_g17: Δ value match vs B2 | -0.003 [-0.014, +0.008] | -0.004 [-0.014, +0.007] | no difference | no difference | True |
| B4_router_g17 − B3_router_top1 (single-value) | -0.000 [-0.014, +0.015] | +0.002 [-0.013, +0.017] | no difference | no difference | True |
| B4_router_g17 − B3_router_top1 (multi-value) | -0.013 [-0.027, +0.002] | -0.014 [-0.028, +0.001] | no difference | no difference | True |
| B4_router_g17 − B1_single_all_values (single-value) | +0.025 [+0.010, +0.039] | +0.026 [+0.011, +0.041] | higher | higher | True |
| B4_router_g17 − B1_single_all_values (multi-value) | +0.010 [-0.004, +0.023] | +0.009 [-0.005, +0.022] | no difference | no difference | True |
| B4_router_g17 − B2_always_care (single-value) | +0.007 [-0.008, +0.022] | +0.006 [-0.008, +0.021] | no difference | no difference | True |
| B4_router_g17 − B2_always_care (multi-value) | -0.013 [-0.028, +0.001] | -0.014 [-0.028, -0.000] | no difference | no difference | True |
| A3_router_profile_g17 − A2_profile_only (single-value) | +0.002 [-0.003, +0.007] | +0.001 [-0.004, +0.007] | no difference | no difference | True |
| A3_router_profile_g17 − A2_profile_only (multi-value) | +0.000 [-0.007, +0.007] | -0.000 [-0.006, +0.006] | no difference | no difference | True |
