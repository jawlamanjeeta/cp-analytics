# CP Analytics

Real-time competitive programming analytics with deterministic event reconstruction, skill drift detection, audit logging, and replay.

## Stack

- Python
- FastAPI
- SQLite
- Pydantic
- pytest

## Architecture

Events are the source of truth.

Incoming events are:

1. validated
2. deduplicated using `event_id`
3. persisted in SQLite
4. canonicalized for conflicting submissions
5. ordered by `submission_time`
6. used to reconstruct skill state
7. evaluated for skill drift
8. recorded in an audit trail

This design ensures deterministic reconstruction even when events arrive out of order.

## Skill Score

The specification does not define an exact mathematical formula for `skill_score`.

This MVP therefore uses a deterministic rule-based formula:

- AC = 100
- WA = 0
- TLE = 0
- Skill score = average of the latest 5 canonical submissions

## Drift Detection

A regression is reported when:

- at least 3 submissions exist
- the latest submission is AC
- the score has dropped by at least 20% compared with the score three submissions back

## Installation

```bash
python -m venv .venv
```
