# Open backlog

All rows are **todo** unless marked active, blocked or verifying. Each row gives the acceptance check. Follow the [workflow](../CONTRIBUTING.md) and [roadmap](../docs/ROADMAP.md). IDs persist across changes in priority. M00 is [completed](completed/M00/HM-000-foundations.md).

## M01 — Offline meadow

[Active plan and verified items](active/HM-001-meadow.md). Remaining checks include asynchronous replies, fresh-machine launch and hosted CI.

| ID | Epic | Work and acceptance |
|---|---|---|
| HM-009 | [EPIC-004 · Interchangeable brains](epics/EPIC-004.md) | Stagger decisions, retain intentions and invalidate late replies. Test pending limits, expired targets, reset and death. |
| HM-041 | [EPIC-017 · Open source and developer experience](epics/EPIC-017.md) | Confirm provisional stack and game rules, document Windows setup and one-command launch. Verify on a clean keyless checkout. |
| HM-042 | [EPIC-017 · Open source and developer experience](epics/EPIC-017.md) | Add offline tests, frontend build and repository checks in CI. Verify generated data and secrets stay untracked. |

## M02 — First live brain

| ID | Epic | Work and acceptance |
|---|---|---|
| HM-015 | [EPIC-007 · AI provider integrations](epics/EPIC-007.md) | Verify current Choice schema, model IDs and pricing. Test an asynchronous backend adapter with malformed, delayed, stale, missing-usage, timeout and 429 responses. |
| HM-016 | [EPIC-007 · AI provider integrations](epics/EPIC-007.md) | Run the separately authorized one-mouse trial alongside controls. Check caps, latencies, failures and billing before scaling. |
| HM-019 | [EPIC-008 · Brain inspector](epics/EPIC-008.md) | Display the original input, alternatives, probabilities, latency and applied or discarded result. Verify against stored events. |
| HM-021 | [EPIC-009 · Metrics and event collection](epics/EPIC-009.md) | Instrument requests, response timing, usage, errors, skipped work and system load. Check aggregation with known fixtures. |
| HM-023 | [EPIC-010 · Costs and budgets](epics/EPIC-010.md) | Add versioned prices, usage provenance, preflight estimates and request-level reconciliation. Test zero, unknown, cached and retry costs. |
| HM-024 | [EPIC-010 · Costs and budgets](epics/EPIC-010.md) | Enforce duration, request, spend, concurrency and rate caps. Test pause, cap, reset and disconnect with in-flight requests. |
| HM-027 | [EPIC-011 · Live dashboard and leaderboard](epics/EPIC-011.md) | Show latency percentiles, effective throughput, stale responses, spend and remaining budget. Verify unknown-cost display. |

## M03 — Competition

| ID | Epic | Work and acceptance |
|---|---|---|
| HM-011 | [EPIC-005 · Human player and spectator](epics/EPIC-005.md) | Offer timed human choices from the AI action set. Verify equal information and separate leaderboard labels. |
| HM-014 | [EPIC-006 · Rendering and spectator experience](epics/EPIC-006.md) | Add sandbox population and terrain controls, time controls where supported and event highlights. Mark edited runs. |
| HM-017 | [EPIC-007 · AI provider integrations](epics/EPIC-007.md) | Add a second adapter and staged concurrency tests. Document sustainable rate, costs and provider limits before 20 live mice. |
| HM-025 | [EPIC-010 · Costs and budgets](epics/EPIC-010.md) | Expose per-model limits, optional daily limits, projections and stop policies. Verify explicit fallback labels. |
| HM-028 | [EPIC-011 · Live dashboard and leaderboard](epics/EPIC-011.md) | Compare teams, modes and controllers live. Verify sorting, denominators and separate human categories. |
| HM-030 | [EPIC-012 · Experiments and scenarios](epics/EPIC-012.md) | Configure shared arena teams and rotate starting positions. Record assignments and interventions. |
| HM-043 | [EPIC-017 · Open source and developer experience](epics/EPIC-017.md) | Document a sample controller and custom scenario with contract tests. Verify a contributor can run both offline. |

## M04 — Laboratory

| ID | Epic | Work and acceptance |
|---|---|---|
| HM-022 | [EPIC-009 · Metrics and event collection](epics/EPIC-009.md) | Validate behavioral measures, denominators, missing values and censoring using controlled trajectories. |
| HM-031 | [EPIC-012 · Experiments and scenarios](epics/EPIC-012.md) | Run a headless scenario suite with matched repetitions in synchronized and real-time modes. Export seeds, versions and configuration. |
| HM-032 | [EPIC-013 · Historical analytics and reporting](epics/EPIC-013.md) | Index local runs and export CSV and JSON. Reconcile a report to original event counts and prices. |
| HM-033 | [EPIC-013 · Historical analytics and reporting](epics/EPIC-013.md) | Build survival, latency, throughput, spending and behavioral views. Include sample sizes, uncertainty and system diagnostics. |

## M05 — Behavioral research

| ID | Epic | Work and acceptance |
|---|---|---|
| HM-035 | [EPIC-014 · Replay and alternative decisions](epics/EPIC-014.md) | Record snapshots and applied actions. Rewind a live run without calling a provider. |
| HM-036 | [EPIC-014 · Replay and alternative decisions](epics/EPIC-014.md) | Branch legal first actions over matched five-second continuations. Report uncertainty and assumptions. |
| HM-037 | [EPIC-015 · Personalities and behavior](epics/EPIC-015.md) | Compare five personalities in balanced cohorts with repeated seeds. |
| HM-038 | [EPIC-015 · Personalities and behavior](epics/EPIC-015.md) | Compare text, JSON, grid and image observations for equivalent information. Test adaptive and event-driven cadence separately. |

## M06 — Ecosystem

| ID | Epic | Work and acceptance |
|---|---|---|
| HM-039 | [EPIC-016 · Ecosystem and reproduction](epics/EPIC-016.md) | Isolate thirst, smell, hearing, traps, daylight and food memory as optional experiments. Recheck baseline replay. |
| HM-040 | [EPIC-016 · Ecosystem and reproduction](epics/EPIC-016.md) | Explore inherited traits and mutation. Track lineages and distinguish population growth from survival. |
