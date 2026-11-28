# dpo_select_dev

_generated 2026-11-27 23:30_

| key | value |
|---|---|
| split | dev |
| items | 300 |
| judge | value_expr_answer |

## Selection (rule fixed in D-055)

- **verdict**: selected ck2
- **rouge_min**: 0.2
- **refusal_max**: 0.01
- **names_max**: 0.2

## Checkpoints (dev)

| checkpoint | steer win | win CI low | win CI high | win, unnamed answers | identical answer pairs | A3 ROUGE-L | A3 value match | refusals | names the value | win - sft2 | win - sft2 CI | eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ck0 | 0.763 | 0.747 | 0.778 | 0.753 | 0.098 | 0.241 | 0.388 | 0.001 | 0.065 | 0.155 | [0.137, 0.175] | True |
| ck1 | 0.815 | 0.800 | 0.831 | 0.803 | 0.048 | 0.236 | 0.430 | 0.001 | 0.079 | 0.207 | [0.188, 0.229] | True |
| ck2 | 0.818 | 0.804 | 0.834 | 0.809 | 0.054 | 0.232 | 0.419 | 0.001 | 0.063 | 0.211 | [0.191, 0.231] | True |
