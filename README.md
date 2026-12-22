# Hungry Mouse

Watch a mouse choose between cheese and cover while a cat closes in. Take over the mouse yourself, or compare how quickly different AI models react, how long they survive and what their decisions cost.

**Milestone 1 · Playable offline preview.** Runs on loopback with two local policies. No Docker, keys or paid calls. Live providers are planned.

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

Run `uv run python -m pytest -q` for offline checks. Next up are asynchronous controller validation and fake-provider testing before any live trial.

| Start here | What you'll find |
|---|---|
| [Vision](docs/VISION.md) · [Roadmap](docs/ROADMAP.md) | Gameplay, research goals and delivery order |
| [Status](project/STATUS.md) · [Backlog](project/BACKLOG.md) | Current work, open questions and acceptance criteria |
| [Documentation](docs/README.md) · [Decisions](docs/decisions/README.md) | Design, experiments and provisional architecture |
| [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) | How to participate and what changed |

Licensed under the [BSD 3-Clause License](LICENSE).
