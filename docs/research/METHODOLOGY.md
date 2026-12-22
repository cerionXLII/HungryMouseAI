# Research methodology

## Questions

Can Jev beat rules or random? Can lower latency outweigh weaker choices? How do survival and cost change with decision frequency and concurrent population? Does a controller adapt to hunger, exhaustion and surprise? Do instructions produce distinct behaviors? Which configurations offer useful survival gains at low cost?

## Comparisons

1. Predefine scenario, outcome, exposure, repetitions, stopping conditions, seeds and exclusions. Record Git revision, versions, configuration, policy, personality, information format, population, prices and hardware context.
2. Use matched starts across policies. Rotate positions, preserve observation and action parity and separate direct human steering from timed human choices. Shared arena competitors influence each other. Treat those standings as descriptive.
3. Run synchronized trials that freeze simulated time while waiting to isolate choice quality. Repeat in real time to observe delay and lost opportunities. Report timeouts and differences in applied actions.
4. Compare fixed-horizon survival, food per mouse-minute and escape rate across repetitions. Report sample sizes and uncertainty by independent run or matched seed. Keep replacements distinct from the original cohort. Record living mice as right-censored at observation end.
5. Preserve failed trials, interventions and exclusions. Report trade-offs across latency, survival and cost without an unvalidated composite score.

## Scenario catalogue

| Scenario | Primary test |
|---|---|
| Cheese or cover? | Risk assessment with food ahead, approaching cat and cover behind |
| The Ambush | Reaction to sudden danger |
| The Last Cheese | Competition for one resource |
| Exhausted | Energy management |
| The Long Way Home | Planning around obstacles |
| Starving in Safety | Leaving cover under hunger pressure |
| Two Cats, One Mouse | Multiple threats |
| Where Was That Cheese? | Memory after losing sight |

## Later studies

Compare compact prose, relative JSON, an 11 × 11 grid and rendered images while matching information. Vary decision cadence separately, starting with 0.5 s during danger, 2 s exploring and 10 s in shelter. Test event triggers and compare low-level steering with target selection and higher-level goals.

Rotate four mice each through cautious, food-driven, curious, survival-focused and opportunistic instructions. For alternative actions, branch a recorded snapshot over legal first choices with fixed continuation policies and matched randomness. Estimate five-second survival with uncertainty. Label these as simulated estimates.

Revisit thirst, smell, hearing, traps, daylight, remembered food safety, reproduction and inherited mutations only after stable baselines.
