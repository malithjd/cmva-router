# Run `make help`. GPU targets are meant for Colab (see docs/COLAB.md); everything else runs locally.
PY ?= python
# Colab GPU for the colab-* targets: make colab-router GPU=A100. Empty -> COLAB_GPU (shell or .env), else L4.
GPU ?=
GPU_FLAG = $(if $(GPU),--gpu $(GPU))
.PHONY: help setup test test-all lint validate eval-set router-baselines router reward eval-router eval-reward eval-gen colab-smoke colab-gpucheck colab-router colab-reward colab-value-expr

help:
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

setup: ## install deps + package (editable)
	$(PY) -m pip install -r requirements.txt && $(PY) -m pip install -e . --no-deps

test: ## fast unit tests
	$(PY) -m pytest

test-all: ## unit + slow end-to-end tests (tiny model, CPU)
	$(PY) -m pytest -m "slow or not slow"

lint: ## ruff
	ruff check src scripts tests tools

validate: ## check the cleaned CSV (leaks, labels, value order)
	$(PY) scripts/validate_data.py

eval-set: ## build the frozen generation eval set (once)
	$(PY) scripts/build_eval_set.py

router-baselines: ## P1 prior + TF-IDF only (CPU)
	$(PY) scripts/train_router.py --baselines-only

router: ## P1 full router (GPU)
	$(PY) scripts/train_router.py

reward: ## P2 reward model (GPU)
	$(PY) scripts/train_reward.py

eval-router: ## suite R from saved predictions
	$(PY) scripts/evaluate.py router

eval-reward: ## suite W from saved reward model
	$(PY) scripts/evaluate.py reward

eval-gen: ## suite G: make eval-gen GEN=runs/p3.jsonl NAME=p3_baselines
	$(PY) scripts/evaluate.py generation --generations $(GEN) --name $(NAME)

colab-smoke: ## verify the Colab CLI loop on CPU
	$(PY) tools/colab_job.py --smoke

colab-gpucheck: ## confirm requested GPU = assigned GPU: make colab-gpucheck GPUS="A100 G4 L4"
	bash tools/colab_gpucheck.sh $(or $(GPUS),A100 G4 L4)

colab-router: ## P1 on Colab: make colab-router GPU=A100 (T4 | L4 | A100 | G4)
	$(PY) tools/colab_job.py $(GPU_FLAG) scripts/train_router.py

colab-reward: ## P2 on Colab: make colab-reward GPU=A100
	$(PY) tools/colab_job.py $(GPU_FLAG) scripts/train_reward.py

colab-value-expr: ## value-expression model on Colab: make colab-value-expr GPU=A100 INPUT=answer|pair
	$(PY) tools/colab_job.py $(GPU_FLAG) scripts/train_value_expr.py -- --set value_expr.input=$(or $(INPUT),answer)
