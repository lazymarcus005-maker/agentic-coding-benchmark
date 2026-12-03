# Architecture

```text
dataset/manifest.json
       |
       v
case metadata + task.md
       |
       v
benchmark.runner (baseline dry-run)
       |
       v
build -> FAIL_TO_PASS -> PASS_TO_PASS
       |
       v
results/latest.json
       |
       v
GitHub Actions quality gate
```

Future: per-case isolated workspace, coding-agent adapter, independent hidden evaluator, metrics aggregation, dashboard.

The current pilot intentionally evaluates the unmodified defective baseline. Its reported 0% resolved rate is not an agent benchmark score.
