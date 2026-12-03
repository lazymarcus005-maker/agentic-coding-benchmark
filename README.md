# WebAPI-Bench-100

Experimental coding-agent bug-fix benchmark. **Target: 100 bugs** (30 easy, 40 medium, 30 hard). **Current executable dataset: 50 bugs** (3/4/3).

> Current defects live in Python in-memory domain functions and are exposed through a runnable stdlib HTTP server; defect scoring still uses domain-level tests. This is a pilot, not a validated 100-case benchmark.

## What works

- 50 reproducible seeded defects, case metadata, and agent-visible tasks
- FAIL_TO_PASS and PASS_TO_PASS tests
- Dataset validation and baseline integrity gate
- Fresh per-case agent workspace and separate evaluator directory
- Generic trusted command-line agent invocation with placeholders
- Mock coding agent that deterministically repairs BUG-002
- JSON scoring and per-level aggregate metrics
- GitHub Actions for baseline, HTTP smoke tests, and mock evaluator

## Quick start

Requires Python 3.12+.

```bash
python3 scripts/validate_dataset.py
python3 scripts/verify_baseline.py
python3 -m unittest tests.test_agent_eval -v
python3 -m unittest tests.test_http_api -v
python3 -m benchmark.runner.agent_eval --case BUG-002 --agent mock \
  --command "python3 $PWD/scripts/mock_agent.py {prompt_file}"
```

Expected: baseline integrity gate passes while the deliberately defective tests fail; the mock agent fixes BUG-002 and is scored as resolved.

## Evaluate a trusted coding agent CLI

```bash
python3 -m benchmark.runner.agent_eval --case BUG-001 --agent custom \
  --command 'your-agent --prompt {prompt_file} --workdir {workspace}'
```

The example flags are illustrative; adapt them to the actual CLI. Supported placeholders: `{prompt_file}`, `{workspace}`, `{case_id}`.

## Repository layout

- `applications/sample-api/app.py`: intentionally defective implementation
- `dataset/`: manifest, metadata, agent-visible tasks
- `tests/`: defect and regression tests
- `benchmark/runner/`: baseline and isolated agent evaluation
- `benchmark/metrics/`: result aggregation
- `scripts/`: baseline validation and deterministic mock agent
- `docs/`: methodology, architecture, limitations
- `.github/workflows/`: CI verification

## Integrity and limitations

The evaluator does not expose tests or metadata in the agent's working directory. **This is not an OS security sandbox**: a local CLI can still access host files. The tests are in a public repository, so they are **not hidden from agents that can access GitHub**. No independent hidden-test server, actual Codex/OpenCode/ZCode native adapters, comprehensive HTTP defect tests, or 100-case dataset yet.

See [Agent evaluation](docs/agent-evaluation.md), [Evaluation methodology](docs/evaluation-methodology.md), and [Implementation plan](docs/implementation-plan.md).
