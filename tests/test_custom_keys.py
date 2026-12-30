"""Follow-up acceptance tests and BOM regression."""
from pathlib import Path

import pytest
from click.testing import CliRunner

from files_to_prompt.cli import cli


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("a").write_bytes(b"Model_Key=VALUE1\nauth2='VALUE2'\nTOKEN=VALUE3\nmodel_key_hint=KEEP")
    return CliRunner().invoke


def test_union_and_no_rule_leak_between_runs(run):
    a = run(cli, ["a", "--redact", "--redact-key", "model_key"])
    b = run(cli, ["a", "--redact"])
    assert a.exit_code == b.exit_code == 0
    assert a.stdout.count("[REDACTED]") == 2
    assert "VALUE1" not in a.output and "VALUE2" in a.output and "VALUE3" not in a.output
    assert "model_key_hint=KEEP" in a.stdout
    assert b.stdout.count("[REDACTED]") == 1 and "VALUE1" in b.stdout


def test_multiple_custom_keys_and_duplicate(run):
    Path("id_rsa").write_bytes(b"BLOCKED")
    args = ["--safe-mode", "--redact", "-0", "-m", "-n", "-o", "new"]
    for key in ["Model_Key", "auth2", "model_key", "TOKEN"]:
        args.extend(["--redact-key", key])
    r = run(cli, args, input="id_rsa\0a\0")
    assert r.exit_code == 0, r.output
    out = Path("new").read_text(encoding="utf-8")
    assert out.count("[REDACTED]") == 3 and "4  model_key_hint=KEEP" in out
    assert "VALUE" not in out + r.output and "BLOCKED" not in out + r.output


@pytest.mark.parametrize("name", ["", " ", "a.b", ".*", "2field", "a-b", "a\n", "中文"])
def test_invalid_key_creates_no_file(run, name):
    r = run(cli, ["a", "--redact", "--redact-key", name, "-o", "out"])
    assert r.exit_code == 2 and "ASCII identifier" in r.output
    assert not Path("out").exists() and "VALUE" not in r.output


def test_requires_redact(run):
    r = run(cli, ["a", "--redact-key", "model_key", "-o", "out"])
    assert r.exit_code == 2 and "requires --redact" in r.output
    assert not Path("out").exists()


def test_bom_first_assignment_and_comparison(run):
    src = Path("config.py")
    raw = 'PASSWORD = "SYNTHETIC ONE"\nold_password = "KEEP"\npassword == flag'.encode("utf-8-sig")
    src.write_bytes(raw)
    r = run(cli, [src.name, "--redact"])
    assert r.exit_code == 0
    assert "SYNTHETIC" not in r.output
    assert '\ufeffPASSWORD = "[REDACTED]"\nold_password = "KEEP"\npassword == flag' in r.stdout
    assert src.read_bytes() == raw


def test_custom_first_assignment_in_directory(run):
    Path("src").mkdir()
    Path("src/app.cfg").write_bytes("_local=VALUE4".encode("utf-8-sig"))
    r = run(cli, ["src", "-c", "--redact", "--redact-key", "_LOCAL"])
    assert r.exit_code == 0 and "<documents>" in r.stdout
    assert "VALUE4" not in r.output and "_local=[REDACTED]" in r.stdout
