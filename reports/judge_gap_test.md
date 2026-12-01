# judge_gap_test

_generated 2026-11-30 21:18_

| key | value |
|---|---|
| split | test |
| n_bootstrap | 2000 |
| status | post hoc (D-060) |

## Steer win by judge, same comparisons (test, run a, 300 questions, chance 0.5)

| system | questions | classifier win | LLM-judge win | gap (classifier - LLM judge) | per-question correlation |
|---|---|---|---|---|---|
| dpo | 300 | 0.823 | 0.592 | +0.231 [+0.215, +0.248] | 0.212 |
| prompt | 300 | 0.814 | 0.775 | +0.039 [+0.026, +0.053] | 0.643 |
| sft2 | 300 | 0.613 | 0.527 | +0.086 [+0.069, +0.102] | 0.248 |

## Is the classifier's excess larger for DPO? (paired over questions; post hoc)

| comparison | n questions | difference | excludes 0 |
|---|---|---|---|
| gap dpo - gap prompt | 300 | +0.192 [+0.171, +0.212] | True |
| gap dpo - gap sft2 | 300 | +0.146 [+0.124, +0.166] | True |
| gap sft2 - gap prompt | 300 | +0.047 [+0.025, +0.067] | True |
