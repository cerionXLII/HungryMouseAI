# Hungry Mouse

> **Historical project brief.** Preserved for design context. The original task below is retired. Follow [AGENTS.md](AGENTS.md) and [current status](project/STATUS.md) for current scope. Sample requests, prices and tuning values are illustrative.

## Why build it

Watch 20 mice compete for food and shelter in a living 2D meadow. Find out how fast TypeSafe AI's Jev makes decisions, how well those decisions keep mice alive, and what they cost. Clicking a mouse should explain what it could perceive, which actions it could choose, and what happened while it waited for an answer.

This is a handoff from a design conversation. No implementation or live Jev measurements are assumed. The game and the Jev experiment are the goal. The numbers and stack below are proposed starting points. Adjust them when playtesting supports a change.

## Original first task for Codex (retired)

Build milestone 1 in the current folder. Inspect existing files first and preserve unrelated work. Implement, run, test and visually check the result. Leave a short Windows quick start and record the next step in the README. Keep this brief in the project for future sessions.

### Milestone 1 — playable offline simulation

- Target Windows 11. Suggested stack is Python 3.12 with FastAPI, asyncio and WebSockets for the simulation, and TypeScript with Vite and PixiJS for the browser. Keep the simulation usable headlessly. Provide a single PowerShell launch command after setup.
- Show a warm, playful, top-down meadow with recognizable animated mice, prowling cats, cheese, rocks and dark burrow entrances. Give mice ears, tails and a clear heading. Keep the world prominent. Use original artwork or procedural drawing. Make nearby threats and escape routes easy to see.
- Start with a seeded 100 × 100 m world, 20 mice, 3 cats, 40 respawning food items and 10 burrows. Use continuous movement, solid rocks, bounded terrain and reachable spawn points. Walk at 1 m/s, sprint at 3 m/s, and give cats a short chase at 3.5 m/s. Tune pursuit so escape is possible. Cats cannot enter burrows. Hunger increases even in shelter. Food reduces hunger, sprinting drains energy, rest restores it. Starvation and capture can kill. Record each death and replace the mouse with a fresh ID to keep the workload stable.
- Implement two interchangeable offline policies, seeded random and rule-based. Split 10/10 initially, clearly identify each and allow switching. Both get exactly the observations and legal actions a future Jev mouse would get. Let the engine navigate to a chosen target and resolve collisions. Leave threat avoidance to the policy.
- Support pause, single-step while paused, restart with the same seed, new seed, and click to inspect or follow a mouse. Show its sight radius, current target, observed objects, hunger, energy, recent events, legal actions and last decision. Label unavailable probabilities as unavailable. Never display invented inference data.
- Include a repeatable scenario called “Cheese or cover?” with food ahead, an approaching cat and a reachable burrow behind the mouse. Make it possible to restart and compare controllers in seconds.
- Show elapsed simulation time, population, deaths by cause, food eaten and survival by policy. Record lifetimes separately from still-living mice. Keep the raw data available in a local event log, initially JSON Lines.

**Definition of done.** A first-time user can launch locally without API keys or paid calls, see movement and food consumption, select a mouse, observe a chase, and replay a seed. Test deterministic headless replay for a fixed number of ticks, visibility boundaries, legal actions, collisions, death and respawn, and pause/reset. Run the frontend build and inspect the running app in a browser if available. Report commands, test results and any unverified behavior.

## Brain interface and timing

Use an async decision function accepting an observation, personality instructions and a map of legal action IDs to descriptions. Return the chosen action ID, optional probability distribution, optional confidence, and provider metadata. Measure round-trip latency with a monotonic clock in the caller. Keep the simulation running while the policy thinks.

Start with 30 fixed physics updates per simulated second, smooth interpolated rendering at a target of 60 FPS and one decision per mouse per second. Stagger mice across that second. Continue the previous intention until a valid new action arrives. Limit each mouse to one pending decision. Reject responses from an earlier run or life, expired observations or vanished targets. Log skipped decisions, timeouts and discarded answers. Never queue a backlog. For reproducible offline tests, use simulation ticks and seeded randomness. For replay of live runs, record when actions were applied.

Each mouse sees only its local surroundings within 8 m. Use compass bearings relative to north, distances in meters and observable velocities. Cap memory at three recent events plus a few remembered locations with age. No hidden game state, perfect tracking through walls or other mice's private observations.

Example Jev request for one mouse in an open patch of ground. Generate the action options dynamically.

```json
{
  "model": "jev-1.16.0",
  "state": {
    "self": {"hunger": 78, "energy": 65, "heading": "N"},
    "visible": [
      {"id": "food1", "type": "cheese", "bearing": "NW", "meters": 2.2},
      {"id": "cat1", "type": "cat", "bearing": "N", "meters": 4.1, "heading": "S", "speed_mps": 2.5},
      {"id": "hole1", "type": "burrow", "bearing": "SW", "meters": 4.5}
    ],
    "intention": "walk to food1",
    "recent": ["Cat appeared just now"]
  },
  "questions": {
    "action": {
      "type": "choice",
      "instructions": "Survive as long as possible. Hunger at 100 causes damage. Cheese reduces hunger. Sprinting spends energy. Cats kill on contact. Burrows exclude cats. Choose the next action.",
      "criteria": {
        "walk_food1": "Walk to the cheese and eat it",
        "run_hole1": "Sprint to the burrow and enter it",
        "flee_cat1": "Sprint directly away from the cat",
        "rest": "Stop and recover energy"
      }
    }
  }
}
```

## Milestone 2 — test Jev in a controlled run

1. Verify the current [Choice request format](https://docs.typesafe.ai/primitives/choice), [model IDs](https://docs.typesafe.ai/models) and [pricing](https://typesafe.ai/pricing). Use the async SDK or HTTP from the backend. Read TYPESAFE_API_KEY from the server environment only. Ignore local secret files in Git. Keep offline mode the default.
2. Test the adapter against a fake provider with delays, timeouts, missing usage, stale replies and 429 responses. Add a visible live-mode switch with request and duration limits. Do not incur charges during setup. Start the first user-enabled trial with one Jev mouse for 60 seconds, at most 60 requests including retries, alongside offline controls. Stop scheduling paid calls on pause, cap, reset or disconnect.
3. Display and log the returned probabilities and confidence alongside the exact observation used, selected action, applied action, latency, request count, token usage when provided and estimated USD cost. Separate p50 and p95 latency, completed decisions per second, stale answers and failures. Choice probabilities do not estimate the mouse's chance of surviving.
4. Scale to 20 Jev mice only after checking measured latency, cost and rate limits. At 1 Hz this is 20 requests/s and 72,000 requests/hour. At an assumed 400 billed input tokens per request and $0.042 per million, budget $1.2096/hour before retries. This is a planning estimate. Use measured usage and current pricing for the dashboard.
5. Compare the same starting scenes with each policy. Run a fixed-step mode that waits for decisions to isolate decision quality, and real-time mode to measure the cost of delay. Compare survival at a fixed time, food per mouse-minute and escape rate over repeated matched seeds. Log policy, model version, seed and configuration.

## Later experiments

- Compare compact natural language, relative JSON, an 11 × 11 grid and rendered images. Keep the underlying information equivalent where possible.
- Try intervals of 0.5 s during danger, 2 s while exploring and 10 s in shelter. Add event-triggered updates. Measure response time against survival and cost.
- Give four mice each of five personalities. Compare cautious, food-driven, curious, survival-focused and opportunistic instructions. Rotate starting positions.
- Add thirst, smell, hearing, traps, changing daylight and remembered food safety. Try low-level steering and high-level goals alongside target selection.
- Replay a snapshot with different legal first actions, fixed continuation policies and matched randomness. Estimate survival over the next five seconds and compare the selected action to alternatives.
- Explore reproduction and inherited personality mutations once baseline behavior is measurable.
