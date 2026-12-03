# Evaluation methodology

## Baseline validity

For each benchmark case, validate:
- Build/import check passes.
- FAIL_TO_PASS test fails on the defective baseline.
- PASS_TO_PASS regression suite passes on the defective baseline.

These are necessary, not sufficient, conditions for a trustworthy benchmark.

## Repair success

A candidate repair is resolved only when build, FAIL_TO_PASS, and PASS_TO_PASS all pass. Report per-level success rates and aggregate resolved rate. Do not count baseline defect detection as a successful agent repair.

## Integrity requirements for the next milestone

1. Separate agent-visible task workspace from evaluator-owned tests.
2. Use a fresh container or Git worktree for every case.
3. Verify the candidate only modifies allowlisted application paths.
4. Capture diff, tool calls, runtime, token use, and agent exit status.
5. Run hidden tests outside the agent workspace.
6. Repeat cases across seeds/runs and report confidence intervals.

## Pilot limitations

The 10 pilot cases are Python in-memory domain functions. They are not yet ASP.NET Core or HTTP integration tests. Agent execution, hidden tests, isolation, and cost tracking are not implemented.
