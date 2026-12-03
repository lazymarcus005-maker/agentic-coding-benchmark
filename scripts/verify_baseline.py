"""Fail the quality gate unless all intentional defects are detectable and regressions pass."""
import json
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
result=subprocess.run([sys.executable,"-m","benchmark.runner.main","--dry-run"],cwd=ROOT)
if result.returncode:
    raise SystemExit(result.returncode)
rows=json.loads((ROOT/"results/latest.json").read_text())["results"]
errors=[]
expected=len(json.loads((ROOT/"dataset/manifest.json").read_text())["cases"])
if len(rows)!=expected:
    errors.append(f"Expected {expected} pilot cases; found {len(rows)}")
for row in rows:
    cid=row["case_id"]
    if row["build"]["exit_code"]!=0: errors.append(f"{cid}: build failed")
    if row["fail_to_pass"]["exit_code"]==0: errors.append(f"{cid}: defect test unexpectedly passed")
    if row["pass_to_pass"]["exit_code"]!=0: errors.append(f"{cid}: regression tests failed")
if errors:
    print("Baseline quality gate: FAILED")
    for err in errors: print("-",err)
    sys.exit(1)
print(f"Baseline quality gate: PASS ({len(rows)} executable cases)")
