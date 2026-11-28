"""tools/colab_job.py without a network: GPU choice, the command sequence, failure handling and cleanup."""

import subprocess
import zipfile
from pathlib import Path

import pytest

import colab_job


# ------------------------------------------------------------------------------------------------ GPU choice
def test_default_gpu_prefers_colab_gpu_then_l4():
    assert colab_job.default_gpu({}) == "L4"
    assert colab_job.default_gpu({"COLAB_GPU": ""}) == "L4"
    assert colab_job.default_gpu({"COLAB_GPU": "A100"}) == "A100"


def test_gpu_flag_beats_env(monkeypatch):
    monkeypatch.setenv("COLAB_GPU", "A100")
    assert colab_job.parse_args(["scripts/train_router.py"]).gpu == "A100"
    assert colab_job.parse_args(["--gpu", "t4", "scripts/train_router.py"]).gpu == "T4"
    monkeypatch.delenv("COLAB_GPU")
    assert colab_job.parse_args(["scripts/train_router.py"]).gpu == "L4"


@pytest.mark.parametrize("name", ["H100", "V100", "a-100", ""])
def test_unknown_gpu_is_rejected(name):
    with pytest.raises(ValueError):
        colab_job.normalize_gpu(name)
    with pytest.raises(SystemExit):
        colab_job.parse_args(["--gpu", name, "scripts/train_router.py"])


def test_none_means_cpu_and_smoke_forces_it(monkeypatch):
    monkeypatch.setenv("COLAB_GPU", "A100")
    assert colab_job.normalize_gpu("none") is None and colab_job.normalize_gpu("CPU") is None
    a = colab_job.parse_args(["--smoke"])
    assert a.gpu is None and a.script == "scripts/train_router.py" and a.script_args == ["--baselines-only"] and a.no_models


def test_script_args_after_double_dash():
    a = colab_job.parse_args(["--gpu", "A100", "scripts/train_reward.py", "--", "--set", "reward.epochs=4"])
    assert a.script_args == ["--set", "reward.epochs=4"]


# ------------------------------------------------------------------------------------------------ remote code
def test_setup_code_checks_the_assigned_gpu():
    gpu_code, cpu_code = colab_job.remote_code_setup("A100"), colab_job.remote_code_setup(None)
    assert "marker, others = 'A100', ['L4', 'T4']" in gpu_code and "if None:" in cpu_code
    assert "marker, others = None, ['A100', 'L4', 'T4']" in colab_job.remote_code_setup("G4")   # G4 name not measured yet
    for code in (gpu_code, cpu_code, colab_job.remote_code_setup("G4"),
                 colab_job.remote_code_run("scripts/x.py", ["--a"], True, 60)):
        compile(code, "<remote>", "exec")
        assert colab_job.STEP_OK not in code            # a traceback echoes the source; the marker must not be in it
        assert colab_job.STEP_FAILED not in code


def test_extra_pip_packages_reach_the_setup_code():
    a = colab_job.parse_args(["--gpu", "A100", "--pip", "vllm", "--upload", "a:b", "--upload", "c:d",
                              "scripts/generate.py", "--", "--name", "x"])
    assert a.pip == ["vllm"] and a.upload == ["a:b", "c:d"]             # one value per flag: the script name is not swallowed
    assert a.script == "scripts/generate.py" and a.script_args == ["--name", "x"]
    assert "extra = ['vllm']" in colab_job.remote_code_setup("A100", ["vllm"]) and "extra = []" in colab_job.remote_code_setup(None)
    assert "remove = ['torchao']" in colab_job.remote_code_setup("A100", None, None, ["torchao"])
    assert colab_job.parse_args(["--pip-uninstall", "torchao", "scripts/x.py"]).pip_uninstall == ["torchao"]


def test_uploaded_extras_are_staged_then_moved_into_place(fake_colab, tmp_path):
    a = colab_job.parse_args(["--gpu", "A100", "--upload", "x.csv:/content/cmva/data/eval/x.csv", "scripts/generate.py"])
    colab_job.run_job(a, "cmva-test")
    uploads = [c["cmd"] for c in fake_colab["calls"] if c["cmd"][1] == "upload"]
    assert uploads[2][-2:] == ["x.csv", "/content/_upload_0"]            # flat staging path: the folder does not exist yet
    setup = next(c["stdin"] for c in fake_colab["calls"] if c["cmd"][1] == "exec")
    assert "('/content/_upload_0', '/content/cmva/data/eval/x.csv')" in setup and "os.makedirs" in setup


def test_setup_moves_files_into_new_folders(tmp_path):
    staged = tmp_path / "_upload_0"
    staged.write_text("hello")
    final = tmp_path / "a" / "b" / "x.csv"
    code = colab_job.remote_code_setup(None, None, [(str(staged), str(final))])
    exec(code.split("r = subprocess.run(")[0].replace('zipfile.ZipFile("/content/cmva_src.zip").extractall("/content/cmva")', "")
         .replace('os.makedirs("/content/cmva", exist_ok=True)', ""), {})
    assert final.read_text() == "hello" and not staged.exists()


def test_large_upload_is_split_and_reassembled_on_the_vm(tmp_path, monkeypatch):
    monkeypatch.setattr(colab_job, "BUILD", tmp_path / "build")
    big = tmp_path / "adapter.zip"
    big.write_bytes(bytes(range(256)) * 4)                     # 1,024 bytes
    small = tmp_path / "small.csv"
    small.write_text("a,b")
    plan = colab_job.staged_uploads([f"{big}:{tmp_path / 'vm' / 'x' / 'adapter.zip'}", f"{small}:{tmp_path / 'vm' / 's.csv'}"],
                                    chunk_bytes=300)
    parts = [p for p in plan if p[2].endswith("adapter.zip")]
    assert len(parts) == 4 and [p[1] for p in parts] == [f"/content/_upload_0_p{n:03d}" for n in range(4)]
    assert plan[-1] == (str(small), "/content/_upload_1", str(tmp_path / "vm" / "s.csv"))
    # simulate the VM: the parts arrive under their staging names, then the setup step reassembles them
    moves = []
    for local, staged, final in plan:
        dst = tmp_path / "staging" / staged.lstrip("/").replace("/", "_")
        dst.parent.mkdir(exist_ok=True)
        dst.write_bytes(Path(local).read_bytes())
        moves.append((str(dst), final))
    code = colab_job.remote_code_setup(None, None, moves)
    exec(code.split("r = subprocess.run(")[0].replace('zipfile.ZipFile("/content/cmva_src.zip").extractall("/content/cmva")', "")
         .replace('os.makedirs("/content/cmva", exist_ok=True)', ""), {})
    assert (tmp_path / "vm" / "x" / "adapter.zip").read_bytes() == big.read_bytes()
    assert (tmp_path / "vm" / "s.csv").read_text() == "a,b"


def test_done_line_prints_the_marker(capsys):
    exec(colab_job.done_line("run"))
    assert capsys.readouterr().out.strip() == f"{colab_job.STEP_OK} run"


@pytest.fixture
def fake_vm(tmp_path, monkeypatch):
    """Point the remote paths at a temp folder so the run cell can be executed here."""
    repo = tmp_path / "cmva"
    (repo / "scripts").mkdir(parents=True)
    for name, value in {"REMOTE_REPO": repo, "REMOTE_DATA": tmp_path / "data.csv", "REMOTE_OUT": tmp_path / "out.zip",
                        "REMOTE_LOG": tmp_path / "run.log", "REMOTE_DONE": tmp_path / "run.done",
                        "REMOTE_COLLECTED": tmp_path / "collected"}.items():
        monkeypatch.setattr(colab_job, name, str(value))
    return repo


def test_run_cell_packs_outputs_and_writes_the_done_file(fake_vm, tmp_path, capsys):
    (fake_vm / "scripts" / "ok.py").write_text(
        "import os\n"
        "for d, f in (('reports', 'r.md'), ('artifacts/router/model', 'w.bin'), ('artifacts/router', 'preds.csv')):\n"
        "    os.makedirs(d, exist_ok=True); open(os.path.join(d, f), 'w').write('x')\n"
        "print('hello from the script')\n")
    exec(colab_job.remote_code_run("scripts/ok.py", [], with_models=False, hold_s=0), {})
    out = capsys.readouterr().out.splitlines()
    assert f"{colab_job.STEP_OK} run" in out and "hello from the script" in out and out[-1] == "released"
    assert (tmp_path / "run.done").read_text() == "0"
    assert "hello from the script" in (tmp_path / "run.log").read_text()
    names = set(zipfile.ZipFile(tmp_path / "out.zip").namelist())
    assert names == {"reports/r.md", "artifacts/router/preds.csv"}          # --no-models leaves the weights behind


def test_run_cell_reports_a_failing_script(fake_vm, tmp_path, capsys):
    (fake_vm / "scripts" / "bad.py").write_text("import sys\nprint('about to fail')\nsys.exit(3)\n")
    exec(colab_job.remote_code_run("scripts/bad.py", [], with_models=True, hold_s=0), {})
    out = capsys.readouterr().out.splitlines()
    assert f"{colab_job.STEP_FAILED} run exit=3" in out and f"{colab_job.STEP_OK} run" not in out
    assert (tmp_path / "run.done").read_text() == "3" and not (tmp_path / "out.zip").exists()


def test_bundle_has_code_and_no_data(tmp_path, monkeypatch):
    monkeypatch.setattr(colab_job, "BUILD", tmp_path)
    names = zipfile.ZipFile(colab_job.bundle()).namelist()
    assert {"scripts/train_router.py", "src/cmva/config.py", "configs/base.yaml", "requirements.txt"} <= set(names)
    assert not [n for n in names if n.startswith(("data/", "artifacts/", ".env")) or "__pycache__" in n]


# ------------------------------------------------------------------------------------------------ job flow
@pytest.fixture
def fake_colab(tmp_path, monkeypatch):
    """Record every command instead of running it. `state["run"]` is what the run cell reports."""
    state = {"calls": [], "run": "ok", "fail": set()}

    def fake_sh(cmd, stdin=None, expect=None):
        state["calls"].append({"cmd": cmd, "stdin": stdin, "expect": expect})
        if cmd[1] in state["fail"]:
            raise subprocess.CalledProcessError(1, cmd)
        if cmd[1] == "download":
            zipfile.ZipFile(cmd[-1], "w").close()
        return ""

    def fake_start_run(session, code, timeout):
        state["calls"].append({"cmd": ["colab", "run-cell", session, str(timeout)], "stdin": code, "expect": None})
        return state["run"], None

    monkeypatch.setattr(colab_job, "BUILD", tmp_path)
    monkeypatch.setattr(colab_job, "sh", fake_sh)
    monkeypatch.setattr(colab_job, "start_run", fake_start_run)
    monkeypatch.setattr(colab_job.time, "sleep", lambda s: None)
    state["verbs"] = lambda: [c["cmd"][1] for c in state["calls"]]
    return state


def test_job_command_sequence(fake_colab):
    a = colab_job.parse_args(["--gpu", "A100", "--exec-timeout", "900", "scripts/train_router.py"])
    colab_job.run_job(a, "cmva-test")
    assert fake_colab["verbs"]() == ["new", "upload", "upload", "exec", "run-cell", "download", "upload", "log", "stop"]
    calls = fake_colab["calls"]
    assert calls[0]["cmd"] == ["colab", "new", "-s", "cmva-test", "--gpu", "A100"]
    assert calls[3]["cmd"][-2:] == ["--timeout", "900.0"] and calls[3]["expect"] == f"{colab_job.STEP_OK} setup"
    assert calls[6]["cmd"][-1] == colab_job.REMOTE_COLLECTED            # releases the VM's hold after the download


def test_cpu_job_sends_no_gpu_flag_and_keep_skips_stop(fake_colab):
    colab_job.run_job(colab_job.parse_args(["--smoke", "--keep"]), "cmva-test")
    assert fake_colab["calls"][0]["cmd"] == ["colab", "new", "-s", "cmva-test"]
    assert "stop" not in fake_colab["verbs"]()


def test_failed_script_downloads_nothing_and_stops_the_vm(fake_colab):
    fake_colab["run"] = "failed"
    with pytest.raises(RuntimeError, match="remote script failed"):
        colab_job.run_job(colab_job.parse_args(["--gpu", "L4", "scripts/train_router.py"]), "cmva-test")
    verbs = fake_colab["verbs"]()
    assert verbs[-1] == "stop" and "download" not in verbs


def test_vm_is_stopped_when_setup_fails(fake_colab):
    fake_colab["fail"] = {"exec"}
    with pytest.raises(subprocess.CalledProcessError):
        colab_job.run_job(colab_job.parse_args(["--gpu", "L4", "scripts/train_router.py"]), "cmva-test")
    verbs = fake_colab["verbs"]()
    assert verbs[-1] == "stop" and "run-cell" not in verbs


def test_lost_connection_reconnects_and_collects(fake_colab, monkeypatch):
    """Seen live: the laptop slept mid-training and both jobs were lost (D-023)."""
    fake_colab["run"] = "lost"
    monkeypatch.setattr(colab_job, "wait_for_done", lambda session, max_wait: 0)
    colab_job.run_job(colab_job.parse_args(["--gpu", "A100", "scripts/train_router.py"]), "cmva-test")
    assert fake_colab["verbs"]()[-4:] == ["download", "upload", "log", "stop"]


def test_run_cell_that_never_started_is_sent_again(fake_colab, monkeypatch):
    """Seen live (D-045): the connection dropped while the cell was being sent; the VM sat idle."""
    answers = iter(["lost", "ok"])

    def start_run(session, code, timeout):
        fake_colab["calls"].append({"cmd": ["colab", "run-cell", session], "stdin": code, "expect": None})
        return next(answers), None

    monkeypatch.setattr(colab_job, "start_run", start_run)
    monkeypatch.setattr(colab_job, "wait_for_done", lambda session, max_wait: None)
    colab_job.run_job(colab_job.parse_args(["--gpu", "A100", "scripts/train_router.py"]), "cmva-test")
    assert fake_colab["verbs"]().count("run-cell") == 2 and fake_colab["verbs"]()[-1] == "stop"


def test_cell_that_never_starts_gives_up_after_two_resends(fake_colab, monkeypatch):
    monkeypatch.setattr(colab_job, "start_run", lambda s, c, t: ("lost", None))
    monkeypatch.setattr(colab_job, "wait_for_done", lambda session, max_wait: None)
    with pytest.raises(RuntimeError, match="could not be started"):
        colab_job.run_job(colab_job.parse_args(["--gpu", "A100", "scripts/train_router.py"]), "cmva-test")
    assert fake_colab["verbs"]()[-1] == "stop"


def test_wait_for_done_reports_a_cell_that_never_started(tmp_path, monkeypatch):
    monkeypatch.setattr(colab_job, "BUILD", tmp_path)
    monkeypatch.setattr(colab_job, "fetch", lambda session, remote, local: False)
    assert colab_job.wait_for_done("s", max_wait=1000, sleep=lambda s: None) is None


def test_start_run_kills_a_client_that_lost_the_connection(monkeypatch):
    class FakePopen:
        killed = False

        def __init__(self, *a, **k):
            self.stdin = type("S", (), {"write": lambda self, x: None, "close": lambda self: None})()
            self.stdout = iter(["setting up\n", "RuntimeError: Connection was lost.\n", "never read\n"])

        def kill(self):
            FakePopen.killed = True

    monkeypatch.setattr(colab_job.subprocess, "Popen", FakePopen)
    status, _ = colab_job.start_run("s", "print(1)", 10)
    assert status == "lost" and FakePopen.killed


def test_lost_connection_then_failed_script(fake_colab, monkeypatch):
    fake_colab["run"] = "lost"
    monkeypatch.setattr(colab_job, "wait_for_done", lambda session, max_wait: 1)
    monkeypatch.setattr(colab_job, "fetch", lambda session, remote, local: False)
    with pytest.raises(RuntimeError, match="remote script failed"):
        colab_job.run_job(colab_job.parse_args(["--gpu", "A100", "scripts/train_router.py"]), "cmva-test")
    assert fake_colab["verbs"]()[-1] == "stop" and "download" not in fake_colab["verbs"]()


def test_wait_for_done_polls_until_the_exit_code_arrives(tmp_path, monkeypatch):
    monkeypatch.setattr(colab_job, "BUILD", tmp_path)
    answers = iter([None, "", "0"])                       # network down, partial file, then done

    def fake_fetch(session, remote, local):
        if remote == colab_job.REMOTE_LOG:                # the run cell has started
            local.write_text("training...")
            return True
        text = next(answers)
        if text is None:
            return False
        local.write_text(text)
        return True

    monkeypatch.setattr(colab_job, "fetch", fake_fetch)
    naps = []
    assert colab_job.wait_for_done("s", max_wait=1000, sleep=naps.append) == 0 and len(naps) == 2
    monkeypatch.setattr(colab_job, "fetch", lambda *a: False)
    ticks = iter(range(0, 10_000, 40))
    with pytest.raises(TimeoutError):
        colab_job.wait_for_done("s", max_wait=100, sleep=lambda s: None, clock=lambda: next(ticks))


def test_stop_is_retried_and_reports_when_it_cannot_stop(fake_colab, capsys):
    fake_colab["fail"] = {"stop"}
    assert colab_job.stop_session("cmva-test") is False
    assert fake_colab["verbs"]().count("stop") == 5 and "colab stop -s cmva-test" in capsys.readouterr().out
    fake_colab["fail"] = set()
    assert colab_job.stop_session("cmva-test") is True


# ------------------------------------------------------------------------------------------------ sh
def test_sh_fails_when_the_step_marker_is_missing():
    assert "hello" in colab_job.sh(["echo", "hello"], expect="hello")
    marker = f"{colab_job.STEP_OK} run"                 # seen live: a failed step whose traceback quoted the marker
    with pytest.raises(RuntimeError, match="did not finish"):
        colab_job.sh(["echo", f'RuntimeError\n     11 print("{marker}")'], expect=marker)
    with pytest.raises(RuntimeError, match="did not finish"):
        colab_job.sh(["echo", "hello"], expect=colab_job.STEP_OK)
    with pytest.raises(subprocess.CalledProcessError):
        colab_job.sh(["false"])


def test_sh_fails_fast_when_the_connection_is_lost(monkeypatch):
    class FakePopen:
        killed = False

        def __init__(self, *a, **k):
            self.stdin = type("S", (), {"write": lambda self, x: None, "close": lambda self: None})()
            self.stdout = iter(["setting up\n", "RuntimeError: Connection was lost.\n", "never read\n"])

        def kill(self):
            FakePopen.killed = True

        def wait(self):
            return -9

    monkeypatch.setattr(colab_job.subprocess, "Popen", FakePopen)
    with pytest.raises(ConnectionError):
        colab_job.sh(["colab", "exec"], stdin="print(1)", expect="ok")
    assert FakePopen.killed
