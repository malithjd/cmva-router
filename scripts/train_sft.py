"""P7 — train the value-conditioned LoRA generator on MIC train revisions (D-044), merge it, and optionally
generate the dev configs with vLLM in the same job (the merged 16 GB model never leaves the VM).

  python scripts/train_sft.py                                  # train -> artifacts/sft/adapter, reports/sft_train.md
  python scripts/train_sft.py --merge --generate dev_sft1      # + merge + dev generations (artifacts/runs/dev_sft1.jsonl)
  python scripts/train_sft.py --set sft.max_train_rows=2000 sft.eval_every=20 --merge --generate sft_smoke --limit 20
"""

import argparse
import gc
import subprocess
import sys
from pathlib import Path

import torch

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.report import write_report
from cmva.generation.prompts import PromptSet
from cmva.generation.sft import (
    batches,
    build_examples,
    copy_support_files,
    load_causal_lm,
    load_tokenizer,
    tokenize,
    train_lora,
)
from cmva.utils import get_logger, save_json, set_seed

SFT_CONFIGS = "B0_no_values,A2_profile_only,A3_router_profile_g17,B1_single_all_values,B2_always_care,B3_router_top1,B4_router_g17"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--merge", action="store_true", help="merge the best adapter into the base model (sft.merged_dir)")
    ap.add_argument("--generate", default=None, metavar="NAME", help="after merging, generate the dev configs into runs/NAME.jsonl")
    ap.add_argument("--configs", default=SFT_CONFIGS)
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--adapter", default=None, help="skip training: merge/generate from this saved adapter (directory or .zip)")
    ap.add_argument("--repeats", type=int, default=1, help="generate this many times from one merged model: NAME_a, NAME_b, ...")
    ap.add_argument("--latency", type=int, default=0, help="per-item latency on the first N items (generator.latency_sample)")
    ap.add_argument("--backend", default="vllm", choices=["vllm", "mock"])
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("prompts", "sft", overrides=args.set), get_logger()
    sc, values, seed = cfg["sft"], cfg["values"], cfg["seed"]
    set_seed(seed)
    out = resolve(cfg["paths"]["artifacts"]) / sc["out_subdir"]
    out.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dtype = torch.bfloat16 if device.type == "cuda" else torch.float32
    tok = load_tokenizer(sc["base_model"])

    adapter = Path(args.adapter) if args.adapter else out / "adapter"
    if adapter.suffix == ".zip":                     # uploaded to the VM as one file
        import zipfile
        target = adapter.with_suffix("")
        zipfile.ZipFile(adapter).extractall(target)
        adapter = target if (target / "adapter_config.json").exists() else next(target.rglob("adapter_config.json")).parent
    if not args.adapter:
        from peft import LoraConfig, get_peft_model
        ps = PromptSet.from_config(cfg, sc["prompt_version"])
        rows = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
        ex = {s: build_examples(rows[rows["split"] == s], values, ps, sc["tag_dropout"] if s == "train" else 0.0, seed)
              for s in ("train", "dev")}
        if sc.get("max_train_rows"):
            ex["train"] = ex["train"].sample(n=min(int(sc["max_train_rows"]), len(ex["train"])), random_state=seed)
        ex["dev"] = ex["dev"].sample(n=min(int(sc["dev_eval_rows"]), len(ex["dev"])), random_state=seed)
        enc = {s: [tokenize(tok, r.system, r.Q, r.answer, int(sc["max_len"])) for r in e.itertuples()] for s, e in ex.items()}
        log.info(f"examples: train {len(enc['train']):,} (no tags {int((ex['train']['tags'].str.len() == 0).sum()):,}) | dev {len(enc['dev']):,}"
                 f" | mean tokens {sum(len(x) for x, _ in enc['train']) / len(enc['train']):.0f}")
        pad = tok.pad_token_id
        train_b = batches(enc["train"], int(sc["batch_size"]), pad, True, seed)
        dev_b = batches(enc["dev"], int(sc["batch_size"]), pad, False, seed)
        model = load_causal_lm(sc["base_model"], dtype).to(device)
        if device.type == "cuda":
            model.gradient_checkpointing_enable()
            model.enable_input_require_grads()
        lc = sc["lora"]
        model = get_peft_model(model, LoraConfig(r=int(lc["r"]), lora_alpha=int(lc["alpha"]), lora_dropout=float(lc["dropout"]),
                                                 target_modules=lc["target_regex"], task_type="CAUSAL_LM"))
        n_train = sum(p.numel() for p in model.parameters() if p.requires_grad)
        log.info(f"device {device} | LoRA parameters {n_train:,} | batches {len(train_b)} x {sc['batch_size']} (accum {sc['grad_accum']})")
        best_state, hist = train_lora(model, train_b, dev_b, sc, device, log.info)
        model.load_state_dict(best_state, strict=False)
        model.save_pretrained(adapter)
        tok.save_pretrained(adapter)
        hist.to_csv(out / "history.csv", index=False)
        meta = {"base_model": sc["base_model"], "train_examples": len(enc["train"]), "lora_parameters": n_train,
                "best_dev_loss": round(float(hist["dev_loss"].min()), 4), "device": torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu",
                "precision": str(dtype).replace("torch.", ""), "prompt_version": sc["prompt_version"]}
        save_json({**meta, "sft": sc}, out / "sft_config.json")
        write_report(f"sft_train{'_' + args.generate if args.generate else ''}", [("Training history", hist)], cfg["paths"]["reports"], meta)
        del model
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()

    if args.merge or args.generate:
        from peft import PeftModel
        merged = Path(sc["merged_dir"]) if Path(sc["merged_dir"]).is_absolute() else resolve(sc["merged_dir"])
        base = load_causal_lm(sc["base_model"], dtype)
        m = PeftModel.from_pretrained(base, adapter).merge_and_unload()
        m.save_pretrained(merged)
        tok.save_pretrained(merged)
        base_dir = Path(sc["base_model"])
        if not base_dir.is_dir():
            from huggingface_hub import snapshot_download
            base_dir = Path(snapshot_download(sc["base_model"], allow_patterns=["*.json", "*.jinja", "*.txt", "*.model"]))
        log.info(f"merged model saved to {merged} | copied from base: {copy_support_files(base_dir, merged)}")
        del m, base
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()
        if args.generate:
            srv = sc["serve"]
            names = [args.generate] if args.repeats == 1 else [f"{args.generate}_{chr(97 + k)}" for k in range(args.repeats)]
            for name in names:          # repeats: generation is not deterministic (D-037)
                cmd = [sys.executable, str(Path(__file__).with_name("generate.py")), "--name", name, "--split", args.split,
                       "--backend", args.backend, "--model", str(merged), "--configs", args.configs, "--prompt-version", sc["prompt_version"],
                       *(["--limit", str(args.limit)] if args.limit else []), "--set", *args.set, f"generator.latency_sample={args.latency}",
                       f"generator.vllm.tokenizer_mode={srv['tokenizer_mode']}", f"generator.vllm.config_format={srv['config_format']}",
                       f"generator.vllm.load_format={srv['load_format']}"]
                log.info("$ " + " ".join(cmd))
                r = subprocess.run(cmd)
                if r.returncode != 0:      # keep the job alive so the trained adapter is still collected
                    (out / "generation_failed.txt").write_text(f"exit code {r.returncode}\n{' '.join(cmd)}\n")
                    log.error(f"generation failed (exit {r.returncode}); the adapter is in {adapter}. Rerun with --adapter.")
                    break


if __name__ == "__main__":
    main()
