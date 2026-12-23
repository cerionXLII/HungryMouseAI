import asyncio

import pytest

from backend.world import HZ, World


def test_delay_skips_without_freezing():
    async def exercise():
        gate = asyncio.Event()

        async def controller(obs):
            await gate.wait()
            return "Explore W"

        events = []
        w = World(challenge=True, controllers={"Rules": controller}, emit=events.append)
        w.cats[0]["x"] = 80
        p = w.mice[0]
        p.update(last="Explore E", a=0)
        w.command("pause")
        for _ in range(HZ + 1):
            w.step()
        assert p["x"] > 51
        assert [e["event"] for e in events] == ["start", "request", "skipped"]
        await asyncio.sleep(0)
        gate.set()
        await asyncio.sleep(0)
        w.command("pause")
        w.step()
        assert p["last"] == "Explore E"
        w.command("step")
        assert p["last"] == "Explore W"
        assert events[-1]["requested_tick"] == 0 and events[-1]["tick"] == HZ + 1
        assert events[-1]["latency_ms"] >= 0

    asyncio.run(exercise())


@pytest.mark.parametrize(
    "case", ["timeout", "death", "change", "reset", "target", "invalid", "failure"]
)
def test_async_rejection(case):
    async def exercise():
        events = []

        async def controller(obs):
            if case == "failure":
                raise ValueError("private message")
            if case == "invalid":
                obs["actions"].append("invented")
                return "invented"
            return "Eat #2"

        w = World(challenge=True, controllers={"Rules": controller}, emit=events.append)
        p = w.mice[0]
        w.command("step")
        if case != "death":
            await asyncio.sleep(0)
        if case == "timeout":
            w.tick = 2 * HZ
        if case == "death":
            # Kill before delivery while keeping a pending request.
            p["hunger"] = 100
        if case == "change":
            w.command("human")
        if case == "reset":
            w.scheduler.close(w)
        if case == "target":
            w.food[0].update(w.spawn("cheese"))
        w.command("step")
        assert not any(e["event"] == "decision" for e in events)
        assert any(e["event"] in ("timeout", "failure", "discard") for e in events)
        assert "private message" not in str(events)
        w.scheduler.close(w)

    asyncio.run(exercise())
