import asyncio
import json
from collections import Counter

import httpx
import pytest

from backend.trial import MODELS, Trial


@pytest.mark.parametrize("swap", [True, False])
def test_arena(swap):
    async def exercise():
        calls = []

        def http(req):
            body = json.loads(req.content)
            calls.append(body["model"])
            assert "prioritize" in body["questions"]["action"]["instructions"].lower()
            return httpx.Response(
                200,
                json={
                    "model": body["model"],
                    "answers": {"action": {"choice": "a0", "type": "choice"}},
                    "usage": {"input_tokens": 500},
                },
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(http)) as client:
            trial = Trial(
                4217,
                client,
                "test-only",
                lambda e: None,
                arena={"prompt": "Survival", "swap": swap},
            )
            assert Counter(p["policy"] for p in trial.world.mice) == {
                "Rules": 9,
                "Random": 9,
                MODELS[0]: 1,
                MODELS[1]: 1,
            }
            for _ in range(32):
                trial.advance()
                trial.next_call = 0
                await asyncio.gather(
                    *(q.task for q in trial.world.scheduler.pending.values())
                )
            assert calls == list(reversed(MODELS) if swap else MODELS)
            assert trial.summary()["applied"] == 2
            assert len({r["mouse"] for r in trial.rows}) == 2
            assert next(r for r in trial.rows if r["model"] == MODELS[1])["rate"] == 42
            trial.stop("Stopped")

    asyncio.run(exercise())
