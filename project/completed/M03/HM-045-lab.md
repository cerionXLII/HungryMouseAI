# HM-045 · Experiment Lab and arena

Verified 2026-12-23. [Matched trials](../../../experiments/reports/EXP-004.md) and [arena](../../../experiments/reports/EXP-005.md). The production build, Ruff and 63 tests passed. Checked WebSocket rehearsal, browser comparison, replay and saved-run link. Arena uses two versions of one provider and stock prompts. The lab accepts edited prompts.

Bring forward matched runs, saved configurations and historical comparison. Test Cheese or cover? on seeds 4217–4241 with four instruction variants and two offline controls, synchronized at tick zero. Rotate order across seeds. Stop at shelter, death or five seconds. No retries, one concurrent request at 1 Hz with a separate $0.01 ceiling for the comparison. Verify locally with mock inputs before paid execution. Add a shared-world competition view using the same controller configuration.

## Related verified work

| ID | Epic | Scope |
|---|---|---|
| HM-031 | [EPIC-012 · Experiments and scenarios](../../epics/EPIC-012.md) | Run a headless scenario suite with matched repetitions in synchronized and real-time modes. Export seeds, versions and configuration. |
| HM-032 | [EPIC-013 · Historical analytics and reporting](../../epics/EPIC-013.md) | Index local runs and export CSV and JSON. Reconcile a report to original event counts and prices. |
