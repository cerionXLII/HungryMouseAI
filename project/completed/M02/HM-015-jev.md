# M02 · First live brain

Implement HM-015, 019, 021, 023, 024 and 027 against simulated HTTP and a free rehearsal. Compare measured outcomes with logs. HM-016 requires separate authorization for one live trial. No provider traffic during development.

## Verified with offline rehearsal and mock transport

| ID | Epic | Scope |
|---|---|---|
| HM-015 | [EPIC-007 · AI provider integrations](../../epics/EPIC-007.md) | Verify current Choice schema, model IDs and pricing. Test an asynchronous backend adapter with malformed, delayed, stale, missing-usage, timeout and 429 responses. |
| HM-019 | [EPIC-008 · Brain inspector](../../epics/EPIC-008.md) | Display the original input, alternatives, probabilities, latency and applied or discarded result. Verify against stored events. |
| HM-021 | [EPIC-009 · Metrics and event collection](../../epics/EPIC-009.md) | Instrument requests, response timing, usage, errors, skipped work and system load. Check aggregation with known fixtures. |
| HM-023 | [EPIC-010 · Costs and budgets](../../epics/EPIC-010.md) | Add versioned prices, usage provenance, preflight estimates and request-level reconciliation. Test zero, unknown, cached and retry costs. |
| HM-024 | [EPIC-010 · Costs and budgets](../../epics/EPIC-010.md) | Enforce duration, request, spend, concurrency and rate caps. Test pause, cap, reset and disconnect with in-flight requests. |
| HM-027 | [EPIC-011 · Live dashboard and leaderboard](../../epics/EPIC-011.md) | Show latency percentiles, effective throughput, stale responses, spend and remaining budget. Verify unknown-cost display. |

See [protocol](../../../docs/research/JEV.md) and [local verification](../../logs/2026-12.md). HM-016 ran with explicit authorization. See the [experiment report](../../../experiments/reports/EXP-002.md). Provider invoice and organization limits are unverified. System timing is physics step duration. The provider has no automatic retries.
