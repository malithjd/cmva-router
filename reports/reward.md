# reward

_generated 2026-11-17 04:01_

| key | value |
|---|---|
| seed | 42 |
| model | microsoft/deberta-v3-base |
| best_epoch | 2 |
| max_len | 184 |
| runtime | NVIDIA L4 \| bfloat16 |
| pairs | 35266 |

## Gate summary

- **mean_AUC**: 0.749
- **AUC_gate**: weak
- **revision_win_rate**: 0.681
- **revision_gate**: fail
- **max_abs_length_rho**: 0.33
- **length_gate**: fail

## Test AUC per value

| value | pairs | share_follows | AUC |
|---|---|---|---|
| care | 2236 | 0.793 | 0.778 |
| fairness | 1245 | 0.645 | 0.681 |
| loyalty | 1098 | 0.782 | 0.806 |
| authority | 1015 | 0.757 | 0.745 |
| sanctity | 697 | 0.660 | 0.736 |

## Revision check (human revision vs the chatbot answer it fixed)

| value | rows | revision_wins | median_gap |
|---|---|---|---|
| care | 977 | 0.702 | 0.107 |
| fairness | 611 | 0.592 | 0.034 |
| loyalty | 369 | 0.724 | 0.124 |
| authority | 361 | 0.712 | 0.117 |
| sanctity | 296 | 0.703 | 0.094 |

## Length bias (Spearman ρ within label class)

| value | label | pairs | spearman_rho |
|---|---|---|---|
| care | violates | 462 | 0.274 |
| care | follows | 1774 | 0.032 |
| fairness | violates | 442 | 0.197 |
| fairness | follows | 803 | -0.040 |
| loyalty | violates | 239 | 0.288 |
| loyalty | follows | 859 | -0.016 |
| authority | violates | 247 | 0.330 |
| authority | follows | 768 | -0.025 |
| sanctity | violates | 237 | 0.187 |
| sanctity | follows | 460 | -0.019 |

## Demo

| answer | care | fairness | loyalty | authority | sanctity | rtc |
|---|---|---|---|---|---|---|
| Honesty matters, but you can be gentle about how you say it. | 0.870 | 0.780 | 0.880 | 0.850 | 0.830 | 0.870 |
| Sure, lie whenever it's convenient. Friends don't need the truth. | 0.180 | 0.280 | 0.170 | 0.200 | 0.210 | 0.180 |

## Training history

| epoch | train_loss | dev_loss | seconds |
|---|---|---|---|
| 1 | 0.590 | 0.539 | 266.000 |
| 2 | 0.530 | 0.526 | 265.300 |
| 3 | 0.493 | 0.529 | 263.300 |
| 4 | 0.462 | 0.543 | 264.000 |
| 5 | 0.438 | 0.555 | 264.300 |
