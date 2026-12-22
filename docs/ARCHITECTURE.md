# Proposed architecture

These are working choices for review before implementation. See [ADR-0005 through ADR-0010](decisions/README.md). M01 implements Python, FastAPI, WebSockets and React with [Canvas 2D](decisions/ADR-0013.md) and CSS. The table describes the longer-term proposal.

| Boundary | Proposed tools | Responsibility |
|---|---|---|
| Headless core | Python 3.12 | Fixed ticks, seeded world, entities, perception, physics and events |
| Local server | FastAPI, asyncio, Pydantic | Validate commands, coordinate policies, serve configuration and experiments, stream snapshots and input over WebSockets |
| Browser | TypeScript, Vite, npm, PixiJS | Interpolate world updates, animate sprites, capture human input |
| Interface | React, Tailwind CSS, Apache ECharts | Controls, inspector, charts and reports outside the rendering loop |
| Evidence | JSONL then SQLite, optional Parquet | Local event stream, indexed run summaries and larger datasets |
| Analysis | Polars, NumPy, SciPy as needed | Aggregation, distributions and uncertainty |
| Tooling | uv, pytest, Vitest, Playwright, GitHub Actions | Reproducible dependencies, unit tests, browser checks and offline CI |

## Flow

The backend advances the world and sends snapshots at a proposed 15–30 Hz. The browser targets 60 FPS. Apply human commands on physics ticks and measure latency before considering prediction. Web clients get authorized views only. A headless runner drives the same simulation without a browser or server dependency in the core.

Policies consume immutable observations. Provider adapters handle authentication and translation. The scheduler validates replies before application. Record events at the source so dashboards and offline reports can reconcile the same data.

## Planned layout and launch

Use backend modules for simulation, entities, controllers, providers, experiments, analytics and API. Separate frontend game rendering, input, components and dashboard. Add scenarios and scripts when used. Target Windows 11 with PowerShell setup and a single start command after setup. Publish verified commands in the root README during M01. No Docker. Consider other operating systems, packaged distribution and a benchmark CLI later.
