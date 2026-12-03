# BUG-077: Event publication retries duplicate messages

Level: 3

## Task

Publishing an event with an existing ID must not append another event.

## Constraints

Edit only application implementation. Do not edit tests or evaluator. Preserve regression behavior.
