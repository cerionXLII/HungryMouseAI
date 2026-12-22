# Contributing

Start with [status](project/STATUS.md), [roadmap](docs/ROADMAP.md) and the [shared working agreements](AGENTS.md). Public issues are for suggestions and bug reports. Link related issues in the repository backlog, which tracks accepted development work.

## Work lifecycle

1. Check for an existing item. Allocate the next unused HM number across backlog, active, completed and archive records. Never reuse IDs. Link the epic and state a testable outcome.
2. Keep the item in [BACKLOG.md](project/BACKLOG.md) until verified. Link a substantial [plan](project/templates/TASK.md) as `project/active/HM-NNN-title.md`. Mark active, blocked or verifying there and in the backlog. Record what would unblock it.
3. Update specifications, tests and relevant decision records alongside changes. Explain the goal, checks, limitations and any cost implications in your pull request. Read [security](docs/development/SECURITY.md) before sharing logs.
4. After verification, move the plan to `project/completed/MNN/`, remove the open row and update [status](project/STATUS.md). For small items record the ID and check in the monthly log instead.
5. For cancelled, duplicate or superseded work, preserve the ID and reason in `project/archive/` with a replacement link if relevant. Fix links when moving files.
6. Summarize meaningful progress in `project/logs/YYYY-MM.md`. Reserve [CHANGELOG.md](CHANGELOG.md) for user-facing changes. Git tracks individual edits.

Use [epic](project/templates/EPIC.md) and [experiment](project/templates/EXPERIMENT.md) templates for larger proposals. Keep instructions and history separate. Avoid copying the backlog into other documents.
