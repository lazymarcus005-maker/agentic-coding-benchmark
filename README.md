# WebAPI-Bench-100

An experimental coding-agent repair benchmark targeting **100 Web API defects** across three levels (30 easy / 40 medium / 30 hard).

## Current status

**10-case executable pilot**, not the full 100-case dataset. The current fixtures are in-memory Python domain functions, **not HTTP Web APIs or distributed microservices**. Level 2/3 are category labels for intended complexity, not yet verified multi-service scenarios.

The baseline deliberately contains defects. A successful repair must make its bug test pass while preserving regressions.

## Pilot cases

| Level | IDs | Focus |
|---|---|---|
| 1 | BUG-001, 002, 003 | API contract, email normalization, pagination |
| 2 | BUG-031, 032, 033, 034 | Transfer validation, stock, authorization, rollback |
| 3 | BUG-071, 072, 073 | Idempotency, concurrency, compensation |

## Quick start

```bash
python3 -m unittest discover -s tests -v
python3 scripts/verify_baseline.py
```

Expected: 10 bug tests fail intentionally. Regression tests pass.

## Scope and limitations

This repository currently provides a runnable bug corpus and regression tests. It does **not** yet implement agent adapters for Codex/OpenCode/ZCode, per-case sandbox isolation, hidden tests, scoring dashboard, or real HTTP API fixtures. Those are next milestones.

## Dataset

See `dataset/manifest.json` for case identifiers and target distribution.
