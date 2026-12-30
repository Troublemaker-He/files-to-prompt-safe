"""Check an extra Windows export case on V2.0 and V2.1."""
from pathlib import Path
import sys
from click.testing import CliRunner
from files_to_prompt.cli import cli

runner = CliRunner()
with runner.isolated_filesystem():
    p = Path("config.py")
    pattern = 'PASSWORD = "SYNTHETIC ONE"\nold_password = "KEEP"\nif_flag == 1\npassword == flag\n'
    for enc in ("utf-8", "utf-8-sig"):
        raw = pattern.encode(enc)
        p.write_bytes(raw)
        r = runner.invoke(cli, [p.name, "--redact"])
        print(f"input={enc} cli_exit={r.exit_code} before={ascii(raw[:12])}")
        print("actual:", ascii(r.stdout))
        print("expected: masked first value, intact old_password and comparison")
        print("masked:", "SYNTHETIC" not in r.output, "unchanged input:", p.read_bytes()==raw)
        print("result:", "PASS" if r.exit_code==0 and "SYNTHETIC" not in r.output and "[REDACTED]" in r.stdout and 'old_password = "KEEP"' in r.stdout and "password == flag" in r.stdout and p.read_bytes()==raw else "FAIL")
