# M01 offline meadow · verified

Scope covers the M01 rows in [backlog](../../BACKLOG.md). First implement deterministic fixed-tick survival and local decisions. Then expose a per-connection WebSocket session, render an interactive meadow, add human play, inspector and scenario. Verify replay, lifecycle, launch, browser and build. Keep live providers disabled and record incomplete acceptance checks separately.

## Verified offline slice

Windows setup, production build, browser play and 25 automated checks passed. See the [run log](../../logs/2026-12.md).

| ID | Epic | Implemented scope |
|---|---|---|
| HM-001 | [EPIC-001 · Living world](../../epics/EPIC-001.md) | Generate bounded terrain, rocks and reachable spawns. A seed reproduces the layout. |
| HM-002 | [EPIC-001 · Living world](../../epics/EPIC-001.md) | Resolve continuous movement, collisions, food respawns and burrow exclusion. Test edges and blocked routes. |
| HM-003 | [EPIC-001 · Living world](../../epics/EPIC-001.md) | Tune roaming, pursuit and disengagement. Demonstrate both capture and escape in seeded encounters. |
| HM-004 | [EPIC-002 · Mouse life and survival](../../epics/EPIC-002.md) | Implement eating, hunger in shelter, sprint drain and resting. Test resource bounds and starvation. |
| HM-005 | [EPIC-002 · Mouse life and survival](../../epics/EPIC-002.md) | Record capture or starvation and replace the mouse with a fresh ID. Verify population and lifetime accounting. |
| HM-006 | [EPIC-003 · Perception, memory and actions](../../epics/EPIC-003.md) | Test sight boundaries, occlusion, relative bearings, observable velocities and memory expiry. |
| HM-007 | [EPIC-003 · Perception, memory and actions](../../epics/EPIC-003.md) | Generate legal actions and resolve target navigation. Verify that navigation never chooses evasive strategy. |
| HM-008 | [EPIC-004 · Interchangeable brains](../../epics/EPIC-004.md) | Implement seeded random and rule policies. Verify replay and switching in a labeled 10/10 population. |
| HM-010 | [EPIC-005 · Human player and spectator](../../epics/EPIC-005.md) | Support takeover, steering, sprint and release. Verify camera follow, restricted view and restoration of the previous policy. |
| HM-012 | [EPIC-006 · Rendering and spectator experience](../../epics/EPIC-006.md) | Animate recognizable mice, tails, ears, headings, cats, food, rocks and burrows. Check a chase visually. |
| HM-013 | [EPIC-006 · Rendering and spectator experience](../../epics/EPIC-006.md) | Implement zoom, pan, follow, pause, step and seed controls. Verify paused state and deterministic restart. |
| HM-018 | [EPIC-008 · Brain inspector](../../epics/EPIC-008.md) | Inspect selected identity, sight, memory, target, recent events, legal actions, resources and last choice. Show missing confidence explicitly. |
| HM-020 | [EPIC-009 · Metrics and event collection](../../epics/EPIC-009.md) | Log versioned local JSONL events and derive population, food, survival and cause totals. Reconcile against a fixed replay. |
| HM-026 | [EPIC-011 · Live dashboard and leaderboard](../../epics/EPIC-011.md) | Show elapsed time, policy, population, deaths, food and survival. Check totals after replacement and collapse the panel. |
| HM-029 | [EPIC-012 · Experiments and scenarios](../../epics/EPIC-012.md) | Build Cheese or cover? and verify rapid reset and controller swaps with identical initial placement. |
| HM-034 | [EPIC-014 · Replay and alternative decisions](../../epics/EPIC-014.md) | Replay fixed offline ticks and compare ordered state and events without wall-clock fields. |
| HM-009 | [EPIC-004 · Interchangeable brains](../../epics/EPIC-004.md) | Stagger decisions, retain intentions and invalidate late replies. Test pending limits, expired targets, reset and death. |
| HM-041 | [EPIC-017 · Open source and developer experience](../../epics/EPIC-017.md) | Confirm provisional stack and game rules, document Windows setup and one-command launch. Verify on a clean keyless checkout. |
| HM-042 | [EPIC-017 · Open source and developer experience](../../epics/EPIC-017.md) | Add offline tests, frontend build and repository checks in CI. Verify generated data and secrets stay untracked. |

The pushed preview passed clean local Windows setup and hosted CI. Follow-up controller tests bring the local suite to 33. Async controllers are injectable for testing. The browser continues to use the immediate offline policies. No paid inference is enabled.
