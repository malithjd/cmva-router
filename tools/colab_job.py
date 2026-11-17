"""Run a repo script on a Colab GPU from your local terminal, using Google's official Colab CLI.

Flow: zip the code -> `colab new` (GPU VM) -> `colab upload` code + data -> `colab exec` (install, check the
GPU, run) -> zip outputs on the VM -> `colab download` -> unpack into artifacts/ and reports/ -> `colab stop`.

Requirements: `pip install google-colab-cli` (Linux/macOS; on Windows run this inside WSL) and the CLI's
auth set up (see https://github.com/googlecolab/google-colab-cli). Check your balance with `colab usage`.

GPU choice: --gpu flag > COLAB_GPU (shell or .env) > L4. Allowed: T4, L4, A100, G4, none (CPU).
The setup step checks that the GPU Colab assigned is the one requested and stops the job if it is not.

  python tools/colab_job.py --smoke                                   # CPU, baselines only, ~minutes
  python tools/colab_job.py --gpu A100 scripts/train_router.py
  python tools/colab_job.py --gpu A100 scripts/train_reward.py -- --set reward.epochs=4
  python tools/colab_job.py --gpu A100 --no-models scripts/train_router.py   # skip downloading weights
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
import zipfile
from collections.abc import Mapping
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build" / "colab"
INCLUDE = ["src", "scripts", "configs", "requirements.txt", "pyproject.toml"]
REMOTE_REPO, REMOTE_DATA = "/content/cmva", "/content/MIC_dataset_processed.csv"

DEFAULT_GPU = "L4"
# GPU type -> text that torch.cuda.get_device_name(0) must contain. A100 and L4 were measured with
# tools/colab_gpucheck.sh (D-021). None = not measured yet: the job only requires that it is none of the others.
GPU_MARKERS: dict[str, str | None] = {"T4": "T4", "L4": "L4", "A100": "A100", "G4": None}
CPU_NAMES = ("NONE", "CPU")
STEP_OK = "CMVA_STEP_OK"      # each remote step prints "<STEP_OK> <step>" last; no such line = the step did not finish


def done_line(step: str) -> str:
    """Python statement that prints the step marker. The marker is assembled at run time: a notebook traceback
    echoes the failing cell's source, so the literal marker must never appear in the code we send."""
    head, tail = STEP_OK.rsplit("_", 1)
    return f'print("{head}" + "_{tail} {step}")'


def default_gpu(env: Mapping[str, str] | None = None) -> str:
    """Default for --gpu: COLAB_GPU from the shell or .env, else L4."""
    env = os.environ if env is None else env
    return env.get("COLAB_GPU") or DEFAULT_GPU


def normalize_gpu(name: str) -> str | None:
    """'a100' -> 'A100'; 'none' -> None (CPU runtime). Unknown names are rejected here because the Colab CLI
    silently turns them into an A100. H100 is not available on this account."""
    key = name.strip().upper()
    if key in CPU_NAMES:
        return None
    if key not in GPU_MARKERS:
        raise ValueError(f"unknown GPU {name!r}: choose one of {', '.join(GPU_MARKERS)} or none")
    return key


def load_env() -> None:
    """Read .env so COLAB_GPU set there counts (real environment variables win)."""
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=False)


def sh(cmd: list[str], stdin: str | None = None, expect: str | None = None) -> str:
    """Run a command, echo its output live and return it. Fails on a non-zero exit code, or if no output line
    equals `expect` (`colab exec` exits 0 even when the remote code raises)."""
    print("$", " ".join(cmd), flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if stdin is not None:
        p.stdin.write(stdin)
        p.stdin.close()
    lines = []
    for line in p.stdout:
        print(line, end="", flush=True)
        lines.append(line)
    code = p.wait()
    if code != 0:
        raise subprocess.CalledProcessError(code, cmd)
    out = "".join(lines)
    if expect and not any(line.strip() == expect for line in lines):
        raise RuntimeError(f"remote step did not finish: no line {expect!r} in the output above")
    return out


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


def remote_code_setup(gpu: str | None) -> str:
    """Unpack, install, print versions, and stop the job if the assigned GPU is not the requested one."""
    marker = GPU_MARKERS[gpu] if gpu else None
    others = sorted(m for g, m in GPU_MARKERS.items() if m and g != gpu) if gpu else []
    return f"""
import os, subprocess, sys, zipfile
os.makedirs("{REMOTE_REPO}", exist_ok=True)
zipfile.ZipFile("/content/cmva_src.zip").extractall("{REMOTE_REPO}")
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "{REMOTE_REPO}/requirements.txt"],
                   capture_output=True, text=True)
print(r.stdout[-2000:], r.stderr[-2000:])
assert r.returncode == 0, "pip install failed"
import pandas, torch, transformers
print("versions | python", sys.version.split()[0], "| torch", torch.__version__,
      "| transformers", transformers.__version__, "| pandas", pandas.__version__)
cuda = torch.cuda.is_available()
name = torch.cuda.get_device_name(0) if cuda else "cpu"
print("device |", name, "| cuda:", cuda, "| bf16:", torch.cuda.is_bf16_supported() if cuda else False)
marker, others = {marker!r}, {others!r}
if {gpu!r}:
    assert cuda, "GPU job but cuda is not available"
    assert marker is None or marker in name, "requested {gpu} but Colab assigned " + name
    assert marker or not any(o in name for o in others), "requested {gpu} but Colab assigned " + name
{done_line("setup")}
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
{done_line("run")}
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
{done_line("pack")}
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?", help="repo-relative script, e.g. scripts/train_router.py")
    ap.add_argument("script_args", nargs=argparse.REMAINDER, help="args after -- go to the script")
    ap.add_argument("--gpu", default=None, help="T4 | L4 | A100 | G4 | none (CPU). Default: COLAB_GPU, else L4")
    ap.add_argument("--data", default=str(ROOT / "data/processed/MIC_dataset_processed.csv"))
    ap.add_argument("--upload", nargs="*", default=[], metavar="LOCAL:REMOTE", help="extra files to upload")
    ap.add_argument("--no-models", action="store_true", help="don't download model weights")
    ap.add_argument("--keep", action="store_true", help="keep the VM running afterwards")
    ap.add_argument("--smoke", action="store_true", help="CPU run of train_router.py --baselines-only")
    ap.add_argument("--exec-timeout", type=float, default=1800.0,
                    help="seconds a remote step may stay silent before `colab exec` gives up (the CLI default is 30)")
    a = ap.parse_args(argv)
    if a.smoke:
        a.gpu, a.script, a.script_args, a.no_models = "none", "scripts/train_router.py", ["--baselines-only"], True
    if not a.script:
        ap.error("script is required (or use --smoke)")
    try:
        a.gpu = normalize_gpu(default_gpu() if a.gpu is None else a.gpu)
    except ValueError as e:
        ap.error(str(e))
    a.script_args = [x for x in a.script_args if x != "--"]
    return a


def run_job(a: argparse.Namespace, session: str) -> None:
    """One job on one fresh VM. The VM is stopped at the end, also when a step fails (unless --keep)."""
    src = bundle()
    exec_cmd = ["colab", "exec", "-s", session, "--timeout", str(a.exec_timeout)]
    sh(["colab", "new", "-s", session] + (["--gpu", a.gpu] if a.gpu else []))
    try:
        sh(["colab", "upload", "-s", session, str(src), "/content/cmva_src.zip"])
        sh(["colab", "upload", "-s", session, a.data, REMOTE_DATA])
        for pair in a.upload:
            local, remote = pair.split(":", 1)
            sh(["colab", "upload", "-s", session, local, remote])
        sh(exec_cmd, stdin=remote_code_setup(a.gpu), expect=f"{STEP_OK} setup")
        sh(exec_cmd, stdin=remote_code_run(a.script, a.script_args), expect=f"{STEP_OK} run")
        sh(exec_cmd, stdin=remote_code_pack(not a.no_models), expect=f"{STEP_OK} pack")
        local_zip = BUILD / f"out_{session}.zip"
        sh(["colab", "download", "-s", session, "/content/out.zip", str(local_zip)])
        with zipfile.ZipFile(local_zip) as z:
            z.extractall(ROOT)
        print(f"outputs unpacked into {ROOT / 'artifacts'} and {ROOT / 'reports'}")
        try:
            sh(["colab", "log", "-s", session, "-o", str(BUILD / f"log_{session}.ipynb")])
        except subprocess.CalledProcessError as e:
            print(f"warning: could not export the session log ({e})")
    finally:
        if not a.keep:
            sh(["colab", "stop", "-s", session])


def main(argv: list[str] | None = None) -> None:
    load_env()
    a = parse_args(argv)
    if shutil.which("colab") is None:
        sys.exit("`colab` not found. Install the Colab CLI: pip install google-colab-cli (Linux/macOS/WSL).")
    if not Path(a.data).exists():
        sys.exit(f"data file not found: {a.data}")
    run_job(a, "cmva-" + dt.datetime.now().strftime("%m%d-%H%M%S"))


if __name__ == "__main__":
    main()
