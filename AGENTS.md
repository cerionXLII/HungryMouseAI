# Working on Hungry Mouse

Build an enjoyable spectator and player game that measures decision quality, latency and cost. Preserve both purposes when reviewing changes.

## Start here

1. Read [status](project/STATUS.md) and check `git status --short`. Preserve unrelated work.
2. Follow the user's current scope. A backlog item or the [original brief](HUNGRY_MOUSE.md) alone does not authorize implementation.
3. Find the relevant [backlog](project/BACKLOG.md) item, epic and active plan. Use the [docs index](docs/README.md) to load relevant specifications and [decisions](docs/decisions/README.md).
4. Treat accepted decisions as current constraints. Proposed choices and numeric defaults are open for review. Flag conflicts and significant unresolved trade-offs.

## Working agreements

- Keep changes focused. Use clear domain names, explicit units and typed boundaries. Separate simulation, rendering, provider integration and measurement.
- Keep offline runs deterministic and headless. Use seeded randomness and simulation ticks. Keep wall-clock measurements separate.
- Give decision controllers identical observations and legal actions. Keep hidden state out of prompts. Label human direct play separately.
- Never block real-time physics on inference. Record requested and applied decisions separately.
- Preserve missing values. Never invent probabilities, token counts, costs, test results or model performance.
- Keep offline mode the default. Do not incur charges during setup, tests or routine development. Use fake providers.
- Use only backend environment variables or Git-ignored private configuration for credentials. Never expose them in browser code, output, logs, fixtures, prompts, exports or commits.
- Keep generated data under ignored `data/`. Inspect staged changes for sensitive material. See [security](docs/development/SECURITY.md).
- No Docker dependency. Keep the local Windows workflow straightforward.

## Work and decisions

- Follow [contribution workflow](CONTRIBUTING.md). Use stable HM IDs. Keep the backlog limited to outstanding work.
- For substantial work create a plan from the [task template](project/templates/TASK.md) under `project/active/`. Track progress, blockers and verification there. Small fixes can use the issue or backlog entry.
- Record significant choices in an [ADR](docs/decisions/TEMPLATE.md). Do not silently promote proposals. Retain old reasoning and link replacements.
- Update the current design when behavior changes. Record genuine compromises in [technical debt](project/TECH_DEBT.md).
- For experiments use the [experiment template](project/templates/EXPERIMENT.md). Publish only reviewed, sanitized summaries.

## Finish

- Check acceptance criteria and run relevant checks from [testing](docs/development/TESTING.md). Report commands, outcomes and unverified behavior.
- Keep incomplete work open. Move verified plans into the milestone's completed folder and remove finished entries from the backlog.
- Update status and the monthly log for significant progress. Add user-visible changes to the changelog.
- Keep this file short and stable. Claude imports it through [CLAUDE.md](CLAUDE.md).
