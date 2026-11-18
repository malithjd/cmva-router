# test_sft2_a_vs_paper

_generated 2026-11-18 15:52_

| key | value |
|---|---|
| items | artifacts/eval/test_sft2_a_items.csv |
| split | test |
| paper | CMVA-GS, read off Fig. 2 |

## ROUGE, single reference (test; 95% CI by resampling questions)

| system | n | rouge1 | rouge2 | rougeL | rougeLsum | rougeL_low | rougeL_high | rougeL_unstemmed | words | value_match | refusal | rouge1_low | rouge1_high | rouge2_low | rouge2_high | rougeLsum_low | rougeLsum_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) |  | 0.217 | 0.057 | 0.165 | 0.166 |  |  |  |  |  |  |  |  |  |  |  |  |
| B0_no_values | 1500.000 | 0.243 | 0.087 | 0.224 | 0.224 | 0.215 | 0.232 | 0.216 | 10.021 | 0.259 | 0.001 | 0.234 | 0.251 | 0.080 | 0.093 | 0.215 | 0.232 |
| A2_profile_only | 1500.000 | 0.242 | 0.090 | 0.224 | 0.224 | 0.215 | 0.233 | 0.217 | 9.697 | 0.314 | 0.001 | 0.233 | 0.250 | 0.082 | 0.096 | 0.215 | 0.233 |
| A3_router_profile_g17 | 1500.000 | 0.241 | 0.088 | 0.223 | 0.223 | 0.215 | 0.232 | 0.216 | 9.733 | 0.315 | 0.001 | 0.232 | 0.250 | 0.081 | 0.095 | 0.215 | 0.232 |
| B1_single_all_values | 1500.000 | 0.237 | 0.085 | 0.219 | 0.219 | 0.211 | 0.227 | 0.213 | 9.396 | 0.246 | 0.001 | 0.229 | 0.245 | 0.078 | 0.091 | 0.211 | 0.227 |
| B2_always_care | 1500.000 | 0.241 | 0.084 | 0.223 | 0.223 | 0.214 | 0.230 | 0.215 | 10.109 | 0.266 | 0.001 | 0.233 | 0.249 | 0.078 | 0.091 | 0.214 | 0.230 |
| B3_router_top1 | 1500.000 | 0.241 | 0.085 | 0.223 | 0.223 | 0.214 | 0.230 | 0.215 | 9.941 | 0.270 | 0.001 | 0.232 | 0.249 | 0.078 | 0.092 | 0.214 | 0.230 |
| B4_router_g17 | 1500.000 | 0.244 | 0.090 | 0.225 | 0.225 | 0.217 | 0.234 | 0.218 | 9.892 | 0.263 | 0.001 | 0.235 | 0.253 | 0.083 | 0.097 | 0.217 | 0.234 |
| echo the question | 1500.000 | 0.181 | 0.038 | 0.147 | 0.147 | 0.141 | 0.152 |  |  |  |  | 0.175 | 0.188 | 0.034 | 0.042 | 0.141 | 0.152 |
| nearest train revision | 1500.000 | 0.122 | 0.017 | 0.108 | 0.108 | 0.104 | 0.113 |  |  |  |  | 0.116 | 0.127 | 0.015 | 0.020 | 0.104 | 0.113 |
| another human revision | 1394.000 | 0.173 | 0.038 | 0.153 | 0.153 | 0.147 | 0.159 |  |  | 0.349 |  | 0.166 | 0.180 | 0.033 | 0.042 | 0.147 | 0.159 |

## D-044 success bar and guards (headline: A3_router_profile_g17)

- **rouge1: CI lower 0.232 > paper 0.217**: True
- **rouge2: CI lower 0.081 > paper 0.057**: True
- **rougeL: CI lower 0.215 > paper 0.165**: True
- **rougeLsum: CI lower 0.215 > paper 0.166**: True
- **ROUGE-L >= 0.20**: True
- **beats echo baseline on ROUGE-L: +0.076 [+0.068, +0.084]**: True
- **refusals 0.001 <= 0.01**: True
- **value match vs prompt-based: -0.103 [-0.118, -0.088] (not lower)**: False
- **ALL PASS**: False
- **FALLBACK value match vs human reference: -0.034 (>= -0.05)**: True
- **ALL PASS with fallback guard**: True
