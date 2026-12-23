import asyncio
import json

import httpx
import pytest

from backend import jev, lab


async def ignore(_):
    pass


@pytest.mark.parametrize("scene", lab.SCENES)
def test_offline(tmp_path, scene):
    cfg = lab.Config(name="check", scene=scene, policies=["Random", "Rules"], repeats=3)
    uid = asyncio.run(lab.run(cfg, None, None, ignore, root=tmp_path))
    result = lab.load(uid, tmp_path)
    assert result["status"] == "Complete" and len(result["rows"]) == 6
    for i in range(0, 6, 2):
        a, b = result["rows"][i : i + 2]
        assert a["obs"] == b["obs"] and a["seed"] == b["seed"]
        assert lab.replay(cfg, a) == lab.replay(cfg, a)
        assert a["cost"] == b["cost"] == 0


def test_prompt_and_reserve(tmp_path):
    async def exercise():
        prompts = []

        def http(req):
            prompts.append(
                json.loads(req.content)["questions"]["action"]["instructions"]
            )
            return httpx.Response(
                200,
                json={
                    "model": jev.MODEL,
                    "answers": {"action": {"choice": "a0", "type": "choice"}},
                },
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(http)) as client:
            cfg = lab.Config(
                name="budget", policies=["Default", "Physics"], repeats=3, budget=0.003
            )
            await lab.run(cfg, client, "test-only", ignore, pace=0, root=tmp_path)
        data = lab.load(next(tmp_path.glob("*.jsonl")).stem, tmp_path)
        assert data["status"] == "Budget limit" and data["attempts"] == 2
        assert (
            data["rows"][0]["cost"] is None and data["rows"][0]["outcome"] == "Caught"
        )
        assert len(set(prompts)) == 2
        assert "test-only" not in str(data)

    asyncio.run(exercise())


def test_conditions():
    for delay in (0, 5, 6, 7):
        for choice, end in [("Eat #2", "Caught"), ("Hide #1", "In cover")]:
            w = lab.scene_world(lab.SCENES[0], 4217)
            r = lab.play(w, w.observe(w.mice[0]), choice, delay)
            assert r["outcome"] == end and r["applied"] == choice
    with pytest.raises(ValueError):
        lab.Config(name="too many", policies=list(lab.PROMPTS), repeats=26)


def test_cancel_preserves_unknown_billing(tmp_path):
    async def exercise():
        sent = asyncio.Event()

        async def hold(_):
            sent.set()
            await asyncio.Event().wait()

        async with httpx.AsyncClient(transport=httpx.MockTransport(hold)) as client:
            cfg = lab.Config(name="cancel", policies=["Risk"])
            task = asyncio.create_task(
                lab.run(cfg, client, "test-only", ignore, root=tmp_path)
            )
            await asyncio.wait_for(sent.wait(), 1)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        data = lab.load(next(tmp_path.glob("*.jsonl")).stem, tmp_path)
        assert (
            data["status"] == "Interrupted"
            and data["attempts"] == 1
            and not data["rows"]
        )

    asyncio.run(exercise())
