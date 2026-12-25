# Security and spending

- Offline launch, setup, examples, CI and tests require no credentials and make no paid calls. Use deterministic fakes. Keep local services on loopback by default.
- Load TYPESAFE_API_KEY and OPENAI_API_KEY into the backend environment only from private local configuration or .env. Keep keys out of tracked files, client bundles, Vite public variables, URLs, request observations and command history. A tracked .env.example may contain empty placeholders only.
- Keep raw runs, databases, logs, screenshots containing private information and exports under ignored data/. Allowlist recorded fields. Strip authentication headers and credentials from errors, debug traces, fixtures, replays and reports.
- Check ignore behavior and staged contents before publishing. Ignore rules cannot protect previously tracked files. If exposure occurs, revoke or rotate the key promptly and coordinate cleanup privately.

## Live safeguards

Require deliberate enablement, preflight pricing evidence and visible duration, request and spend caps. Bound retries, concurrency and request rate. Reserve conservative in-flight costs before scheduling. If a safe bound cannot be established, disable budget-limited live scheduling until resolved. Surface outstanding billing uncertainty.

First trial only after fake-provider verification and explicit authorization. Use one Jev mouse alongside offline controls for up to 60 seconds and 60 requests including retries, whichever limit is reached first. Stop issuing paid calls on pause, cap, reset or disconnect. A cancelled request may still be billed. Default to pausing at the cap. Later support explicit offline fallback or report-and-stop, daily and per-model budgets.

At 20 live mice and 1 Hz, nominal demand is 20 requests/s or 72,000/hour before retries. Check measured rates, latency and costs before scaling. Never treat the original price example as current pricing.
