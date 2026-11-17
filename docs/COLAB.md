# Running GPU jobs on Colab from VS Code

You write and run code locally in VS Code with Claude Code. Only the GPU-heavy steps (P1/P2 training, P3–P5 generation) go to Colab Pro.

## Option 1 (recommended): Colab CLI from the terminal

Google's official **Colab CLI** (released June 2026, github.com/googlecolab/google-colab-cli) connects your local terminal to Colab runtimes. Claude Code can drive it directly. Commands this repo relies on: `colab new [-s NAME] [--gpu GPU]`, `colab upload`, `colab exec` (code from stdin or `-f file`), `colab download`, `colab log`, `colab stop`, `colab usage`. GPUs offered: T4, L4, G4, A100, H100.

**Setup (once):**
```bash
pip install google-colab-cli        # or: uv tool install google-colab-cli
colab usage                         # follow the auth prompts; shows your compute-unit balance
```
The CLI supports **Linux and macOS only**. On Windows, run it inside **WSL** (VS Code: "WSL: Connect to WSL", then open the repo there).

**Run a job:**
```bash
make colab-smoke                                         # CPU, baselines only — verifies the whole loop
python tools/colab_job.py --gpu L4 scripts/train_reward.py
python tools/colab_job.py --gpu L4 scripts/train_router.py -- --set router.epochs=10
python tools/colab_job.py --gpu L4 --no-models scripts/train_router.py   # skip downloading ~0.7 GB of weights
```
What `tools/colab_job.py` does: zips `src/ scripts/ configs/ requirements.txt` → `colab new` → uploads the zip and your data CSV → installs requirements → runs the script with paths pointed at the VM → zips `artifacts/` and `reports/` → downloads and unpacks them into your repo → saves the session log to `build/colab/` → `colab stop` (unless `--keep`).

> ⚠️ **Status: untested against a live account** (D-017). It was written from the CLI's documented commands; bundling and the remote code were tested locally. Run `make colab-smoke` first and record the outcome in `DECISIONS.md`. If a command's flags differ in your CLI version, check `colab --help` and fix `tools/colab_job.py`.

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

| Job | GPU | Why |
|---|---|---|
| P1 router / P2 reward (DeBERTa-base) | **L4** | 24 GB, bf16 (no fp16 NaN risk), fewest compute units per hour of the bf16 GPUs |
| Same, in a hurry | A100 | Faster, burns units faster |
| P3–P5 generation, 3–8B model with vLLM | L4 (≤ 8B in bf16), A100/G4 for headroom | KV cache for batching; G4 has about 96 GB |
| Debug / smoke | none (CPU) or T4 | Cheapest |

## Data and outputs

- Your cleaned CSV stays local (`data/processed/MIC_dataset_processed.csv`, gitignored) and is uploaded per job.
- Outputs come back into `artifacts/` (models, predictions — gitignored) and `reports/` (committed).
- Generation (P3+) runs **on the VM** as an offline vLLM batch job writing JSONL (D-018). Scoring can run locally on CPU or on the VM.
