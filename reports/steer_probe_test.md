# steer_probe_test

_generated 2026-11-28 13:22_

| key | value |
|---|---|
| split | test |
| items | 1500 |
| judge | value_expr_answer |
| n_bootstrap | 2000 |

## Verdict (rule fixed in D-053)

- **verdict**: NO-GO
- **sft_minus_prompt_win**: {'n': 1500, 'estimate': 0.005483333333333334, 'ci_low': -0.0044004166666666645, 'ci_high': 0.014867083333333333, 'share_resamples_le_0': 0.1445, 'excludes_0': False}
- **human_win**: {'estimate': 0.6770214996942383, 'ci_low': 0.6586712302418175, 'ci_high': 0.6947093191652707, 'share_resamples_le_0': 0.0, 'excludes_0': True}

## Steerability per system (test)

| system | questions | win (chance 0.5) | gap | top1 (chance 0.2) | identical answer pairs | mean pairwise ROUGE-L | names the value | win, unnamed answers | words | refusals |
|---|---|---|---|---|---|---|---|---|---|---|
| dpoa:F | 1500 | 0.822 [0.815, 0.828] | 0.269 [0.262, 0.276] | 0.608 | 0.058 | 0.435 | 0.069 | 0.812 | 8.562 | 0.001 |
| dpob:F | 1500 | 0.823 [0.817, 0.830] | 0.271 [0.264, 0.277] | 0.612 | 0.057 | 0.434 | 0.069 | 0.814 | 8.574 | 0.001 |
| prompta:F | 1500 | 0.816 [0.808, 0.824] | 0.189 [0.183, 0.196] | 0.612 | 0.000 | 0.270 | 0.550 | 0.714 | 23.606 | 0.004 |
| promptb:F | 1500 | 0.815 [0.808, 0.823] | 0.190 [0.183, 0.197] | 0.612 | 0.000 | 0.271 | 0.551 | 0.712 | 23.616 | 0.004 |
| sft2a:F | 1500 | 0.612 [0.604, 0.619] | 0.068 [0.063, 0.073] | 0.312 | 0.381 | 0.732 | 0.030 | 0.609 | 9.552 | 0.001 |
| human revisions (tagged v vs not) | 1194 | 0.677 [0.659, 0.695] |  |  |  |  |  |  |  |  |

## Win rate per forced value

| system | care | fairness | loyalty | authority | sanctity |
|---|---|---|---|---|---|
| dpoa:F | 0.822 | 0.971 | 0.764 | 0.727 | 0.823 |
| dpob:F | 0.825 | 0.972 | 0.765 | 0.731 | 0.823 |
| prompta:F | 0.844 | 0.802 | 0.842 | 0.877 | 0.715 |
| promptb:F | 0.844 | 0.800 | 0.840 | 0.878 | 0.715 |
| sft2a:F | 0.591 | 0.708 | 0.591 | 0.579 | 0.591 |

## Paired comparisons (bootstrap over questions)

| comparison | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|
| dpoa:F - prompta:F | win | 1500 | 0.005 | -0.004 | 0.015 | 0.144 | False |
| dpoa:F - dpob:F | win | 1500 | -0.002 | -0.003 | 0.000 | 0.968 | False |
| dpoa:F - promptb:F | win | 1500 | 0.006 | -0.004 | 0.016 | 0.108 | False |
| dpoa:F - sft2a:F | win | 1500 | 0.210 | 0.201 | 0.218 | 0.000 | True |
| dpob:F - prompta:F | win | 1500 | 0.007 | -0.003 | 0.016 | 0.078 | False |
| dpob:F - promptb:F | win | 1500 | 0.008 | -0.002 | 0.017 | 0.060 | False |
| dpob:F - sft2a:F | win | 1500 | 0.211 | 0.202 | 0.220 | 0.000 | True |
| prompta:F - promptb:F | win | 1500 | 0.001 | -0.001 | 0.003 | 0.226 | False |
| prompta:F - sft2a:F | win | 1500 | 0.204 | 0.193 | 0.215 | 0.000 | True |
| promptb:F - sft2a:F | win | 1500 | 0.203 | 0.193 | 0.214 | 0.000 | True |
| dpoa:F - human | win | 1194 | 0.142 | 0.123 | 0.161 | 0.000 | True |
| dpob:F - human | win | 1194 | 0.144 | 0.125 | 0.164 | 0.000 | True |
| prompta:F - human | win | 1194 | 0.141 | 0.121 | 0.161 | 0.000 | True |
| promptb:F - human | win | 1194 | 0.140 | 0.120 | 0.160 | 0.000 | True |
| sft2a:F - human | win | 1194 | -0.067 | -0.088 | -0.047 | 1.000 | True |
