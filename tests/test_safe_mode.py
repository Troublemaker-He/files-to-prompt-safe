"""Coursework 1: file selection and safe output, using synthetic fixtures."""
import builtins
import inspect
import os
from pathlib import Path

import pytest
from click.testing import CliRunner

from files_to_prompt.cli import cli


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    opts = {"mix_stderr": False} if "mix_stderr" in inspect.signature(CliRunner).parameters else {}
    runner = CliRunner(**opts)
    return lambda *args, data="": runner.invoke(cli, list(args), input=data)


@pytest.mark.parametrize("name", [
    ".env", ".env.local", "ID_RSA", "id_ed25519", "client.PEM",
    "private.key", "Credentials.JSON", "secrets.yaml", "secrets.json",
])
def test_direct_exclusion(run, name):
    target = Path(name)
    target.write_bytes(b"FIXTURE_A")
    result = run("--safe-mode", name)
    assert result.exit_code == 0, result.output
    assert result.stdout == ""
    assert name in result.stderr and "skipped" in result.stderr.lower()
    assert "FIXTURE_A" not in result.stderr
    assert target.read_bytes() == b"FIXTURE_A"


@pytest.mark.parametrize("entry", ["direct", "directory", "stdin", "nul"])
def test_never_open_excluded_file(run, entry, monkeypatch):
    Path("src/sub").mkdir(parents=True)
    blocked = Path("src/sub/credentials.json")
    blocked.write_bytes(b"FIXTURE_B")
    Path("src/sub/ok.txt").write_bytes(b"VISIBLE")
    original = builtins.open
    reads = []

    def watch(path, *args, **kwargs):
        if isinstance(path, (str, os.PathLike)) and Path(path).resolve() == blocked.resolve():
            reads.append(str(path))
        return original(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", watch)
    args, data = {
        "direct": ([str(blocked), "src/sub/ok.txt"], ""),
        "directory": (["src"], ""),
        "stdin": ([], str(blocked) + "\nsrc/sub/ok.txt"),
        "nul": (["-0"], str(blocked) + "\0src/sub/ok.txt\0"),
    }[entry]
    result = run("--safe-mode", *args, data=data)
    assert result.exit_code == 0, result.output
    assert reads == []
    assert "VISIBLE" in result.stdout and "credentials.json" in result.stderr
    assert "FIXTURE_B" not in result.stdout + result.stderr


@pytest.mark.parametrize("option,marker", [
    ("-m", chr(96)*3 + "python"), ("-c", "<document_content>"), ("-n", "1  NORMAL"),
])
def test_combinations(run, option, marker):
    Path("src").mkdir()
    for name in [".env.test", "skip.py", "client.pem", "ignored.py", "note.txt"]:
        Path("src", name).write_bytes(b"FIXTURE_C")
    Path("src/.gitignore").write_bytes(b"ignored.py")
    Path("src/ok.py").write_bytes(b"NORMAL")
    r = run("src", "--safe-mode", "--include-hidden", "--ignore", "skip.py",
            "-e", "py", "-e", "pem", "-e", "test", option, "-o", "out.txt")
    assert r.exit_code == 0, r.output
    out = Path("out.txt").read_text(encoding="utf-8")
    assert marker in out and "NORMAL" in out and "FIXTURE_C" not in out
    assert ".env.test" in r.stderr and "client.pem" in r.stderr
    assert "FIXTURE_C" not in r.stderr and r.stdout == ""


def test_default_and_similar_name(run):
    Path("id_rsa").write_bytes(b"FIXTURE_D")
    Path("id_rsa.pub").write_bytes(b"PUBLIC")
    a = run(".")
    b = run(".", "--safe-mode")
    assert a.exit_code == b.exit_code == 0
    assert "FIXTURE_D" in a.stdout and "FIXTURE_D" not in b.stdout
    assert "PUBLIC" in a.stdout and "PUBLIC" in b.stdout


@pytest.mark.parametrize("source", ["src", "src/file.txt"])
def test_existing_output_untouched(run, source):
    Path("src").mkdir()
    target = Path("src/file.txt")
    target.write_bytes(b"KEEP")
    r = run(source, "--safe-mode", "-o", "src/./file.txt")
    assert r.exit_code != 0 and "exist" in r.stderr.lower()
    assert target.read_bytes() == b"KEEP"


def test_new_output_not_included(run):
    Path("a.txt").write_bytes(b"KEEP")
    r = run(".", "--safe-mode", "-o", "result.txt")
    assert r.exit_code == 0
    text = Path("result.txt").read_text(encoding="utf-8")
    assert "KEEP" in text and "result.txt" not in text
