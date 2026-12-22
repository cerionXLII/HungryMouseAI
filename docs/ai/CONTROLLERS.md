# Controllers and timing

## Decision contract

An asynchronous decision accepts an observation, personality instructions and a map of legal action IDs to descriptions. Return a chosen ID, optional probability distribution, optional reported confidence and sanitized provider metadata. The caller measures round-trip time with a monotonic clock.

- Observe within a proposed 8 m radius. Report self state, intention, observable objects, compass bearings relative to north, distances in meters and visible velocities. No hidden map, tracking through walls or other mice's private observations.
- Limit memory to three recent events plus a few remembered locations with age. Define exact expiry and occlusion boundaries before implementation.
- Generate options dynamically. Examples include walking to cheese, sprinting to cover, fleeing a visible cat, exploring a direction, resting, staying hidden or leaving. The engine navigates and resolves collision. The policy manages threats.
- Random and rules use the same contract as provider adapters and timed human choices. Direct steering uses the movement input path.

## Scheduler proposal

Run 30 fixed ticks per simulated second and stagger one decision per mouse per second. Continue the previous intention during inference. Allow one pending decision per mouse. Skip occupied slots without queuing. Associate replies with run, life, controller generation, observation tick and target. Discard invalid, expired or superseded answers, including vanished targets. Record skips, timeouts, failures, rejections and actual application ticks.

Use simulated ticks and seeded streams in deterministic tests. Log applied actions for live replay. In synchronized trials wait at decision boundaries without advancing the simulated world. Keep real-time deadlines, retry policy and memory expiry explicit in run configuration.

## Jev integration checkpoint

Before M02 live use, verify [Choice](https://docs.typesafe.ai/primitives/choice), [models](https://docs.typesafe.ai/models) and [pricing](https://typesafe.ai/pricing). Treat the original brief's payload and figures as examples. Use a backend async SDK or HTTP adapter. Validate responses against offered IDs and expose absent fields as unavailable. Follow [security and budgets](../development/SECURITY.md).
