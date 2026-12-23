import asyncio
import json
from datetime import UTC, datetime

import httpx
import pytest

from backend import jev
from backend.trial import Trial


def reply(req):
    body = json.loads(req.content)
    assert req.url == jev.URL
    assert body["model"] == jev.MODEL
    assert "actions" not in body["state"]
    criteria = body["questions"]["action"]["criteria"]
    return {
        "model": jev.MODEL,
        "answers": {
            "action": {
                "choice": "a0",
                "type": "choice",
                "confidence": 1,
                "probabilities": {k: int(k == "a0") for k in criteria},
            }
        },
        "usage": {"input_tokens": 500, "output_tokens": 22, "cached_tokens": 30},
    }


def test_rates():
    assert jev.price(datetime(2026, 12, 31, tzinfo=UTC)) == 21
    assert jev.price(datetime(2027, 1, 1, tzinfo=UTC)) == 42
    assert jev.RESERVE * 60 <= jev.BUDGET


@pytest.mark.parametrize(
    "case",
    ["success", "missing", "invalid", "429", "timeout", "broken", "bad_probability"],
)
def test_adapter_and_ledger(case):
    async def exercise():
        calls = []
        events = []

        def http(req):
            calls.append(req)
            data = reply(req)
            if case == "missing":
                del data["usage"]
            if case == "invalid":
                data["answers"]["action"]["choice"] = "fake"
            if case == "bad_probability":
                data["answers"]["action"]["probabilities"]["a0"] = 1.2
            if case == "429":
                return httpx.Response(429, text="sensitive body")
            if case == "timeout":
                raise httpx.ReadTimeout("sensitive body")
            if case == "broken":
                return httpx.Response(200, text="broken")
            return httpx.Response(200, json=data)

        async with httpx.AsyncClient(transport=httpx.MockTransport(http)) as client:
            trial = Trial(4217, client, "test-only", events.append)
            trial.advance()
            await trial.world.scheduler.pending[trial.world.mice[0]["id"]].task
            trial.advance()
            s = trial.summary()
            assert len(calls) == s["requests"] == 1
            r = s["last"]
            assert r["observation"] == next(
                e["observation"] for e in events if e["event"] == "request"
            )
            assert "sensitive body" not in json.dumps(
                events
            ) and "test-only" not in json.dumps(s)
            if case in ("success", "missing"):
                assert s["applied"] == 1 and r["applied"] == "Rest"
                assert r["confidence"] == r["probabilities"]["Rest"] == 1
                assert s["p50"] == s["p95"] == r["ms"]
            else:
                assert s["failures"] == 1 and trial.reason
            if case == "missing":
                assert s["unknown"] == 1 and trial.committed() == jev.RESERVE
            if case == "success":
                assert s["spent"] == 500 * r["rate"] / 1e9
                assert r["cached_tokens"] == 30
            if case == "429":
                for _ in range(90):
                    trial.advance()
                assert len(calls) == 1

    asyncio.run(exercise())


@pytest.mark.parametrize("stop", ["Reset", "Disconnected", "Stopped", "Time limit"])
def test_inflight_stop(stop):
    async def exercise():
        gate = asyncio.Event()

        async def hold(req):
            gate.set()
            await asyncio.Event().wait()

        clock = [0]
        async with httpx.AsyncClient(transport=httpx.MockTransport(hold)) as client:
            t = Trial(4217, client, "test-only", lambda e: None, clock=lambda: clock[0])
            t.advance()
            await asyncio.wait_for(gate.wait(), 1)
            assert t.committed() == jev.RESERVE
            if stop == "Time limit":
                clock[0] = 60
            else:
                t.stop(stop)
            for _ in range(90):
                t.advance()
            await asyncio.sleep(0)
            assert t.reason == stop and not t.world.scheduler.pending
            assert len(t.rows) == t.summary()["unknown"] == 1

    asyncio.run(exercise())


def test_budget_and_limit(monkeypatch):
    t = Trial(4217, None, "mock", lambda e: None)
    t.rows = [{"cost_nano": 0, "status": "decision", "ms": i} for i in range(1, 61)]
    assert t.limit() == "Request limit"
    assert t.summary()["p50"] == 30 and t.summary()["p95"] == 57
    t.rows.pop()
    monkeypatch.setattr(jev, "BUDGET", jev.RESERVE - 1)
    assert t.limit() == "Budget limit"


def test_rehearsal():
    async def exercise():
        t = Trial(4217, None, None, lambda e: None)
        t.advance()
        await asyncio.gather(*(p.task for p in t.world.scheduler.pending.values()))
        t.advance()
        assert t.summary()["spent"] == 0 and t.summary()["applied"] == 1
        assert t.summary()["last"]["ms"] >= 140

    asyncio.run(exercise())
