# dpo_train_dpo_smoke

_generated 2026-11-25 05:29_

| key | value |
|---|---|
| sft_adapter | artifacts/sft2/adapter.zip |
| train_examples | 128 |
| dev_examples | 16 |
| device | NVIDIA A100-SXM4-40GB |
| precision | bfloat16 |

## DPO checkpoints (held-out dev pairs)

| checkpoint | step | dev_dpo_loss | dev_pref_acc | train_dpo_loss | minutes |
|---|---|---|---|---|---|
| 0 | 4 | 0.692 | 0.375 | 0.697 | 0.200 |
| 1 | 8 | 0.691 | 0.688 | 0.704 | 0.400 |
