# BUG-075: Payment settlement replay duplicates ledger entry

Level: 3

## Task

Settle a payment ID only once even on repeated requests.

## Constraints

Edit only application implementation. Preserve regression behavior. Do not modify tests or evaluator.
