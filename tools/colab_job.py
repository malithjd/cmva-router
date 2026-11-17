"""Run a repo script on a Colab GPU from your local terminal, using Google's official Colab CLI.

Flow: zip the code -> `colab new` (GPU VM) -> `colab upload` code + data -> `colab exec` (install, run)
-> zip outputs on the VM -> `colab download` -> unpack into artifacts/ and reports/ -> `colab stop`.

Requirements: `pip install google-colab-cli` (Linux/macOS; on Windows run this inside WSL) and the CLI's
auth set up (see https://github.com/googlecolab/google-colab-cli). Check your balance with `colab usage`.

!! Written against the CLI's documented commands but NOT yet run against a live Colab account.
!! Run the smoke job first:  python tools/colab_job.py --smoke

  python tools/colab_job.py --smoke                                   # CPU, baselines only, ~minutes
  python tools/colab_job.py --gpu L4 scripts/train_router.py
  python tools/colab_job.py --gpu L4 scripts/train_reward.py -- --set reward.epochs=4
  python tools/colab_job.py --gpu L4 --no-models scripts/train_router.py   # skip downloading weights
"""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build" / "colab"
INCLUDE = ["src", "scripts", "configs", "requirements.txt", "pyproject.toml"]
REMOTE_REPO, REMOTE_DATA = "/content/cmva", "/content/MIC_dataset_processed.csv"


def sh(cmd: list[str], stdin: str | None = None) -> None:
    print("$", " ".join(cmd), flush=True)
    subprocess.run(cmd, input=stdin, text=True, check=True)


def bundle() -> Path:
    BUILD.mkdir(parents=True, exist_ok=True)
    path = BUILD / "cmva_src.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for item in INCLUDE:
            p = ROOT / item
            files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file() and "__pycache__" not in f.parts]
            for f in files:
                z.write(f, f.relative_to(ROOT))
    return path


def remote_code_setup() -> str:
    return f"""
import os, subprocess, sys, zipfile
os.makedirs("{REMOTE_REPO}", exist_ok=True)
zipfile.ZipFile("/content/cmva_src.zip").extractall("{REMOTE_REPO}")
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "{REMOTE_REPO}/requirements.txt"],
                   capture_output=True, text=True)
print(r.stdout[-2000:], r.stderr[-2000:])
assert r.returncode == 0, "pip install failed"
import torch; print("torch", torch.__version__, "| cuda:", torch.cuda.is_available(),
                    torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
"""


def remote_code_run(script: str, args: list[str]) -> str:
    return f"""
import os, subprocess, sys
env = dict(os.environ, CMVA_DATA_CSV="{REMOTE_DATA}", CMVA_ARTIFACTS="{REMOTE_REPO}/artifacts",
           CMVA_REPORTS="{REMOTE_REPO}/reports", PYTHONUNBUFFERED="1")
p = subprocess.Popen([sys.executable, "{script}", *{args!r}], cwd="{REMOTE_REPO}", env=env,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    print(line, end="", flush=True)
p.wait()
if p.returncode != 0:
    raise RuntimeError(f"remote script failed with exit code {{p.returncode}}")
"""


def remote_code_pack(with_models: bool) -> str:
    return f"""
import os, zipfile
root = "{REMOTE_REPO}"
with zipfile.ZipFile("/content/out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for top in ("artifacts", "reports"):
        for d, _, files in os.walk(os.path.join(root, top)):
            if not {with_models} and os.sep + "model" in d + os.sep:
                continue
            for f in files:
                full = os.path.join(d, f)
                z.write(full, os.path.relpath(full, root))
print("packed", os.path.getsize("/content/out.zip") // 1_000_000, "MB")
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?", help="repo-relative script, e.g. scripts/train_router.py")
    ap.add_argument("script_args", nargs=argparse.REMAINDER, help="args after -- go to the script")
    ap.add_argument("--gpu", default="L4", help="T4 | L4 | A100 | G4 | H100 | none (CPU)")
    ap.add_argument("--data", default=str(ROOT / "data/processed/MIC_dataset_processed.csv"))
    ap.add_argument("--upload", nargs="*", default=[], metavar="LOCAL:REMOTE", help="extra files to upload")
    ap.add_argument("--no-models", action="store_true", help="don't download model weights")
    ap.add_argument("--keep", action="store_true", help="keep the VM running afterwards")
    ap.add_argument("--smoke", action="store_true", help="CPU run of train_router.py --baselines-only")
    a = ap.parse_args(argv)
    if a.smoke:
        a.gpu, a.script, a.script_args, a.no_models = "none", "scripts/train_router.py", ["--baselines-only"], True
    if not a.script:
        ap.error("script is required (or use --smoke)")
    if shutil.which("colab") is None:
        sys.exit("`colab` not found. Install the Colab CLI: pip install google-colab-cli (Linux/macOS/WSL).")
    if not Path(a.data).exists():
        sys.exit(f"data file not found: {a.data}")
    args = [x for x in a.script_args if x != "--"]

    session = "cmva-" + dt.datetime.now().strftime("%m%d-%H%M%S")
    src = bundle()
    sh(["colab", "new", "-s", session] + ([] if a.gpu.lower() == "none" else ["--gpu", a.gpu]))
    try:
        sh(["colab", "upload", "-s", session, str(src), "/content/cmva_src.zip"])
        sh(["colab", "upload", "-s", session, a.data, REMOTE_DATA])
        for pair in a.upload:
            local, remote = pair.split(":", 1)
            sh(["colab", "upload", "-s", session, local, remote])
        sh(["colab", "exec", "-s", session], stdin=remote_code_setup())
        sh(["colab", "exec", "-s", session], stdin=remote_code_run(a.script, args))
        sh(["colab", "exec", "-s", session], stdin=remote_code_pack(not a.no_models))
        local_zip = BUILD / f"out_{session}.zip"
        sh(["colab", "download", "-s", session, "/content/out.zip", str(local_zip)])
        with zipfile.ZipFile(local_zip) as z:
            z.extractall(ROOT)
        print(f"outputs unpacked into {ROOT / 'artifacts'} and {ROOT / 'reports'}")
        sh(["colab", "log", "-s", session, "-o", str(BUILD / f"log_{session}.ipynb")])
    finally:
        if not a.keep:
            sh(["colab", "stop", "-s", session])


if __name__ == "__main__":
    main()
