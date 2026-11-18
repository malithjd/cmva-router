# sft_train_dev_sft2

_generated 2026-11-18 18:20_

| key | value |
|---|---|
| base_model | mistralai/Ministral-3-8B-Instruct-2512-BF16 |
| train_examples | 77863 |
| lora_parameters | 44564480 |
| best_dev_loss | 1.9138 |
| device | NVIDIA A100-SXM4-40GB |
| precision | bfloat16 |
| prompt_version | sft_desc |

## Training history

| step | dev_loss | train_loss | minutes |
|---|---|---|---|
| 500 | 1.971 | 1.920 | 10.100 |
| 1000 | 1.945 | 1.885 | 20.200 |
| 1500 | 1.929 | 1.889 | 30.300 |
| 2000 | 1.917 | 1.888 | 40.600 |
| 2433 | 1.914 | 1.861 | 49.200 |
