"""Deterministic test-only agent: fixes BUG-002 without an LLM."""
from pathlib import Path
import sys

prompt=Path(sys.argv[1]).read_text()
target=Path("applications/sample-api/app.py")
if "BUG-002" not in prompt:
    raise SystemExit("mock agent supports BUG-002 only")
source=target.read_text()
old='    return email  # BUG-002: should trim and lowercase'
new='    return email.strip().lower()  # BUG-002 repaired'
if old not in source:
    raise SystemExit("fixture changed; expected bug marker not found")
target.write_text(source.replace(old,new))
