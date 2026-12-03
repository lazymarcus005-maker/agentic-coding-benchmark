# BUG-048: Password reset token valid at expiration

Level: 2

## Task

Reject reset tokens at the exact TTL boundary.

## Constraints

Only edit application implementation. Preserve regression behavior. Do not modify tests or evaluator.
