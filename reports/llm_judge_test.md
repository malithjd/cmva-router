# llm_judge_test

_generated 2026-11-28 14:23_

| key | value |
|---|---|
| judge_model | Qwen/Qwen2.5-14B-Instruct |
| split | test |
| questions | 300 |
| n_bootstrap | 2000 |
| comparisons_listed | ['dpo - sft2', 'dpo - prompt', 'dpo - human', 'prompt - human', 'sft2 - human'] |

## Claims (fixed in D-057)

- **independent judge confirms DPO > sft2**: True
- **human-level by the independent judge too (DPO - human CI lower bound > 0)**: False

## Per system (300 test questions)

| system | questions | comparisons | LLM-judge win (chance 0.5) | classifier win, same comparisons | identical answers | orders agree (position-consistent) | unparsable | agreement with classifier (consistent, non-tied) |
|---|---|---|---|---|---|---|---|---|
| dpo | 300 | 6000 | 0.592 [0.580, 0.603] | 0.823 | 0.057 | 0.723 | 0.012 | 0.610 |
| human | 241 | 919 | 0.556 [0.521, 0.591] | 0.670 | 0.000 | 0.749 | 0.010 | 0.548 |
| prompt | 300 | 6000 | 0.775 [0.760, 0.790] | 0.814 | 0.000 | 0.803 | 0.004 | 0.798 |
| sft2 | 300 | 6000 | 0.527 [0.519, 0.536] | 0.613 | 0.402 | 0.601 | 0.013 | 0.542 |

## Paired comparisons (bootstrap over questions)

| comparison | n questions | LLM-judge Δ win | excludes 0 |
|---|---|---|---|
| dpo - sft2 | 300 | +0.064 [+0.051, +0.077] | True |
| dpo - prompt | 300 | -0.183 [-0.200, -0.166] | True |
| dpo - human | 241 | +0.036 [-0.001, +0.073] | False |
| prompt - human | 241 | +0.223 [+0.183, +0.261] | True |
| sft2 - human | 241 | -0.032 [-0.067, +0.003] | False |

## Per-question correlation, LLM judge vs classifier

- **dpo**: 0.21185332241499333
- **human**: 0.13798388111743665
- **prompt**: 0.643144621283814
- **sft2**: 0.24825484021266658
