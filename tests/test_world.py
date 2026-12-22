import pytest

from backend.world import HZ, World, dist


def run(w, n):
    for _ in range(n):
        w.step()


def test_fixed_replay():
    events = []
    w = World(emit=events.append)
    run(w, 600)
    other = []
    v = World(emit=other.append)
    run(v, 600)
    assert events == other and w.snapshot() == v.snapshot()
    assert len(w.mice) == 20
    assert (
        sum(s["food"] for s in w.stats.values())
        == sum(e["event"] == "Ate cheese" for e in events)
        > 0
    )
    assert (
        sum(s["capture"] for s in w.stats.values())
        == sum(e["event"] == "Caught" for e in events)
        > 0
    )
    for e in events:
        if e["event"] == "decision":
            assert e["applied"] in e["observation"]["actions"]


@pytest.mark.parametrize("seed", range(20))
def test_spawns(seed):
    w = World(seed)
    assert len(w.cats) == 3 and len(w.holes) == 10 and len(w.food) == 40
    assert sum(p["policy"] == "Rules" for p in w.mice) == 10
    for p in w.objects + w.mice:
        assert all(dist(p, r) >= 5 for r in w.rocks if p != r)


def test_pause_scenario_cover():
    w = World(challenge=True)
    w.step()
    assert not w.tick
    w.command("step")
    assert w.tick == 1 and w.cats[0]["chasing"]
    w.command("pause")
    run(w, 40)
    assert w.mice[0]["safe"] and w.mice[0]["energy"] < 100
    assert dist(w.cats[0], w.holes[0]) >= 1.4
    before = w.mice[0]["hunger"]
    run(w, 15)
    assert w.mice[0]["hunger"] > before


def test_view_and_memory():
    w = World(challenge=True)
    p = w.mice[0]
    q = w.cats[0]
    q["x"] = 58
    assert w.visible(p, q)
    assert w.observe(p)["visible"][-1]["bearing"] == "E"
    q["x"] = 58.01
    assert not w.visible(p, q)
    w.choose(p)
    assert w.observe(p)["memory"]
    w.tick = 300
    assert not w.observe(p)["memory"]
    q["x"] = 56
    w.rocks = [{"x": 53, "y": 50}]
    assert not w.visible(p, q)
    assert not any(a.startswith("Flee") for a in w.observe(p)["actions"])
    p["a"] = 0
    for _ in range(60):
        w.move(p, 3)
        assert dist(p, w.rocks[0]) >= 2
    p.update(x=99.54, a=0)
    w.move(p, 3)
    assert p["x"] < 100


def test_takeover_and_death():
    w = World()
    p = w.mice[0]
    w.command("human")
    assert len(w.snapshot()["items"]) == len(w.observe(p)["visible"]) + 1
    w.command("input", [1, 0, True])
    w.step()
    assert p["x"] > 50 and p["energy"] < 100
    w.command("human")
    assert p["policy"] == "Rules" and p["cohort"] == "Mixed"
    p["hunger"] = 100
    w.step()
    assert w.mice[0]["id"] != p["id"] and len(w.mice) == 20
    assert w.stats["Mixed"]["hunger"] == 1
    assert w.stats["Mixed"]["seconds"] == 2 / HZ


def test_switch():
    w = World(challenge=True)
    w.command("policy", "Random")
    w.command("step")
    assert w.mice[0]["policy"] == "Random"
    assert w.mice[0]["cohort"] == "Random"
