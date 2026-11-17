"""tools/colab_job.py without a network: GPU choice, the command sequence, and cleanup."""

import subprocess
import zipfile

import pytest

import colab_job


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


def test_setup_code_checks_the_assigned_gpu():
    gpu_code, cpu_code = colab_job.remote_code_setup("A100"), colab_job.remote_code_setup(None)
    assert "marker, others = 'A100', ['L4', 'T4']" in gpu_code and "if None:" in cpu_code
    assert "marker, others = None, ['A100', 'L4', 'T4']" in colab_job.remote_code_setup("G4")   # G4 name not measured yet
    for code in (gpu_code, cpu_code, colab_job.remote_code_setup("G4"), colab_job.remote_code_run("scripts/x.py", ["--a"]), colab_job.remote_code_pack(True)):
        compile(code, "<remote>", "exec")
        assert colab_job.STEP_OK not in code            # a traceback echoes the source; the marker must not be in it


def test_done_line_prints_the_marker(capsys):
    exec(colab_job.done_line("run"))
    assert capsys.readouterr().out.strip() == f"{colab_job.STEP_OK} run"


def test_bundle_has_code_and_no_data(tmp_path, monkeypatch):
    monkeypatch.setattr(colab_job, "BUILD", tmp_path)
    names = zipfile.ZipFile(colab_job.bundle()).namelist()
    assert {"scripts/train_router.py", "src/cmva/config.py", "configs/base.yaml", "requirements.txt"} <= set(names)
    assert not [n for n in names if n.startswith(("data/", "artifacts/", ".env")) or "__pycache__" in n]


@pytest.fixture
def fake_colab(tmp_path, monkeypatch):
    """Record every command instead of running it; `colab download` leaves an empty zip behind."""
    calls: list[dict] = []

    def fake_sh(cmd, stdin=None, expect=None):
        calls.append({"cmd": cmd, "stdin": stdin, "expect": expect})
        if cmd[1] == "download":
            zipfile.ZipFile(cmd[-1], "w").close()
        return ""

    monkeypatch.setattr(colab_job, "BUILD", tmp_path)
    monkeypatch.setattr(colab_job, "sh", fake_sh)
    return calls


def test_job_command_sequence(fake_colab):
    a = colab_job.parse_args(["--gpu", "A100", "--exec-timeout", "900", "scripts/train_router.py"])
    colab_job.run_job(a, "cmva-test")
    verbs = [c["cmd"][1] for c in fake_colab]
    assert verbs == ["new", "upload", "upload", "exec", "exec", "exec", "download", "log", "stop"]
    assert fake_colab[0]["cmd"] == ["colab", "new", "-s", "cmva-test", "--gpu", "A100"]
    execs = [c for c in fake_colab if c["cmd"][1] == "exec"]
    assert all(c["cmd"][-2:] == ["--timeout", "900.0"] and c["expect"].startswith(colab_job.STEP_OK) for c in execs)


def test_cpu_job_sends_no_gpu_flag_and_keep_skips_stop(fake_colab):
    a = colab_job.parse_args(["--smoke", "--keep"])
    colab_job.run_job(a, "cmva-test")
    assert fake_colab[0]["cmd"] == ["colab", "new", "-s", "cmva-test"]
    assert "stop" not in [c["cmd"][1] for c in fake_colab]


def test_vm_is_stopped_when_a_step_fails(tmp_path, monkeypatch):
    calls = []

    def failing_sh(cmd, stdin=None, expect=None):
        calls.append(cmd[1])
        if cmd[1] == "exec":
            raise subprocess.CalledProcessError(1, cmd)
        return ""

    monkeypatch.setattr(colab_job, "BUILD", tmp_path)
    monkeypatch.setattr(colab_job, "sh", failing_sh)
    with pytest.raises(subprocess.CalledProcessError):
        colab_job.run_job(colab_job.parse_args(["--gpu", "L4", "scripts/train_router.py"]), "cmva-test")
    assert calls[-1] == "stop" and "download" not in calls


def test_sh_fails_when_the_step_marker_is_missing():
    assert "hello" in colab_job.sh(["echo", "hello"], expect="hello")
    marker = f"{colab_job.STEP_OK} run"                 # seen live: a failed step whose traceback quoted the marker
    with pytest.raises(RuntimeError, match="did not finish"):
        colab_job.sh(["echo", f'RuntimeError\n     11 print("{marker}")'], expect=marker)
    with pytest.raises(RuntimeError, match="did not finish"):
        colab_job.sh(["echo", "hello"], expect=colab_job.STEP_OK)
    with pytest.raises(subprocess.CalledProcessError):
        colab_job.sh(["false"])
