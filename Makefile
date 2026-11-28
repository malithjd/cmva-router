# Run `make help`. GPU targets are meant for Colab (see docs/COLAB.md); everything else runs locally.
PY ?= python
# Colab GPU for the colab-* targets: make colab-router GPU=A100. Empty -> COLAB_GPU (shell or .env), else L4.
GPU ?=
GPU_FLAG = $(if $(GPU),--gpu $(GPU))
.PHONY: help setup test test-all lint validate eval-set router-baselines router reward eval-router eval-reward eval-gen colab-smoke colab-gpucheck colab-router colab-reward colab-value-expr colab-generate colab-paraphrase colab-sft colab-dpo report-zip report-pdf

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

# Generation on the GPU VM (D-018). Example:
#   make colab-generate GPU=A100 SPLIT=dev NAME=pilot_x ARGS="--limit 50 --model <hf repo id> --configs B1_single_all_values,B4_router_g17"
colab-generate: ## P3/P4 generation with vLLM on Colab; scores are computed locally afterwards (make eval-gen)
	$(PY) tools/colab_job.py $(GPU_FLAG) --pip vllm --no-models \
		--upload data/eval/eval_set$(if $(filter dev,$(SPLIT)),_dev,)_v1.csv:/content/cmva/data/eval/eval_set$(if $(filter dev,$(SPLIT)),_dev,)_v1.csv \
		--upload artifacts/router/router_preds_$(or $(SPLIT),dev).csv:/content/cmva/artifacts/router/router_preds_$(or $(SPLIT),dev).csv \
		--upload artifacts/router/router_config.json:/content/cmva/artifacts/router/router_config.json \
		$(foreach u,$(UPLOADS),--upload $(u)) \
		scripts/generate.py -- --name $(NAME) --split $(or $(SPLIT),dev) $(ARGS)

colab-paraphrase: ## P5: Gen-Z paraphrases with the generator on Colab
	$(PY) tools/colab_job.py $(GPU_FLAG) --pip vllm --no-models scripts/paraphrase.py

# P7 SFT on Colab (D-044): make colab-sft GPU=A100 SPLIT=dev ARGS="--merge --generate dev_sft1"
colab-sft: ## P7: LoRA fine-tune the generator, merge, and generate on the VM
	$(PY) tools/colab_job.py $(GPU_FLAG) --pip vllm --pip peft --pip-uninstall torchao --no-models \
		--upload data/eval/eval_set$(if $(filter dev,$(or $(SPLIT),dev)),_dev,)_v1.csv:/content/cmva/data/eval/eval_set$(if $(filter dev,$(or $(SPLIT),dev)),_dev,)_v1.csv \
		--upload artifacts/router/router_preds_$(or $(SPLIT),dev).csv:/content/cmva/artifacts/router/router_preds_$(or $(SPLIT),dev).csv \
		--upload artifacts/router/router_config.json:/content/cmva/artifacts/router/router_config.json \
		$(foreach u,$(UPLOADS),--upload $(u)) \
		scripts/train_sft.py -- --split $(or $(SPLIT),dev) $(ARGS)

# P8 DPO on Colab (D-055): make colab-dpo GPU=A100 ARGS="--generate dev_dpo"
colab-dpo: ## P8: DPO from sft2 on MIC counterfactual revisions, then generate per checkpoint on the VM
	$(PY) tools/colab_job.py $(GPU_FLAG) --pip vllm --pip peft --pip-uninstall torchao --no-models \
		--upload data/eval/eval_set$(if $(filter dev,$(or $(SPLIT),dev)),_dev,)_v1.csv:/content/cmva/data/eval/eval_set$(if $(filter dev,$(or $(SPLIT),dev)),_dev,)_v1.csv \
		--upload artifacts/router/router_preds_$(or $(SPLIT),dev).csv:/content/cmva/artifacts/router/router_preds_$(or $(SPLIT),dev).csv \
		--upload artifacts/router/router_config.json:/content/cmva/artifacts/router/router_config.json \
		--upload artifacts/sft2/adapter.zip:/content/cmva/artifacts/sft2/adapter.zip \
		$(foreach u,$(UPLOADS),--upload $(u)) \
		scripts/train_dpo.py -- --split $(or $(SPLIT),dev) $(ARGS)

colab-judge: ## D-057: independent LLM judge (Qwen2.5-14B-Instruct) over artifacts/eval/llm_judge_prompts.jsonl
	$(PY) tools/colab_job.py $(GPU_FLAG) --pip vllm --no-models \
		--upload artifacts/eval/llm_judge_prompts.jsonl:/content/cmva/artifacts/eval/llm_judge_prompts.jsonl \
		scripts/llm_judge.py -- run $(ARGS)

# P6 report (ACL LaTeX). Upload build/cmva_router_acl.zip to Overleaf: New Project -> Upload Project.
report-zip: ## zip docs/report/acl (main.tex, style, bib, figures) for Overleaf -> build/cmva_router_acl.zip
	mkdir -p build && rm -f build/cmva_router_acl.zip
	cd docs/report/acl && zip -qr ../../../build/cmva_router_acl.zip main.tex references.bib acl.sty acl_natbib.bst figures README.md
	@echo build/cmva_router_acl.zip

report-pdf: ## compile the ACL report locally (needs pdflatex + bibtex) -> docs/report/acl/main.pdf
	cd docs/report/acl && pdflatex -interaction=nonstopmode main >/dev/null && bibtex main >/dev/null && pdflatex -interaction=nonstopmode main >/dev/null && pdflatex -interaction=nonstopmode main >/dev/null
	@echo docs/report/acl/main.pdf
