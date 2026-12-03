# BUG-072: Stale account update succeeds

Level: 3

## Task

Reject stale expected_version updates with HTTP 409.

## Constraints

Modify application implementation only. Do not edit tests, dataset metadata, evaluator, or scoring logic. Preserve regression behavior.
