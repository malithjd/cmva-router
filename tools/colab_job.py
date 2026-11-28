"""Run a repo script on a Colab GPU from your local terminal, using Google's official Colab CLI.

Flow: zip the code -> `colab new` (GPU VM) -> `colab upload` code + data -> `colab exec` (install, check the
GPU, run, zip the outputs) -> `colab download` -> unpack into artifacts/ and reports/ -> `colab stop`.

A dropped connection (laptop sleep, Wi-Fi) does not lose the job: the script keeps running on the VM, which then
holds its outputs for --hold seconds; this tool reconnects, collects them and stops the VM (D-023).

Requirements: `pip install google-colab-cli` (Linux/macOS; on Windows run this inside WSL) and the CLI's
auth set up (see https://github.com/googlecolab/google-colab-cli). Check your balance with `colab usage`.

GPU choice: --gpu flag > COLAB_GPU (shell or .env) > L4. Allowed: T4, L4, A100, G4, none (CPU).
The setup step checks that the GPU Colab assigned is the one requested and stops the job if it is not.

  python tools/colab_job.py --smoke                                   # CPU, baselines only, ~minutes
  python tools/colab_job.py --gpu A100 scripts/train_router.py
  python tools/colab_job.py --gpu A100 scripts/train_reward.py -- --set reward.epochs=4
  python tools/colab_job.py --gpu A100 --no-models scripts/train_router.py   # skip downloading weights
  python tools/colab_job.py --gpu A100 --pip vllm --upload data/eval/eval_set_dev_v1.csv:/content/cmva/data/eval/eval_set_dev_v1.csv \
      scripts/generate.py -- --name pilot --split dev                        # extra package + extra file
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
import time
import zipfile
from collections.abc import Mapping
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build" / "colab"
INCLUDE = ["src", "scripts", "configs", "requirements.txt", "pyproject.toml"]
REMOTE_REPO, REMOTE_DATA = "/content/cmva", "/content/MIC_dataset_processed.csv"
REMOTE_OUT, REMOTE_LOG = "/content/out.zip", "/content/cmva_run.log"
REMOTE_DONE = "/content/cmva_run.done"            # written when the script ends; holds its exit code
REMOTE_COLLECTED = "/content/cmva_collected"      # uploaded by this tool once the outputs are safely local

DEFAULT_GPU = "L4"
# GPU type -> text that torch.cuda.get_device_name(0) must contain. A100 and L4 were measured with
# tools/colab_gpucheck.sh (D-021). None = not measured yet: the job only requires that it is none of the others.
GPU_MARKERS: dict[str, str | None] = {"T4": "T4", "L4": "L4", "A100": "A100", "G4": None}
CPU_NAMES = ("NONE", "CPU")
STEP_OK = "CMVA_STEP_OK"      # each remote step prints "<STEP_OK> <step>" last; no such line = the step did not finish
STEP_FAILED = "CMVA_STEP_FAILED"


def done_line(step: str) -> str:
    """Python statement that prints the step marker. The marker is assembled at run time: a notebook traceback
    echoes the failing cell's source, so the literal marker must never appear in the code we send."""
    head, tail = STEP_OK.rsplit("_", 1)
    return f'print("{head}" + "_{tail} {step}", flush=True)'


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
        if "Connection was lost" in line:      # the client prints this and then never exits (D-045): fail now
            p.kill()
            p.wait()
            raise ConnectionError(f"connection lost during: {' '.join(cmd)}")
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


CHUNK_BYTES = 40_000_000     # Colab's upload endpoint refused a 167 MB file with 400 Bad Request (D-050)


def staged_uploads(pairs: list[str], chunk_bytes: int = CHUNK_BYTES) -> list[tuple[str, str, str]]:
    """'LOCAL:REMOTE' -> [(local part, staging path, final path)]. Files are uploaded flat into /content and moved into
    place by the setup step, because the target folders do not exist on a fresh VM. A file larger than `chunk_bytes`
    is split into parts (written under build/colab/chunks/) that the setup step concatenates in order."""
    out = []
    for k, pair in enumerate(pairs):
        local, remote = pair.split(":", 1)
        path = Path(local)
        if not path.exists() or path.stat().st_size <= chunk_bytes:
            out.append((local, f"/content/_upload_{k}", remote))
            continue
        chunks = BUILD / "chunks"
        chunks.mkdir(parents=True, exist_ok=True)
        with open(path, "rb") as f:
            for n, block in enumerate(iter(lambda: f.read(chunk_bytes), b"")):
                part = chunks / f"{path.name}.part{n:03d}"
                part.write_bytes(block)
                out.append((str(part), f"/content/_upload_{k}_p{n:03d}", remote))
    return out


def remote_code_setup(gpu: str | None, extra_pip: list[str] | None = None, moves: list[tuple[str, str]] | None = None,
                      uninstall: list[str] | None = None) -> str:
    """Unpack, move uploaded extras into place, install (requirements + `extra_pip`), print versions, and stop the
    job if the assigned GPU is not the requested one."""
    marker = GPU_MARKERS[gpu] if gpu else None
    others = sorted(m for g, m in GPU_MARKERS.items() if m and g != gpu) if gpu else []
    return f"""
import os, subprocess, sys, zipfile
os.makedirs("{REMOTE_REPO}", exist_ok=True)
zipfile.ZipFile("/content/cmva_src.zip").extractall("{REMOTE_REPO}")
groups = {{}}
for staged, final in {list(moves or [])!r}:
    groups.setdefault(final, []).append(staged)
for final, parts in groups.items():
    os.makedirs(os.path.dirname(final), exist_ok=True)
    if len(parts) == 1:
        os.replace(parts[0], final)
    else:                                       # a large file uploaded in parts
        with open(final, "wb") as out:
            for part in parts:
                with open(part, "rb") as f:
                    out.write(f.read())
                os.remove(part)
    print("placed", final, f"({{len(parts)}} part(s))")
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "{REMOTE_REPO}/requirements.txt"],
                   capture_output=True, text=True)
print(r.stdout[-2000:], r.stderr[-2000:])
assert r.returncode == 0, "pip install failed"
extra = {list(extra_pip or [])!r}
if extra:
    r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", *extra], capture_output=True, text=True)
    print(r.stdout[-2000:], r.stderr[-3000:])
    assert r.returncode == 0, "pip install of extra packages failed"
remove = {list(uninstall or [])!r}
if remove:            # e.g. Colab's preinstalled torchao is too old for peft and is not used here (D-045)
    r = subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", *remove], capture_output=True, text=True)
    print(r.stdout[-1000:], r.stderr[-1000:])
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


def remote_code_run(script: str, args: list[str], with_models: bool, hold_s: float) -> str:
    """One cell: run the script, zip its outputs, write the done file, then keep the kernel busy until the outputs
    have been collected (or `hold_s` passes). A busy kernel keeps the VM; an idle one is released by Colab within
    minutes, which is how a dropped connection used to lose a finished job."""
    head, tail = STEP_FAILED.rsplit("_", 1)
    return f"""
import os, subprocess, sys, time, zipfile
root, done, flag, out = "{REMOTE_REPO}", "{REMOTE_DONE}", "{REMOTE_COLLECTED}", "{REMOTE_OUT}"
for f in (done, flag, out):
    if os.path.exists(f):
        os.remove(f)
env = dict(os.environ, CMVA_DATA_CSV="{REMOTE_DATA}", CMVA_ARTIFACTS=root + "/artifacts",
           CMVA_REPORTS=root + "/reports", PYTHONUNBUFFERED="1")
p = subprocess.Popen([sys.executable, "{script}", *{args!r}], cwd=root, env=env,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
with open("{REMOTE_LOG}", "w") as log:
    for line in p.stdout:
        print(line, end="", flush=True)
        log.write(line)
        log.flush()
code = p.wait()
if code == 0:
    with zipfile.ZipFile(out + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        for top in ("artifacts", "reports"):
            for d, _, files in os.walk(os.path.join(root, top)):
                if not {with_models} and os.sep + "model" in d + os.sep:
                    continue
                for f in files:
                    full = os.path.join(d, f)
                    z.write(full, os.path.relpath(full, root))
    os.replace(out + ".tmp", out)
    print("packed", os.path.getsize(out) // 1_000_000, "MB", flush=True)
with open(done + ".tmp", "w") as f:
    f.write(str(code))
os.replace(done + ".tmp", done)
if code != 0:
    print("{head}" + "_{tail} run exit=" + str(code), flush=True)
else:
    {done_line("run")}
    t0, beat = time.time(), 0
    while not os.path.exists(flag) and time.time() - t0 < {float(hold_s)}:
        time.sleep(5)
        if time.time() - t0 >= beat + 60:
            beat += 60
            print("holding the VM until the outputs are collected", flush=True)
    print("released", flush=True)
"""


def start_run(session: str, code: str, timeout: float) -> tuple[str, subprocess.Popen]:
    """Send the run cell and follow its output. Status: 'ok' (script finished, outputs packed), 'failed' (script
    or cell failed), or 'lost' (the connection dropped; the cell keeps running on the VM)."""
    cmd = ["colab", "exec", "-s", session, "--timeout", str(timeout)]
    print("$", " ".join(cmd), flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    p.stdin.write(code)
    p.stdin.close()
    for line in p.stdout:
        print(line, end="", flush=True)
        text = line.strip()
        if text == f"{STEP_OK} run":
            return "ok", p
        if text.startswith(f"{STEP_FAILED} run"):
            return "failed", p
        if "Connection was lost" in text:      # seen live: the client prints this and then never exits (D-045)
            p.kill()
            return "lost", p
    # No marker. `colab exec` exits 0 when the cell raised, and non-zero when it lost the VM or timed out.
    return ("failed" if p.wait() == 0 else "lost"), p


def fetch(session: str, remote: str, local: Path) -> bool:
    """Quiet `colab download`; False if the file is not there yet or the network is down."""
    local.unlink(missing_ok=True)
    r = subprocess.run(["colab", "download", "-s", session, remote, str(local)], capture_output=True, text=True)
    return r.returncode == 0 and local.exists()


def wait_for_done(session: str, max_wait: float, poll: float = 30.0, sleep=None, clock=time.time,
                  not_started_after: int = 3) -> int | None:
    """After a lost connection: poll the VM for the done file and return the script's exit code. Returns None if the
    run cell never started (no run log after `not_started_after` polls): the connection dropped while sending it."""
    sleep = sleep or time.sleep
    local, log_local, t0, started, polls = BUILD / f"done_{session}.txt", BUILD / f"runlog_{session}.txt", clock(), False, 0
    while clock() - t0 < max_wait:
        if fetch(session, REMOTE_DONE, local):
            try:
                return int(local.read_text().strip())
            except ValueError:
                pass                                   # partial or unexpected content: not done yet
        if not started:
            started = fetch(session, REMOTE_LOG, log_local)
            polls += 1
            if not started and polls >= not_started_after:
                return None
        sleep(poll)
    raise TimeoutError(f"no result from session {session} after {max_wait:.0f} s; check `colab sessions`")


def retry(fn, tries: int = 5, wait: float = 30.0):
    """Call `fn` until it stops raising CalledProcessError (network blips), at most `tries` times."""
    for k in range(tries):
        try:
            return fn()
        except subprocess.CalledProcessError:
            if k == tries - 1:
                raise
            print(f"  failed, retrying in {wait:.0f} s ({k + 1}/{tries})", flush=True)
            time.sleep(wait)


def collect(session: str) -> None:
    """Download and unpack the outputs, then tell the VM it may stop holding."""
    local_zip = BUILD / f"out_{session}.zip"
    retry(lambda: sh(["colab", "download", "-s", session, REMOTE_OUT, str(local_zip)]))
    with zipfile.ZipFile(local_zip) as z:
        z.extractall(ROOT)
    print(f"outputs unpacked into {ROOT / 'artifacts'} and {ROOT / 'reports'}")
    flag = BUILD / "collected.flag"
    flag.write_text(session)
    retry(lambda: sh(["colab", "upload", "-s", session, str(flag), REMOTE_COLLECTED]))


def stop_session(session: str) -> bool:
    """`colab stop` with retries: a VM left running burns compute units."""
    try:
        retry(lambda: sh(["colab", "stop", "-s", session]))
        return True
    except subprocess.CalledProcessError:
        print(f"WARNING: could not stop session {session}. Run `colab stop -s {session}` and check `colab sessions`.")
        return False


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?", help="repo-relative script, e.g. scripts/train_router.py")
    ap.add_argument("script_args", nargs=argparse.REMAINDER, help="args after -- go to the script")
    ap.add_argument("--gpu", default=None, help="T4 | L4 | A100 | G4 | none (CPU). Default: COLAB_GPU, else L4")
    ap.add_argument("--data", default=str(ROOT / "data/processed/MIC_dataset_processed.csv"))
    ap.add_argument("--upload", action="append", default=[], metavar="LOCAL:REMOTE",
                    help="extra file to upload; repeat the flag for several files")
    ap.add_argument("--pip", action="append", default=[], metavar="PACKAGE",
                    help="extra package to install on the VM (e.g. vllm); repeat the flag for several")
    ap.add_argument("--pip-uninstall", action="append", default=[], metavar="PACKAGE",
                    help="package to remove from the VM before running (repeat the flag for several)")
    ap.add_argument("--no-models", action="store_true", help="don't download model weights")
    ap.add_argument("--keep", action="store_true", help="keep the VM running afterwards")
    ap.add_argument("--smoke", action="store_true", help="CPU run of train_router.py --baselines-only")
    ap.add_argument("--exec-timeout", type=float, default=1800.0,
                    help="seconds a remote step may stay silent before `colab exec` gives up (the CLI default is 30)")
    ap.add_argument("--hold", type=float, default=1800.0,
                    help="seconds the VM keeps a finished job's outputs while waiting to be collected")
    ap.add_argument("--max-wait", type=float, default=6 * 3600.0,
                    help="after a lost connection: seconds to keep trying to reach the VM for the result")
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
    client = None
    sh(["colab", "new", "-s", session] + (["--gpu", a.gpu] if a.gpu else []))
    try:
        sh(["colab", "upload", "-s", session, str(src), "/content/cmva_src.zip"])
        sh(["colab", "upload", "-s", session, a.data, REMOTE_DATA])
        extras = staged_uploads(a.upload)
        for local, staged, _ in extras:
            sh(["colab", "upload", "-s", session, local, staged])
        sh(["colab", "exec", "-s", session, "--timeout", str(a.exec_timeout)],
           stdin=remote_code_setup(a.gpu, a.pip, [(s, f) for _, s, f in extras], a.pip_uninstall), expect=f"{STEP_OK} setup")
        code = remote_code_run(a.script, a.script_args, not a.no_models, a.hold)
        status, client = start_run(session, code, a.exec_timeout)
        resends = 0
        while status == "lost":
            print(f"connection to {session} lost; checking whether the job is running on the VM...", flush=True)
            done = wait_for_done(session, a.max_wait)
            if done is None and resends < 2:
                resends += 1
                print(f"the run cell never started; sending it again ({resends}/2)", flush=True)
                status, client = start_run(session, code, a.exec_timeout)
                continue
            if done is None:
                raise RuntimeError("the run cell could not be started on the VM")
            status = "ok" if done == 0 else "failed"
            if status == "failed" and fetch(session, REMOTE_LOG, BUILD / f"run_{session}.log"):
                print("".join((BUILD / f"run_{session}.log").read_text().splitlines(keepends=True)[-40:]))
        if status == "failed":
            raise RuntimeError("remote script failed; see the output above")
        collect(session)
        try:
            sh(["colab", "log", "-s", session, "-o", str(BUILD / f"log_{session}.ipynb")])
        except subprocess.CalledProcessError as e:
            print(f"warning: could not export the session log ({e})")
    finally:
        if client is not None and client.poll() is None:
            client.kill()
        if not a.keep:
            stop_session(session)


def main(argv: list[str] | None = None) -> None:
    load_env()
    a = parse_args(argv)
    if shutil.which("colab") is None:
        sys.exit("`colab` not found. Install the Colab CLI: pip install google-colab-cli (Linux/macOS/WSL).")
    if not Path(a.data).exists():
        sys.exit(f"data file not found: {a.data}")
    missing = [pair.split(":", 1)[0] for pair in a.upload if not Path(pair.split(":", 1)[0]).exists()]
    if missing:
        sys.exit(f"--upload file(s) not found: {missing}")
    run_job(a, "cmva-" + dt.datetime.now().strftime("%m%d-%H%M%S"))


if __name__ == "__main__":
    main()
