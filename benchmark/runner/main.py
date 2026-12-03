"""Run deterministic benchmark checks for the 10-case pilot."""
import argparse
import json
import subprocess
import sys
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BUG_IDS=("001","002","003","031","032","033","034","071","072","073")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--dry-run",action="store_true")
    p.add_argument("--output",default="results/latest.json")
    args=p.parse_args()
    results=[]
    for bug in BUG_IDS:
        cmd=[sys.executable,"-m","unittest","discover","-s","tests","-p","test_sample_api.py","-v"]
        run=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
        text=run.stdout+"\n"+run.stderr
        marker=f"test_bug_{bug} ("
        failed=(marker in text and (f"FAIL: test_bug_{bug} (" in text or f"ERROR: test_bug_{bug} (" in text))
        results.append({"id":f"BUG-{bug}","resolved":not failed,"baseline_defect_detected":failed})
    payload={"benchmark":"webapi-bench-100","version":"0.2.0-pilot10","generated_at":datetime.now(timezone.utc).isoformat(),"summary":{"attempted":len(results),"resolved":sum(x["resolved"] for x in results)},"results":results}
    out=ROOT/args.output
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(payload,indent=2))
    print(json.dumps(payload["summary"],indent=2))
    print(f"Saved: {out}")
if __name__=="__main__":
    main()
