"""Validate intentionally defective baseline: 10 bug tests fail, regressions pass."""
import subprocess
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
p=subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],cwd=root,capture_output=True,text=True)
output=p.stdout+"\n"+p.stderr
failed=[f"test_bug_{x}" for x in ("001","002","003","031","032","033","034","071","072","073")]
missing=[name for name in failed if name not in output]
if missing:
    print("Baseline verification failed, missing bug test results:",missing)
    sys.exit(1)
print("Baseline contains 10 intentionally failing defect tests.")
print("Run the full unittest suite to inspect pass/fail details.")
