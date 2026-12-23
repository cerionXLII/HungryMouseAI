"""Run five sequential Cheese or Cover encounters. Defaults to free rehearsals."""

import argparse
import asyncio
import json
import os
import ssl
import time
from pathlib import Path

import httpx
from dotenv import dotenv_values

from backend import jev
from backend.trial import Trial
from backend.world import HZ


async def run(live):
    key = None
    if live:
        key = os.getenv("TYPESAFE_API_KEY") or dotenv_values(
            ".env", interpolate=False
        ).get("TYPESAFE_API_KEY")
        if not key:
            raise SystemExit("Missing backend key")
    directory = Path("data/results/EXP-003")
    directory.mkdir(exist_ok=True, parents=True)
    file = directory / f"{time.time_ns()}.jsonl"
    print(file, flush=True)
    with file.open("x", encoding="utf-8") as log:

        def record(e):
            print(json.dumps(e), file=log, flush=True)

        async with httpx.AsyncClient(
            verify=ssl.create_default_context(), trust_env=False
        ) as client:
            start = time.monotonic()
            attempts = spent = 0
            next_call = start
            for seed in range(4217, 4222):
                # Pace between encounters so the cat never gets a head start.
                await asyncio.sleep(max(0, next_call - time.monotonic()))
                if (
                    attempts + 1 > jev.LIMIT
                    or spent + jev.RESERVE > jev.BUDGET
                    or time.monotonic() >= start + 60
                ):
                    break
                trial = Trial(seed, client, key, record, challenge=True)
                trial.next_call = next_call
                trial.until = min(trial.until, start + 60)
                due = time.monotonic()
                try:
                    while not trial.reason:
                        trial.advance()
                        due += 1 / HZ
                        await asyncio.sleep(max(0, due - time.monotonic()))
                finally:
                    trial.stop("Interrupted")
                s = trial.summary(False)
                attempts += s["requests"]
                spent += trial.committed()
                next_call = trial.next_call
                print(
                    seed,
                    s["first"],
                    s["reason"],
                    s["ticks"],
                    s["applied"],
                    s["spent"],
                    flush=True,
                )
                if s["failures"] or s["unknown"] or s["reason"] == "Time limit":
                    break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Send up to five paid Jev requests. Do not run alongside other live trials.",
    )
    asyncio.run(run(parser.parse_args().live))
