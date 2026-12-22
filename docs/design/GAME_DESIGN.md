# Game design

## Playable loop

Find food, conserve energy and reach shelter before capture. Hunger rises even underground. Eating reduces hunger, sprinting drains energy and resting restores it. Starvation and cat contact can kill. Record the cause and lifetime once and replace the mouse with a fresh identity under the same controller type. Decide starvation grace, burrow capacity, food competition and takeover on death during balancing.

## Starting values for playtesting

| Element | Initial proposal |
|---|---|
| Meadow | Seeded 100 × 100 m, continuous movement, bounded terrain, solid rocks, reachable spawns |
| Population | 20 mice, 3 prowling cats, 40 respawning food items, 10 burrows |
| Movement | Walk 1 m/s, sprint 3 m/s, short cat chase at 3.5 m/s |
| Escape | Cats cannot enter burrows. Tune detection, pursuit duration and recovery for plausible escapes. |
| Baselines | 10 seeded random and 10 rule-based mice, visibly labeled and switchable |

## Modes

- **Sandbox.** Start by watching. Pan, zoom, inspect, follow, pause, step one tick, restart the seed or generate a new one. Later edit food, obstacles, predators and time scale where supported. Record interventions.
- **Arena.** Compare teams in one world. For example, assign five mice each to Jev, another model, rules and random. Rotate starts across runs.
- **Scenarios.** Restart a short dilemma and swap controllers in seconds. First build “Cheese or cover?” with food ahead, an approaching cat and a reachable burrow behind.
- **Benchmark.** Run repeated controlled trials with or without graphics. See [methodology](../research/METHODOLOGY.md).

## Human play

Take over and release a mouse. Direct mode uses WASD or mouse steering and Shift to sprint under the same physical constraints. Restrict player vision and hide privileged spectator information. Timed decision mode offers the same action menu and cadence as AI. Record switches and exclude mixed-control lives from pure-policy comparisons.

## Presentation

Use a warm top-down meadow with original or procedural artwork. Give mice clear ears, tails and heading. Animate cats and mark dark entrances, cheese and obstacles distinctly. Use labels alongside controller colors. Keep danger and escape routes visible. Consider subtle vegetation, shadows and particles after readability is tested.

The collapsible dashboard shows time, population, deaths by cause, food and survival per policy. Add inference and spend when available. Inspect name, ID, age, brain, hunger, energy, heading, sight radius, remembered and visible objects, target, intention, recent events, legal actions and decision history. Compare the exact input with what changed during the wait. Never imply access to hidden model reasoning.
