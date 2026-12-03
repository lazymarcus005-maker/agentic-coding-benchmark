# BUG-067: Future-dated webhook accepted

Level: 2

## Task

Reject webhook timestamps later than the server clock.

## Constraints

Only edit application implementation. Preserve regression behavior. Do not modify tests or evaluator.
