# Benchmark roadmap and acceptance criteria

## Completed: Pilot 40 (v0.5)

- 40 deliberately defective executable domain functions
- 40 case metadata files and 40 agent-visible task files
- FAIL_TO_PASS and PASS_TO_PASS verification
- Baseline and dataset CI gates
- Generic coding-agent command runner
- Per-case temporary agent workspace and separate evaluator directory
- Deterministic mock-agent end-to-end repair
- Minimal HTTP server and smoke tests

## Not completed: production-grade 100-case benchmark

1. **100 independent defects:** 60 more cases, each with an executable seed and failing defect-specific assertion. Do not duplicate existing cases under new IDs.
2. **Real Web API coverage:** HTTP integration tests for every case; evaluate fixes at the HTTP boundary, not just Python function calls.
3. **Multiple repositories/services:** realistic multi-service and database scenarios, especially for level 3.
4. **Secure isolation:** container/microVM, read-only evaluator mounts, restricted network, process limits, and no host credential access.
5. **Hidden evaluator:** tests in private CI/service not accessible to evaluated agents.
6. **Native adapters:** validated Codex/OpenCode/ZCode CLI invocation, tool logs, cost/token accounting, and agent version tracking.
7. **Scientific evaluation:** independent case review, repeated runs, uncertainty intervals, leakage assessment, and reproducibility package.

## Definition of done

100 unique case IDs; 30 level 1, 40 level 2, 30 level 3; 100 intentionally failing baseline assertions; all regressions green; every case independently executable in a clean environment; at least one verified end-to-end real agent run; CI green; no hidden-test exposure.
