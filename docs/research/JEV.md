# First Jev trial

## Scope and controls

Run a free rehearsal first. It exercises the scheduler with local rules and an artificial delay. Its latency cannot be interpreted as Jev performance. A trial restarts the current seed in meadow mode. The cyan slot replaces the first rules controller, leaving nine rules and ten random controls. Replacement lives keep the slot. Selection and camera controls remain available. Direct takeover and policy edits are disabled for the trial.

A paid trial sends one mouse's local game state, recent observations, action descriptions and instructions to TypeSafe. Keep the server on loopback. The confirmation permits one live run per server process across tabs. Stop, pause, disconnect, reset and time or request limits end scheduling. An outstanding request may still be billed. Restarting the process resets the local guard. This is not an account-wide cap.

## Contract and pricing snapshot · 2026-12-22 UTC

- Use [System One Choice](https://docs.typesafe.ai/primitives/choice) with the pinned [jev-1.16.0 model](https://docs.typesafe.ai/models), one question, standard context, one in-flight request, at least one second between sends and no retries. Stop after 60 wall seconds or 60 attempts. Abort on provider errors including rate limiting.
- [Published pricing](https://typesafe.ai/pricing) lists $0.042 per million input tokens, free output and 50% off this release through December 31, 2026 UTC. The implementation uses $0.021 during the recorded promotion and list price afterwards. Recheck prices before live runs. Treat the displayed subtotal as a calculation from input usage. No additional cache discount is assumed.
- The local budget is $0.10. Reserve 32,768 input tokens at list rate per call against the documented single-question limit. The resulting 60-call estimate is $0.08257536 at maximum context. Actual usage replaces the reservation. Missing usage keeps the reservation and is labeled unknown. Provider invoices take precedence.
- Inspect the most recent resolved call in the lab. Read trial_start, trial_sent, trial_result and trial_end in the local JSONL stream for the complete history. Rates and per-call costs use integer billionths of a dollar. Summary amounts use USD. Applied-call percentiles use nearest ranks. Throughput divides applied decisions by elapsed wall seconds. Physics step time measures server work per update. A probability describes the action distribution, never survival odds.

## Live acceptance

Record the Git revision, seed, UTC time, returned model, request count, token totals, applied count, p50 and p95, stale responses, failures and calculated spend. Compare with provider billing and rate limits. Document discrepancies before considering scale. Keep raw logs private.
