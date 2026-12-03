"""Run the WebAPI-Bench-100 pilot using manifest-defined verification commands."""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def run_command(command,timeout):
    start=time.monotonic()
    try:
        proc=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=timeout)
        return {"command":command,"exit_code":proc.returncode,"stdout":proc.stdout,"stderr":proc.stderr,"elapsed_seconds":round(time.monotonic()-start,3)}
    except subprocess.TimeoutExpired as exc:
        return {"command":command,"exit_code":124,"stdout":(exc.stdout or b"").decode(errors="replace") if isinstance(exc.stdout,bytes) else (exc.stdout or ""),"stderr":"TIMEOUT","elapsed_seconds":round(time.monotonic()-start,3)}

def load_cases(path):
    manifest=json.loads(path.read_text())
    return manifest,[json.loads((path.parent/rel).read_text()) for rel in manifest["cases"]]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",default="dataset/manifest.json")
    p.add_argument("--case",action="append",dest="case_ids")
    p.add_argument("--dry-run",action="store_true",help="Evaluate intentionally broken baseline without running a coding agent")
    p.add_argument("--output",default="results/latest.json")
    args=p.parse_args()
    manifest,cases=load_cases((ROOT/args.manifest).resolve())
    if args.case_ids:
        wanted=set(args.case_ids)
        cases=[c for c in cases if c["id"] in wanted]
        unknown=wanted-{c["id"] for c in cases}
        if unknown:
            p.error("Unknown case IDs: "+", ".join(sorted(unknown)))
    results=[]
    for case in cases:
        checks={name:run_command(case["verification"][name],case.get("timeout_seconds",60)) for name in ("build","fail_to_pass","pass_to_pass")}
        resolved=all(x["exit_code"]==0 for x in checks.values())
        row={"case_id":case["id"],"level":case["level"],"resolved":resolved,**checks}
        results.append(row)
        print(f'{case["id"]}: {"RESOLVED" if resolved else "FAILED"}',flush=True)
    summary={"attempted":len(results),"resolved":sum(x["resolved"] for x in results),"resolved_rate":round(sum(x["resolved"] for x in results)/len(results),4) if results else 0}
    output=(ROOT/args.output).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({"benchmark":manifest["benchmark"],"benchmark_version":manifest["version"],"generated_at":datetime.now(timezone.utc).isoformat(),"summary":summary,"results":results},indent=2)+"\n")
    print(json.dumps(summary,indent=2))
    print("Result:",output)

if __name__=="__main__":
    main()
