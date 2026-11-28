"""P8 — DPO on MIC's counterfactual revisions, starting from sft2 (D-055). Trains a fresh LoRA on top of the merged
sft2 weights, saves one adapter per checkpoint, then (with --generate) merges each checkpoint and generates the probe
and headline configs with vLLM on the VM.

  python scripts/train_dpo.py --generate dev_dpo                    # train, then dev generations per checkpoint
  python scripts/train_dpo.py --checkpoint artifacts/dpo/ck1.zip --split test --generate test_dpo --repeats 2
  python scripts/train_dpo.py --checkpoint ck0=artifacts/dpo/ck0.zip ck1=... --generate dev_dpo   # -> dev_dpo_ck0, ...
  python scripts/train_dpo.py --set dpo.max_pairs=40 dpo.batch_size=2 dpo.log_every=1 --generate dpo_smoke --limit 10
"""

import argparse
import gc
import subprocess
import sys
import zipfile
from pathlib import Path

import torch

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.report import write_report
from cmva.generation.dpo import build_pairs, pair_batches, train_dpo
from cmva.generation.prompts import PromptSet
from cmva.generation.sft import copy_support_files, load_causal_lm, load_tokenizer, tokenize
from cmva.utils import get_logger, save_json, set_seed


def unpack(path: Path) -> Path:
    """An adapter given as a directory or a .zip (uploaded to the VM as one file) -> its directory."""
    if path.suffix != ".zip":
        return path
    target = path.with_suffix("")
    zipfile.ZipFile(path).extractall(target)
    return target if (target / "adapter_config.json").exists() else next(target.rglob("adapter_config.json")).parent


def checkpoint_specs(specs: list[str]) -> dict:
    """["TAG=PATH", ...] -> {TAG: adapter dir}; a single untagged PATH -> {None: dir} (run named by --generate)."""
    if len(specs) == 1 and "=" not in specs[0]:
        return {None: unpack(resolve(specs[0]))}
    if any("=" not in s for s in specs):
        raise SystemExit("--checkpoint: tag every adapter (TAG=PATH) when giving more than one")
    return {t: unpack(resolve(p)) for t, p in (s.split("=", 1) for s in specs)}


def merged_sft(base_model: str, sft_adapter: Path, dtype):
    from peft import PeftModel
    return PeftModel.from_pretrained(load_causal_lm(base_model, dtype), sft_adapter).merge_and_unload()


def free(device):
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--generate", default=None, metavar="NAME", help="generate per checkpoint into runs/NAME_ck<k>.jsonl")
    ap.add_argument("--checkpoint", nargs="+", default=None, metavar="[TAG=]PATH",
                    help="skip training: generate from these DPO adapters (dir or .zip); untagged = one run named NAME")
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--configs", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--backend", default="vllm", choices=["vllm", "mock"])
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("prompts", "sft", "dpo", overrides=args.set), get_logger()
    sc, dc, values, seed = cfg["sft"], cfg["dpo"], cfg["values"], cfg["seed"]
    set_seed(seed)
    out = resolve(cfg["paths"]["artifacts"]) / dc["out_subdir"]
    out.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dtype = torch.bfloat16 if device.type == "cuda" else torch.float32
    tok = load_tokenizer(sc["base_model"])
    sft_adapter = unpack(resolve(dc["sft_adapter"]))

    if args.checkpoint:
        adapters = checkpoint_specs(args.checkpoint)
    else:
        from peft import LoraConfig, get_peft_model
        ps = PromptSet.from_config(cfg, dc["prompt_version"])
        rows = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
        pairs = {"train": build_pairs(rows[rows["split"] == "train"], values, ps, int(dc["max_pairs_per_q"]), int(dc["max_pairs"]), seed),
                 "dev": build_pairs(rows[rows["split"] == "dev"], values, ps, 1, int(dc["dev_pairs"]) // 2, seed)}
        enc = {s: ([tokenize(tok, r.system, r.Q, r.chosen, int(dc["max_len"])) for r in p.itertuples()],
                   [tokenize(tok, r.system, r.Q, r.rejected, int(dc["max_len"])) for r in p.itertuples()]) for s, p in pairs.items()}
        log.info(f"preference examples: train {len(pairs['train']):,} ({pairs['train']['Q'].nunique():,} questions) | dev {len(pairs['dev']):,}")
        pad = tok.pad_token_id
        train_b = pair_batches(*enc["train"], int(dc["batch_size"]), pad, True, seed)
        dev_b = pair_batches(*enc["dev"], int(dc["batch_size"]), pad, False, seed)
        model = merged_sft(sc["base_model"], sft_adapter, dtype).to(device)
        if device.type == "cuda":
            model.gradient_checkpointing_enable()
            model.enable_input_require_grads()
        lc = dc["lora"]
        model = get_peft_model(model, LoraConfig(r=int(lc["r"]), lora_alpha=int(lc["alpha"]), lora_dropout=float(lc["dropout"]),
                                                 target_modules=sc["lora"]["target_regex"], task_type="CAUSAL_LM"))
        adapters = {}

        def save(k, step):
            path = out / f"ck{k}"
            model.save_pretrained(path)
            adapters[f"ck{k}"] = path

        hist = train_dpo(model, train_b, dev_b, dc, device, log.info, save)
        hist.to_csv(out / "history.csv", index=False)
        meta = {"sft_adapter": str(dc["sft_adapter"]), "train_examples": len(pairs["train"]), "dev_examples": len(pairs["dev"]),
                "device": torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu", "precision": str(dtype).replace("torch.", "")}
        save_json({**meta, "dpo": dc}, out / "dpo_config.json")
        write_report(f"dpo_train{'_' + args.generate if args.generate else ''}", [("DPO checkpoints (held-out dev pairs)", hist)],
                     cfg["paths"]["reports"], meta)
        del model
        free(device)

    if not args.generate:
        return
    from peft import PeftModel
    merged = Path(sc["merged_dir"]) if Path(sc["merged_dir"]).is_absolute() else resolve(sc["merged_dir"])
    base_dir = Path(sc["base_model"])
    if not base_dir.is_dir():
        from huggingface_hub import snapshot_download
        base_dir = Path(snapshot_download(sc["base_model"], allow_patterns=["*.json", "*.jinja", "*.txt", "*.model"]))
    srv = sc["serve"]
    for tag, adapter in adapters.items():
        m = PeftModel.from_pretrained(merged_sft(sc["base_model"], sft_adapter, dtype), adapter).merge_and_unload()
        m.save_pretrained(merged)
        tok.save_pretrained(merged)
        copy_support_files(base_dir, merged)
        del m
        free(device)
        stem = args.generate if tag is None else f"{args.generate}_{tag}"
        names = [stem] if args.repeats == 1 else [f"{stem}_{chr(97 + k)}" for k in range(args.repeats)]
        for name in names:
            cmd = [sys.executable, str(Path(__file__).with_name("generate.py")), "--name", name, "--split", args.split,
                   "--backend", args.backend, "--model", str(merged), "--configs", args.configs or dc["gen_configs"],
                   "--prompt-version", dc["prompt_version"], *(["--limit", str(args.limit)] if args.limit else []),
                   "--set", *args.set, "generator.latency_sample=0", f"generator.vllm.tokenizer_mode={srv['tokenizer_mode']}",
                   f"generator.vllm.config_format={srv['config_format']}", f"generator.vllm.load_format={srv['load_format']}"]
            log.info("$ " + " ".join(cmd))
            if subprocess.run(cmd).returncode != 0:     # keep the job alive so the trained adapters are still collected
                (out / "generation_failed.txt").write_text(" ".join(cmd) + "\n")
                log.error(f"generation failed for {tag}; adapters are in {out}")
                return


if __name__ == "__main__":
    main()
