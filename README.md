# Hungry Mouse

Watch a mouse choose between cheese and cover while a cat closes in. Take over the mouse yourself, or compare how quickly different AI models react, how long they survive and what their decisions cost.

**Milestone 3 · Experiments and arena.** Starts offline on loopback. No Docker or key is needed for play, testing or rehearsals. Paid providers require separate confirmation.

## Windows quick start

Install uv, Python 3.12 or 3.13 and Node.js 22.12+ with npm. From the repository root in PowerShell, run setup once and start the game.

```powershell
.\setup.ps1
.\start.ps1
```

Open [the meadow](http://127.0.0.1:8765/). Each tab starts a separate simulation. Refreshing starts over. Stop the server with Ctrl+C. Subsequent launches need only `.\start.ps1`. Rebuild after frontend changes with `npm.cmd --prefix frontend run build`.

- Click a mouse and select **Follow** or **Play as**. Move with WASD, hold Shift to sprint and stand still to recharge. Touch cheese to eat and enter a burrow for cover. Hunger continues underground. Release returns control to the previous policy.
- Drag to pan, scroll to zoom, pause to step one tick at a time. Restart replays the original seed and assignments. Shuffle creates a new seed.
- Try **Cheese or cover?**. Pick a controller or take over before pressing Play. The rule controller runs left for cover. Compare the same start with a different choice.
- Expand **Survival by controller** for completed lifetimes and deaths. Mixed lives include mid-life controller changes. The inspector shows current legal choices. Local event logs under `data/logs/` retain observations at decision time. These files grow during play and can be removed after stopping.

## Experiments and arena

Open [Experiments](http://127.0.0.1:8765/?lab) to run matched single-choice trials. Start with the two free controllers, then optionally select Jev and GPT-6 Luna variants. Set `TYPESAFE_API_KEY` for Jev or `OPENAI_API_KEY` for Luna in the ignored root `.env` and reload the lab. Matching variants share the same instructions and observation. See the [first comparison](experiments/reports/EXP-006.md). Synchronized timing applies a choice at tick zero. Real time converts measured delay to physics ticks before applying it. Each encounter ends after five simulated seconds, death or reaching cover in a predator scene.

Expand a controller row for its action distribution. Select a decision to replay it without inference. Run history supports comparisons, setup reuse and CSV or JSON downloads. Raw records and custom prompts stay under ignored `data/experiments/`. Edited prompts go to TypeSafe on paid runs. Keep them free of secrets. Replay uses the installed physics version.

Lab budgets apply per run. Up to 100 paid calls, one at a time at 1 Hz with no retries. Estimates assume 750 input tokens and 16 output tokens for Luna. Each request reserves the full Jev single-question context or 8,192 Luna input tokens at the cache write rate plus 64 output tokens. Luna rejects requests over 6,000 bytes. Missing usage keeps the reservation and leaves cost unknown. Stop or disconnect cancels further scheduling. An outstanding request can still be billed.

In the meadow, expand **Competition arena** for two test slots alongside Rules and Random. Free rehearsals use delayed rules. Paid matches use Jev 1.16 and 1.14 with the same stock prompt. Swap slots when repeating. All mice decide every two seconds. The match shares the Decision lab's one-live-run-per-server guard. Separate experiment budgets are independent.

See the [prompt results](experiments/reports/EXP-004.md) and [arena results](experiments/reports/EXP-005.md).

## Decision lab

Select **Cheese or cover?** before starting the lab to compare one held decision against Rules and Random. Each run ends at capture, shelter or five simulated seconds. Regular play still allows repeated decisions. See [the first five live encounters](experiments/reports/EXP-003.md).

Select **Rehearse for free** to restart the seed with one cyan mouse running local rules with a 150 ms delay. In Meadow mode the other 19 mice use immediate offline decisions. Expand the latest call to inspect the input, selected action and outcome. Press **Stop** to freeze results. Exit resets the current scene.

For an optional live run, copy [.env.example](.env.example) to an ignored `.env` in the repository root and set `TYPESAFE_API_KEY` locally. Never share keys in chat or commit them. Restart the server and open **Live trial**. Review the [trial protocol and billing assumptions](docs/research/JEV.md) before confirming. See the [first live run](experiments/reports/EXP-002.md) for measurements and billing limitations.

Run `uv run python -m pytest -q` for offline checks.

| Start here | What you'll find |
|---|---|
| [Vision](docs/VISION.md) · [Roadmap](docs/ROADMAP.md) | Gameplay, research goals and delivery order |
| [Status](project/STATUS.md) · [Backlog](project/BACKLOG.md) | Current work, open questions and acceptance criteria |
| [Documentation](docs/README.md) · [Decisions](docs/decisions/README.md) | Design, experiments and provisional architecture |
| [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) | How to participate and what changed |

Licensed under the [BSD 3-Clause License](LICENSE).
