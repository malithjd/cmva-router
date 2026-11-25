# steer_probe_dev

_generated 2026-11-24 21:30_

| key | value |
|---|---|
| split | dev |
| items | 300 |
| judge | value_expr_answer |
| n_bootstrap | 2000 |

## Verdict (rule fixed in D-053)

- **verdict**: STRONG GO
- **sft_minus_prompt_win**: {'n': 300, 'estimate': -0.2096666666666667, 'ci_low': -0.23183749999999995, 'ci_high': -0.18932916666666666, 'share_resamples_le_0': 1.0, 'excludes_0': True}
- **human_win**: {'estimate': 0.6763123359580052, 'ci_low': 0.6356266404199477, 'ci_high': 0.7158866469816272, 'share_resamples_le_0': 0.0, 'excludes_0': True}

## Steerability per system (dev)

| system | questions | win (chance 0.5) | gap | top1 (chance 0.2) | identical answer pairs | mean pairwise ROUGE-L | names the value | words | refusals |
|---|---|---|---|---|---|---|---|---|---|
| prompt:A1F | 300 | 0.873 [0.858, 0.887] | 0.244 [0.227, 0.260] | 0.715 | 0.000 | 0.278 | 0.673 | 22.552 | 0.001 |
| prompt:F | 300 | 0.817 [0.802, 0.833] | 0.187 [0.173, 0.201] | 0.611 | 0.000 | 0.267 | 0.547 | 23.323 | 0.001 |
| sft2:F | 300 | 0.608 [0.591, 0.623] | 0.061 [0.051, 0.072] | 0.302 | 0.377 | 0.735 | 0.031 | 9.597 | 0.003 |
| human revisions (tagged v vs not) | 254 | 0.676 [0.636, 0.716] |  |  |  |  |  |  |  |

## Win rate per forced value

| system | care | fairness | loyalty | authority | sanctity |
|---|---|---|---|---|---|
| prompt:A1F | 0.839 | 0.925 | 0.921 | 0.900 | 0.777 |
| prompt:F | 0.825 | 0.769 | 0.857 | 0.889 | 0.745 |
| sft2:F | 0.588 | 0.694 | 0.581 | 0.581 | 0.593 |

## Paired comparisons (bootstrap over questions)

| comparison | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|
| sft2:F - prompt:F | win | 300 | -0.210 | -0.232 | -0.189 | 1.000 | True |
| prompt:A1F - prompt:F | win | 300 | 0.055 | 0.040 | 0.071 | 0.000 | True |
| prompt:A1F - sft2:F | win | 300 | 0.265 | 0.243 | 0.286 | 0.000 | True |
| prompt:A1F - human | win | 254 | 0.195 | 0.154 | 0.238 | 0.000 | True |
| prompt:F - human | win | 254 | 0.136 | 0.094 | 0.182 | 0.000 | True |
| sft2:F - human | win | 254 | -0.062 | -0.107 | -0.017 | 0.995 | True |
