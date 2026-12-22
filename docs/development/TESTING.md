# Verification plan

M00 is documentation only. Check local links, IDs, epic coverage, status labels, imports and ignore behavior. For M01 run `uv run --frozen python -m pytest -q` and `uv run --frozen ruff check backend tests`. Follow the [quick start](../../README.md) to build and inspect the game.

| Area | Evidence required |
|---|---|
| Offline core | Fixed-seed, fixed-tick replay equality, reachable spawns, visibility boundary and occlusion, memory limits, legal actions, collisions, hunger, energy, death, replacement and pause/reset |
| Controller scheduling | No backlog, staggered calls, expiry, vanished target, previous life, controller swap and previous run rejection |
| Browser | Frontend build, component checks and browser inspection of movement, eating, chase, selection, follow, human takeover, pause, step and seed replay |
| Provider | Fake latency, timeout, malformed output, missing usage, stale reply, retry and 429. Check all stop conditions, in-flight reservations and redaction |
| Research | Recompute outcomes from fixtures. Check denominators, censoring, missing fields, matched starts and identical information |
| Distribution | Clean Windows checkout, setup and one-command offline launch without credentials or Docker |

Report commands, outcomes and gaps. Separate offline verification from any separately authorized live trial.
