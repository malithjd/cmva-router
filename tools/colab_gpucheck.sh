#!/bin/bash
# GPU check: confirm that the GPU you request is the GPU Colab gives you (docs/COLAB.md, D-021).
# One short session per type; every session is stopped before the next one starts.
#
#   bash tools/colab_gpucheck.sh A100 G4 L4        # prints: device name, bf16 support, memory, usage rate
#
# Also probes whether `colab exec` returns a non-zero exit code when the remote code raises.
PROBE='import torch
c = torch.cuda.is_available()
print("DEVICE |", torch.cuda.get_device_name(0) if c else "no-cuda", "| bf16:", torch.cuda.is_bf16_supported() if c else "-",
      "| mem_gb:", round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1) if c else "-", "| torch", torch.__version__)'
for G in "$@"; do
  S="gpucheck-$(echo "$G" | tr 'A-Z' 'a-z')"
  echo "===== $G ($S) $(date +%H:%M:%S)"
  if colab new -s "$S" --gpu "$G"; then
    echo "$PROBE" | colab exec -s "$S" --timeout 300; echo "exec_exit=$?"
    colab status -s "$S"
    colab usage
    echo 'raise RuntimeError("exit-code probe")' | colab exec -s "$S" --timeout 60; echo "raise_exit=$?"
    colab stop -s "$S"; echo "stop_exit=$?"
  else
    echo "NEW_FAILED $G exit=$?"
  fi
done
echo "===== sessions at end $(date +%H:%M:%S)"
colab sessions
colab usage
