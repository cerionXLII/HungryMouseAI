import asyncio
import json

import httpx
import pytest

from backend import jev, lab, luna


def response(choice="a0"):
    return {
        "model": luna.MODEL,
        "status": "completed",
        "usage": {
            "input_tokens": 300,
            "input_tokens_details": {"cached_tokens": 100, "cache_write_tokens": 0},
            "output_tokens": 10,
        },
        "output": [
            {
                "type": "message",
                "content": [
                    {"type": "output_text", "text": json.dumps({"action": choice})}
                ],
            }
        ],
    }


def test_mixed(tmp_path):
    requests = []

    def mock(req):
        body = json.loads(req.content)
        requests.append(body)
        if str(req.url) == jev.URL:
            assert req.headers["authorization"] == "Bearer first"
            return httpx.Response(
                200,
                json={
                    "model": jev.MODEL,
                    "answers": {"action": {"choice": "a0", "type": "choice"}},
                },
            )
        assert (
            str(req.url) == luna.URL and req.headers["authorization"] == "Bearer second"
        )
        return httpx.Response(200, json=response())

    async def run():
        cfg = lab.Config(
            name="match", policies=["Physics", "Luna · Physics"], repeats=1
        )
        assert not cfg.ready(None, "second") and not cfg.ready("first", None)
        async with httpx.AsyncClient(transport=httpx.MockTransport(mock)) as client:
            uid = await lab.run(
                cfg,
                client,
                "first",
                lambda _: asyncio.sleep(0),
                openai_key="second",
                pace=0,
                root=tmp_path,
            )
        data = lab.load(uid, tmp_path)
        a, b = data["rows"]
        assert data["status"] == "Complete" and a["obs"] == b["obs"]
        assert a["selected"] == b["selected"] and b["cost"] == 26000 / 1e9
        assert "confidence" not in b and "probabilities" not in b
        assert lab.replay(cfg, a) == lab.replay(cfg, b)
        assert "Bearer" not in str(data)

    asyncio.run(run())
    first, second = requests
    q = first["questions"]["action"]
    assert second["instructions"] == q["instructions"]
    assert json.loads(second["input"]) == {
        "state": first["state"],
        "actions": q["criteria"],
    }
    assert second["store"] is False
    assert second["text"]["format"]["schema"]["properties"]["action"]["enum"] == list(
        q["criteria"]
    )


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {},
        response("a1"),
        response([]),
        dict(response(), status="incomplete"),
        dict(response(), model="other"),
        dict(
            response(),
            output=[
                {
                    "type": "message",
                    "content": [{"type": "refusal", "refusal": "private"}],
                }
            ],
        ),
    ],
)
def test_invalid(bad):
    result = luna.parse(bad, ["Rest"])
    assert (
        "error" in result and "selected" not in result and "private" not in str(result)
    )


def test_luna_only(tmp_path):
    cfg = lab.Config(
        name="solo", policies=["Luna · Risk"], repeats=3, budget=luna.RESERVE / 1e9
    )
    assert cfg.ready(None, "second")

    async def run():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(
                lambda _: httpx.Response(200, json=dict(response(), usage=None))
            )
        ) as client:
            await lab.run(
                cfg,
                client,
                None,
                lambda _: asyncio.sleep(0),
                openai_key="second",
                pace=0,
                root=tmp_path,
            )

    asyncio.run(run())
    data = lab.load(next(tmp_path.glob("*.jsonl")).stem, tmp_path)
    assert (
        data["attempts"] == 1
        and data["status"] == "Budget limit"
        and data["rows"][0]["cost"] is None
    )
