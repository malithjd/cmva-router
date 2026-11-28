# dpo_train

_generated 2026-11-28 04:03_

| key | value |
|---|---|
| sft_adapter | artifacts/sft2/adapter.zip |
| train_examples | 12000 |
| dev_examples | 300 |
| device | NVIDIA L4 |
| precision | bfloat16 |

## DPO checkpoints (held-out dev pairs)

| checkpoint | step | dev_dpo_loss | dev_pref_acc | train_dpo_loss | minutes |
|---|---|---|---|---|---|
| 0 | 250 | 0.643 | 0.650 | 0.645 | 27.400 |
| 1 | 500 | 0.630 | 0.660 | 0.633 | 54.800 |
| 2 | 750 | 0.632 | 0.673 | 0.628 | 82.300 |
