# Measurement catalogue

Proposed measures, with no live results yet. Use [methodology](METHODOLOGY.md) for cohort design. Label simulated seconds, wall seconds and per-mouse exposure separately.

| Family | Measures and interpretation |
|---|---|
| Survival | Alive at fixed horizons such as 1, 5, 10 and 30 min, survival curves, completed lifetime mean, median, longest and distribution, active ages, deaths by cause per mouse-hour. Keep censored lives in survival analysis. |
| Foraging and escape | Food eaten divided by total simulated mouse-minutes, escapes divided by eligible resolved threat episodes, unresolved encounters separately. Define threat start, overlap and safe interval before comparing. |
| Decisions | Detection to first applied response, threat response rate, action frequencies, successful target arrival, invalid choices, stale or wasted actions, reversals, repeated-state consistency and risky approaches. Define windows and outcome rules before interpreting intent. |
| Uncertainty | Returned selected and alternative probabilities, reported confidence, top-two margin, entropy and changes near threats. Missing fields are unavailable. Action probabilities do not predict survival. |
| Behavior | Distance, explored area, routes, proximity to shelter and peers, shelter and sprint time, hunger, energy, energy use per distance, near misses and food collection. Define near-miss thresholds in configuration. |
| Inference | Monotonic round-trip latency in ms, mean, min, max, p50, p90, p95, p99 and jitter. Count requested, completed and applied decisions per wall second. Track pending peak, retries, skips, errors, 429s, invalid, expired and timeout rates with explicit denominators. |
| System | Actual tick rate, tick duration, FPS, CPU, memory, scheduling delay, socket latency, pending calls and simulation to wall-time ratio. Report sustained throughput and degradation by population. |

## Cost attribution

Record input, output and cached tokens when provided, request count including retries, rate units, price version, currency, billing timestamp and source. Classify API cost as provider-reported, calculated from usage, estimated, unknown or confirmed zero for offline and human controllers. Keep local compute expense separate. Never replace missing billing data with zero.

Report session spend, outstanding reservations, remaining budget, projected cost per wall hour and simulated hour, cost per request, applied decision, mouse-minute, mouse-hour, food item and successful escape. Include discarded and failed billable calls in totals. Show wasted cost separately. Compare incremental spend against measured survival gain only with a stated baseline and positive gain. Undefined ratios remain unavailable.

## Event evidence and views

Capture schema version, run, seed, tick, life, controller, model, observation, memory, instructions, offered actions, request and response times, selection, probabilities, confidence, outcome, application tick, rejection reason and usage. Join sanitized events by request ID. Configure retention and size limits. Record state snapshots for later replay.

Start with a collapsible live leaderboard. Later add overview, survival, inference, behavior, decision timeline, costs, experiments and system views. Include latency histograms, throughput by population, movement and death heatmaps, action distributions, cumulative spending and survival versus latency or cost.
