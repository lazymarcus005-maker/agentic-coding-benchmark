# Implementation plan

1. Pilot: 10 executable defect fixtures and deterministic regression tests.
2. Isolation: per-case clean Git worktree/container, agent-visible task and hidden evaluator.
3. Web API: port fixtures to ASP.NET Core or FastAPI with real HTTP contract tests.
4. Agent adapters: Codex, OpenCode, ZCode; capture tokens, latency, and patches.
5. Scale to 100 defects (30/40/30) with independent ground truth.
6. Benchmark integrity: verify baseline fails only target test and regression passes.
7. Dashboard: resolved rate, pass-to-pass, cost, duration, and per-level analysis.
