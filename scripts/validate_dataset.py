"""Validate manifest, metadata, case identity, and test command structure."""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/"dataset/manifest.json").read_text())
cases=manifest["cases"]
assert len(cases)==len(set(cases)), "Duplicate manifest paths"
seen=set()
levels={1:0,2:0,3:0}
for rel in cases:
    path=(ROOT/"dataset"/rel)
    assert path.is_file(),f"Missing metadata: {path}"
    meta=json.loads(path.read_text())
    cid=meta["id"]
    assert re.fullmatch(r"BUG-\d{3}",cid),cid
    assert cid not in seen,f"Duplicate ID: {cid}"
    assert path.parent.name==cid,f"Case directory mismatch: {cid}"
    assert path.parent.parent.name==f'level-{meta["level"]}',cid
    assert (path.parent/meta["task_file"]).is_file(),f"Missing task for {cid}"
    for name in ("build","fail_to_pass","pass_to_pass"):
        cmd=meta["verification"].get(name)
        assert isinstance(cmd,list) and all(isinstance(x,str) for x in cmd) and cmd,f"Invalid {name} for {cid}"
    seen.add(cid)
    levels[meta["level"]]+=1
expected={int(key.split("_")[-1]):value for key,value in manifest["pilot_distribution"].items()}
assert levels==expected,f"Pilot distribution mismatch: expected {expected}, got {levels}"
assert len(cases)==sum(expected.values()),"Manifest case count and distribution differ"
print(f"Validated {len(seen)} cases: {levels}")
