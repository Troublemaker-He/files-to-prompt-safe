"""Coursework 2: CLI-level redaction checks with synthetic values only."""
from pathlib import Path

import pytest
from click.testing import CliRunner

from files_to_prompt.cli import cli


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return CliRunner().invoke


@pytest.mark.parametrize("key", ["Password", "PASSWD", "API_KEY", "token", "access_token", "secret_key"])
def test_builtin_names(run, key):
    source = Path("config.py")
    source.write_bytes(f'  {key} \t= "FIXTURE ONE"\n'.encode())
    result = run(cli, ["config.py", "--redact"])
    assert result.exit_code == 0, result.output
    assert f'  {key} \t= "[REDACTED]"\n' in result.output
    assert "FIXTURE" not in result.output and "ONE" not in result.output


@pytest.mark.parametrize("value,expected", [
    ("'TEST two'", "'[REDACTED]'"), ('"TEST \\"three\\""', '"[REDACTED]"'),
    ("TEST=abc # comment", "[REDACTED]"), ("", "[REDACTED]"),
    ('""', '"[REDACTED]"'), ("'TEST", "[REDACTED]"),
])
def test_exact_output_and_input_integrity(run, value, expected):
    src = Path("settings.cfg")
    raw = f"old_password=KEEP\r\npassword={value}\r\npassword_hint=OK\r\nn=3".encode()
    src.write_bytes(raw)
    r = run(cli, [src.name, "--redact", "-o", "result.txt"])
    assert r.exit_code == 0 and not r.output
    assert src.read_bytes() == raw
    assert Path("result.txt").read_text(encoding="utf-8") == (
        f"settings.cfg\n---\nold_password=KEEP\npassword={expected}\npassword_hint=OK\nn=3\n\n---\n"
    )


@pytest.mark.parametrize("extra,marker", [
    ([], "---"), (["-n"], "1  password="), (["-m"], chr(96)*3+"python"),
    (["-c"], "<document_content>"), (["-n", "-m"], "2  token="),
])
def test_format_after_filter_and_redaction(run, extra, marker):
    Path("src").mkdir()
    Path("src/credentials.json").write_bytes(b"BLOCKED")
    Path("src/config.py").write_bytes(b"password=TEST1\ntoken=TEST2\nx=KEEP")
    r = run(cli, ["src", "--safe-mode", "--redact"] + extra)
    assert r.exit_code == 0, r.output
    assert "BLOCKED" not in r.output and "TEST" not in r.output
    assert r.stdout.count("[REDACTED]") == 2
    assert "x=KEEP" in r.stdout and marker in r.stdout


@pytest.mark.parametrize("sep,opts", [("\n", []), ("\0", ["-0"])])
def test_stdin_and_default(run, sep, opts):
    Path("one").write_bytes(b"password=TEST")
    Path("two").write_bytes(b"api_key=TEST")
    a = run(cli, ["one", "two"])
    b = run(cli, ["--redact"] + opts, input=sep.join(["one", "two"]))
    assert a.exit_code == b.exit_code == 0
    assert a.output.count("TEST") == 2 and "TEST" not in b.output
    assert b.stdout.count("[REDACTED]") == 2


@pytest.mark.parametrize("entry", ["file", "directory", "stdin"])
def test_reject_alias_before_truncation(run, entry):
    Path("dir").mkdir()
    item = Path("dir/settings.txt")
    raw = b"token=TEST"
    item.write_bytes(raw)
    args = {"file": [str(item)], "directory": ["dir"], "stdin": []}[entry]
    r = run(cli, args + ["--redact", "-o", "dir/./settings.txt"],
            input=str(item) if entry == "stdin" else "")
    assert r.exit_code == 1 and "exist" in r.output.lower()
    assert item.read_bytes() == raw and "TEST" not in r.output
