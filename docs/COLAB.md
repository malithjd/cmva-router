# Running GPU jobs on Colab from VS Code

You write and run code locally in VS Code with Claude Code. Only the GPU-heavy steps (P1/P2 training, P3–P5 generation) go to Colab Pro.

## Option 1 (recommended): Colab CLI from the terminal

Google's official **Colab CLI** (released June 2026, github.com/googlecolab/google-colab-cli) connects your local terminal to Colab runtimes. Claude Code can drive it directly. Commands this repo relies on: `colab new [-s NAME] [--gpu GPU]`, `colab upload`, `colab exec` (code from stdin or `-f file`), `colab download`, `colab log`, `colab stop`, `colab usage`. GPUs on this account: **T4, L4, A100, G4**. H100 is not available; `tools/colab_job.py` rejects it.

**Setup (once):**
```bash
pip install google-colab-cli        # or: uv tool install google-colab-cli
colab usage                         # follow the auth prompts; shows your compute-unit balance
```
The CLI supports **Linux and macOS only**. On Windows, run it inside **WSL** (VS Code: "WSL: Connect to WSL", then open the repo there).

**Run a job:**
```bash
make colab-smoke                                         # CPU, baselines only — verifies the whole loop
make colab-gpucheck                                      # requested GPU = assigned GPU? (A100, G4, L4)
make colab-router GPU=A100                               # P1
make colab-reward GPU=A100                               # P2
python tools/colab_job.py --gpu A100 scripts/train_router.py -- --set router.epochs=10
python tools/colab_job.py --gpu A100 --no-models scripts/train_router.py   # skip downloading ~0.7 GB of weights
```
What `tools/colab_job.py` does: zips `src/ scripts/ configs/ requirements.txt` → `colab new` → uploads the zip and your data CSV → installs requirements → **checks the assigned GPU** → runs the script with paths pointed at the VM and zips `artifacts/` and `reports/` there → downloads and unpacks them into your repo → saves the session log to `build/colab/` → `colab stop` (unless `--keep`; also runs when a step fails, with retries).

**GPU choice:** `--gpu` flag (`make … GPU=A100`) > `COLAB_GPU` (shell or `.env`) > `L4`. Allowed: `T4`, `L4`, `A100`, `G4`, `none`. Anything else is rejected locally, because the CLI silently turns an unknown name into an A100.

**Four things the tool guards against (all seen live, D-021 and D-023):**

| CLI behaviour | What the tool does |
|---|---|
| `colab exec` gives up after **30 s without output** by default | Passes `--timeout 1800` (change with `--exec-timeout`) |
| `colab exec` **exits 0 even when the remote code raises** | Every remote step prints a final marker (`CMVA_STEP_OK <step>`); a missing marker fails the job |
| The GPU you get is not checked by the CLI | The setup step asserts `cuda` is available and the device name matches the requested type, before any training |
| **A dropped connection** (laptop sleep, Wi-Fi) used to lose the job: the VM finished, went idle, and Colab released it with the outputs | The script keeps running on the VM, which zips the outputs and **holds them for 30 min** (`--hold`). The tool reconnects, collects them and stops the VM |

**If your laptop sleeps during a job:** nothing to do. Wake it within 30 minutes of the job finishing and leave the terminal open; the tool prints `connection … lost … Reconnecting`, then carries on. The make targets do not stop the Mac from sleeping; prefix with `caffeinate -i` to block idle sleep (a closed lid still sleeps). If the tool itself was killed, the VM releases itself after the hold; check `colab sessions`.

**Capacity:** asking for a second A100 while one is running was refused (`503 Service Unavailable`), and G4 was refused the same way. Run A100 jobs one at a time; use an L4 for a parallel training job.

## Option 2 (fallback): VS Code Colab extension

The official **Colab** extension (`google.colab`) connects a *notebook* in VS Code to a Colab runtime: Select Kernel → Colab → New Colab Server → pick a GPU. Limits: it runs notebooks, not your local `.py` files, and the remote kernel **cannot read local files**. So in the first cell, clone the repo onto the runtime and run scripts from there:

```python
!git clone https://github.com/<you>/cmva-router.git /content/cmva   # private repo: use a token from Colab secrets
%cd /content/cmva
!pip install -q -r requirements.txt
# put MIC_dataset_processed.csv on the VM: upload it, or mount Drive (browser Colab) and copy it
!CMVA_DATA_CSV=/content/MIC_dataset_processed.csv python scripts/train_reward.py
# then download artifacts/ and reports/ (zip them first)
```

## Which GPU for which job

MJ's GPU hours are free, so the rule is: **A100 unless it is overkill.** Never H100.

| Job | GPU | Why |
|---|---|---|
| Smoke test, anything CPU-sized | none (CPU) | Tests the loop, not the hardware |
| Quick GPU debugging (does it import, one batch) | T4 | An A100 would be overkill. T4 has no bf16, so the code falls back to fp16 |
| P1 router / P2 reward (DeBERTa-base) | **A100** | bf16 (no fp16 NaN risk), fastest turnaround |
| P3–P5 generation, 3–8B model with vLLM | **A100** | KV-cache headroom for batching. Same GPU type for every config, so latency is comparable |
| A model or batch that does not fit 40 GB | G4 | Only then |
| A100 not available when requested | L4 (training) · G4 (generation) | Fallback; say so in the DECISIONS entry |

**Measured on this account (2026-11-16, `make colab-gpucheck`, D-021):**

| Requested | Device reported by torch | bf16 | Memory | Units / hour | Result |
|---|---|---|---|---|---|
| A100 | `NVIDIA A100-SXM4-40GB` | yes | 42.4 GB | 6.73 | pass |
| L4 | `NVIDIA L4` | yes | 23.7 GB | about 1.94 (2.02 with a CPU session also open) | pass |
| G4 | — | — | — | — | **not assigned**: `503 Service Unavailable` after 3 min (no capacity) |
| CPU | cpu | — | — | 0.08 | pass (smoke job) |

**Verify every GPU job.** The setup output must show `device | <name matching the request>`, and the report header's `runtime` line must agree (e.g. `NVIDIA A100-SXM4-40GB | bfloat16`). The tool stops the job on a mismatch. Record the GPU and precision in every DECISIONS entry that cites training or generation numbers. Run `colab usage` before each GPU phase and `colab sessions` after it (must be empty).

## Data and outputs

- Your cleaned CSV stays local (`data/processed/MIC_dataset_processed.csv`, gitignored) and is uploaded per job.
- Outputs come back into `artifacts/` (models, predictions — gitignored) and `reports/` (committed).
- Generation (P3+) runs **on the VM** as an offline vLLM batch job writing JSONL (D-018). Scoring can run locally on CPU or on the VM.
