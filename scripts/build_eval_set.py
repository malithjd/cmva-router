"""Build the frozen generation eval sets (D-016). Run once each; refuses to overwrite.

  python scripts/build_eval_set.py                 # test -> data/eval/eval_set_v1.csv     (final numbers only)
  python scripts/build_eval_set.py --split dev     # dev  -> data/eval/eval_set_dev_v1.csv (tuning G12/G11)
  python scripts/build_eval_set.py --force         # only with a new DECISIONS.md entry
"""

import argparse
import json
from pathlib import Path

import numpy as np

import _bootstrap  # noqa: F401
from cmva.config import load_config
from cmva.data.eval_set import build_eval_set, file_sha256
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.report import write_report
from cmva.utils import get_logger


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--split", choices=["test", "dev"], default="test")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", overrides=args.set), get_logger()
    values, es = cfg["values"], cfg["eval"]["eval_set"]
    dev = args.split == "dev"
    out = Path(cfg["paths"]["eval_set_dev"] if dev else cfg["paths"]["eval_set"])
    size = es["dev_size"] if dev else es["size"]
    floor = es["dev_min_per_value"] if dev else es["min_per_value"]
    if out.exists() and not args.force:
        raise SystemExit(f"{out} exists and is frozen. Use --force only with a DECISIONS.md entry.")

    df = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    ev = build_eval_set(df, values, size, floor, cfg["seed"], split=args.split)
    out.parent.mkdir(parents=True, exist_ok=True)
    ev.to_csv(out, index=False)
    sha = file_sha256(out)
    C = ev[[f"c_{v}" for v in values]].values
    manifest = {"rows": len(ev), "seed": cfg["seed"], "sha256": sha,
                "profile_questions_per_value": dict(zip(values, C.sum(0).astype(int).tolist())),
                "multi_value_share": round(float(ev["multi_value"].mean()), 3),
                "mean_references_per_question": round(float(ev["references"].apply(lambda s: len(json.loads(s))).mean()), 2),
                "mean_rows_per_question": round(float(np.mean(ev["n_rows"])), 2)}
    name, key = ("eval_set_dev_v1", "dev_sha256") if dev else ("eval_set_v1", "sha256")
    write_report(name, [("Manifest", manifest)], cfg["paths"]["reports"], meta={"file": str(out), "split": args.split})
    log.info(f"wrote {out} ({len(ev)} questions). Freeze it: set eval.eval_set.{key}: {sha} in configs/eval.yaml")


if __name__ == "__main__":
    main()
