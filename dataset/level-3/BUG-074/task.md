# BUG-074: Order idempotency retry duplicates records

Level: 3

## Task

Repeated order idempotency key must not create another order.

## Constraints

Only modify application implementation. Do not edit tests, dataset metadata, evaluator, or scoring logic. Preserve regression behavior.
