"""Isolated, opt-in coding agent evaluation.

The agent receives only application files and a task prompt. Tests and dataset
metadata are copied into a separate evaluator directory and never exposed to
the agent. Isolation is filesystem-level, NOT a security sandbox: run only
trusted agent CLIs. For hostile agents, use an external locked-down container.
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from benchmark.metrics.aggregate import aggregate

ROOT = Path(__file__).resolve().parents[2]
ALLOWED_APPLICATION = Path("applications/sample-api/app.py")


def execute(argv: list[str], cwd: Path, timeout: int) -> dict:
    start = time.monotonic()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        return {"exit_code": p.returncode, "stdout": p.stdout[-20000:],
                "stderr": p.stderr[-20000:], "elapsed_seconds": round(time.monotonic()-start, 3)}
    except subprocess.TimeoutExpired as e:
        return {"exit_code": 124, "stdout": str(e.stdout or "")[-20000:],
                "stderr": "agent or test timed out", "elapsed_seconds": round(time.monotonic()-start, 3)}
    except OSError as e:
        return {"exit_code": 127, "stdout": "", "stderr": str(e), "elapsed_seconds": round(time.monotonic()-start, 3)}


def evaluate_case(case: dict, template: str, timeout: int) -> dict:
    with tempfile.TemporaryDirectory(prefix="webapi-bench-") as tmp:
        temp = Path(tmp)
        agent_dir, evaluator_dir = temp/"agent", temp/"evaluator"
        (agent_dir/ALLOWED_APPLICATION.parent).mkdir(parents=True)
        (evaluator_dir/ALLOWED_APPLICATION.parent).mkdir(parents=True)
        shutil.copy2(ROOT/ALLOWED_APPLICATION, agent_dir/ALLOWED_APPLICATION)
        shutil.copy2(ROOT/ALLOWED_APPLICATION, evaluator_dir/ALLOWED_APPLICATION)
        shutil.copytree(ROOT/"tests", evaluator_dir/"tests",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        prompt_path = agent_dir/"TASK.md"
        task = ROOT/"dataset"/f'level-{case["level"]}'/case["id"]/"task.md"
        prompt_path.write_text(task.read_text())
        before = (agent_dir/ALLOWED_APPLICATION).read_bytes()
        # Format individual argv tokens; never invoke a shell.
        command = [token.replace("{prompt_file}", str(prompt_path)).replace("{workspace}", str(agent_dir))
                   .replace("{case_id}", case["id"]) for token in shlex.split(template)]
        agent_result = execute(command, agent_dir, timeout)
        patched = agent_dir/ALLOWED_APPLICATION
        changed = patched.is_file() and patched.read_bytes() != before
        checks = {}
        if patched.is_file() and not patched.is_symlink():
            shutil.copy2(patched, evaluator_dir/ALLOWED_APPLICATION)
            for name in ("build", "fail_to_pass", "pass_to_pass"):
                checks[name] = execute(case["verification"][name], evaluator_dir,
                                       case.get("timeout_seconds", 60))
        resolved = agent_result["exit_code"] == 0 and changed and len(checks) == 3 and all(
            c["exit_code"] == 0 for c in checks.values())
        return {"case_id": case["id"], "level": case["level"], "resolved": bool(resolved),
                "application_changed": changed, "agent": agent_result, "checks": checks}


def main():
    p = argparse.ArgumentParser(description="Evaluate a trusted coding agent CLI on isolated pilot cases")
    p.add_argument("--command", required=True, help='Executable argv template, e.g. python3 scripts/demo_agent.py {prompt_file}')
    p.add_argument("--case", action="append", dest="case_ids")
    p.add_argument("--agent", default="custom-cli")
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--output", default="results/agent-evaluation.json")
    args = p.parse_args()
    if args.timeout < 1: p.error("--timeout must be positive")
    manifest = json.loads((ROOT/"dataset/manifest.json").read_text())
    cases = [json.loads((ROOT/"dataset"/rel).read_text()) for rel in manifest["cases"]]
    selected = set(args.case_ids or [c["id"] for c in cases])
    unknown = selected-{c["id"] for c in cases}
    if unknown: p.error("Unknown case IDs: "+", ".join(sorted(unknown)))
    results = []
    for case in cases:
        if case["id"] not in selected: continue
        result = evaluate_case(case, args.command, args.timeout)
        results.append(result)
        print(f'{case["id"]}: {"RESOLVED" if result["resolved"] else "FAILED"}', flush=True)
    payload = {"benchmark": manifest["benchmark"], "agent": args.agent,
               "generated_at": datetime.now(timezone.utc).isoformat(),
               "summary": aggregate(results), "results": results,
               "security_notice": "Filesystem separation only; no OS sandbox or network isolation"}
    output = (ROOT/args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2)+"\n")
    print(json.dumps(payload["summary"], indent=2))


if __name__ == "__main__":
    main()
