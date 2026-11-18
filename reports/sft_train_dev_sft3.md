# sft_train_dev_sft3

_generated 2026-11-18 20:10_

| key | value |
|---|---|
| base_model | mistralai/Ministral-3-8B-Instruct-2512-BF16 |
| train_examples | 77863 |
| lora_parameters | 44564480 |
| best_dev_loss | 1.9173 |
| device | NVIDIA A100-SXM4-40GB |
| precision | bfloat16 |
| prompt_version | sft_desc |

## Training history

| step | dev_loss | train_loss | minutes |
|---|---|---|---|
| 500 | 1.975 | 1.924 | 9.800 |
| 1000 | 1.950 | 1.891 | 19.700 |
| 1500 | 1.938 | 1.897 | 29.600 |
| 2000 | 1.925 | 1.894 | 39.600 |
| 2500 | 1.917 | 1.822 | 49.400 |
| 3000 | 1.963 | 1.597 | 59.300 |
| 3500 | 1.966 | 1.576 | 69.200 |
| 4000 | 1.959 | 1.567 | 79.200 |
| 4500 | 1.951 | 1.595 | 89.100 |
| 4866 | 1.947 | 1.611 | 96.400 |
