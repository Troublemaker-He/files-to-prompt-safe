"""Run offline subprocess demos against a source checkout, with synthetic data only."""
from pathlib import Path
import subprocess,sys,os,tempfile
root=Path.cwd()
level=sys.argv[1]
assert level in ("v1.0","v2.0","v2.1")
env=dict(os.environ,PYTHONPATH=str(root),PYTHONUTF8="1")
def demo(*args,status=0):
    cmd=[sys.executable,"-c","from files_to_prompt.cli import cli; cli(prog_name='files-to-prompt')"]
    r=subprocess.run(cmd+list(args),cwd=temp,env=env,input="",capture_output=True,encoding="utf-8")
    print("$ files-to-prompt",*args)
    print("stdout:\n"+r.stdout+"stderr:\n"+r.stderr+f"exit_code={r.returncode}\n")
    assert r.returncode==status
    return r.stdout,r.stderr
print("Source", level, " / synthetic inputs")
with tempfile.TemporaryDirectory() as t:
    temp=Path(t)
    project=temp/"demo"
    project.mkdir()
    files={"credentials.json":'{"sample":"BLOCKED_A"}',".env":"BLOCKED_B",
           "config.py":'PASSWORD = "EXAMPLE ONE"\nMODEL_SERVICE_KEY = "EXAMPLE_TWO"\nold_password = "KEEP"\nTIMEOUT = 30'}
    for n,v in files.items():
        (project/n).write_bytes(v.encode())
        print(n,repr(v))
    a,b=demo("demo","--safe-mode","--include-hidden")
    assert "BLOCKED" not in a+b and "EXAMPLE ONE" in a and ".env" in b
    if level!="v1.0":
        a,b=demo("demo","--safe-mode","--redact","-n")
        assert "BLOCKED" not in a+b and "EXAMPLE ONE" not in a+b
        assert "EXAMPLE_TWO" in a and "KEEP" in a and "[REDACTED]" in a
        demo("demo/config.py","--redact","-o","demo/config.py",status=1)
    if level=="v2.1":
        a,b=demo("demo","--safe-mode","--redact","--redact-key","model_service_key","-n")
        assert "BLOCKED" not in a+b and "EXAMPLE" not in a+b and a.count("[REDACTED]")==2 and "KEEP" in a
        demo("demo","--redact","--redact-key","bad.name",status=2)
    assert all((project/n).read_bytes()==v.encode() for n,v in files.items())
    print("All scenario assertions passed. Input bytes unchanged.")
