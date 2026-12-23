import asyncio

import pytest

from backend.trial import Trial, baseline
from backend.world import World


def test_start():
    w = World(challenge=True)
    cat = next(q for q in w.observe(w.mice[0])["visible"] if q["kind"] == "cat")
    assert (cat["heading"], cat["speed"], cat["meters"]) == ("W", 3.5, 6)
    assert baseline(4217, "Rules")["outcome"] == "In cover"
    assert baseline(4217, "Random") == baseline(4217, "Random")


@pytest.mark.parametrize(
    ("choice", "end"),
    [("Hide #1", "In cover"), ("Rest", "Caught"), ("Flee #3", "In cover")],
)
def test_encounter(choice, end):
    async def exercise():
        t = Trial(4217, None, None, lambda e: None, challenge=True)
        requests = []

        async def fake(obs):
            requests.append(obs)
            assert choice in obs["actions"]
            return choice

        t.world.scheduler.controllers[t.policy] = fake
        for _ in range(151):
            t.advance()
            await asyncio.sleep(0)
        assert t.reason == end and t.world.tick < 150
        assert len(requests) == 1
        assert t.world.mice[0]["id"] == 4
        assert len(t.summary()["controls"]) == 2 and not t.world.scheduler.pending

    asyncio.run(exercise())
