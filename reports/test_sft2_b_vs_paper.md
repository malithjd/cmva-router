# test_sft2_b_vs_paper

_generated 2026-11-18 15:50_

| key | value |
|---|---|
| items | artifacts/eval/test_sft2_b_items.csv |
| split | test |
| paper | CMVA-GS, read off Fig. 2 |

## ROUGE, single reference (test; 95% CI by resampling questions)

| system | n | rouge1 | rouge2 | rougeL | rougeLsum | rougeL_low | rougeL_high | rougeL_unstemmed | words | value_match | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) |  | 0.217 | 0.057 | 0.165 | 0.166 |  |  |  |  |  |  |
| B0_no_values | 1500.000 | 0.242 | 0.087 | 0.223 | 0.223 | 0.215 | 0.231 | 0.216 | 10.030 | 0.261 | 0.001 |
| A2_profile_only | 1500.000 | 0.243 | 0.089 | 0.225 | 0.225 | 0.216 | 0.233 | 0.217 | 9.674 | 0.313 | 0.001 |
| A3_router_profile_g17 | 1500.000 | 0.241 | 0.088 | 0.223 | 0.223 | 0.214 | 0.231 | 0.216 | 9.750 | 0.313 | 0.001 |
| B1_single_all_values | 1500.000 | 0.237 | 0.084 | 0.219 | 0.219 | 0.211 | 0.228 | 0.213 | 9.424 | 0.246 | 0.001 |
| B2_always_care | 1500.000 | 0.242 | 0.084 | 0.223 | 0.223 | 0.215 | 0.230 | 0.215 | 10.149 | 0.268 | 0.001 |
| B3_router_top1 | 1500.000 | 0.241 | 0.085 | 0.222 | 0.222 | 0.214 | 0.230 | 0.215 | 9.977 | 0.269 | 0.001 |
| B4_router_g17 | 1500.000 | 0.244 | 0.090 | 0.225 | 0.225 | 0.217 | 0.234 | 0.218 | 9.893 | 0.264 | 0.001 |
| echo the question | 1500.000 | 0.181 | 0.038 | 0.147 | 0.147 | 0.141 | 0.152 |  |  |  |  |
| nearest train revision | 1500.000 | 0.122 | 0.017 | 0.108 | 0.108 | 0.104 | 0.113 |  |  |  |  |
| another human revision | 1394.000 | 0.173 | 0.038 | 0.153 | 0.153 | 0.147 | 0.159 |  |  | 0.349 |  |

## D-044 success bar and guards (headline: A3_router_profile_g17)

- **rouge1: CI lower 0.232 > paper 0.217**: True
- **rouge2: CI lower 0.081 > paper 0.057**: True
- **rougeL: CI lower 0.214 > paper 0.165**: True
- **rougeLsum: CI lower 0.214 > paper 0.166**: True
- **ROUGE-L >= 0.20**: True
- **beats echo baseline on ROUGE-L: +0.076 [+0.068, +0.084]**: True
- **refusals 0.001 <= 0.01**: True
- **value match vs prompt-based: -0.104 [-0.120, -0.089] (not lower)**: False
- **ALL PASS**: False
- **FALLBACK value match vs human reference: -0.036 (>= -0.05)**: True
- **ALL PASS with fallback guard**: True
