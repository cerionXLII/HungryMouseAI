"""TypeSafe System One Choice adapter. All provider text stays behind this boundary."""

import math
from datetime import UTC, datetime

import httpx

MODEL = "jev-1.16.0"
URL = "https://api.typesafe.ai/v1/systemone"
PRICE_VERSION = "typesafe-2026-12-22"
# Integer nano-USD per input token. No long-context header, one question.
LIST_RATE = 42
RESERVE = 32768 * LIST_RATE
BUDGET = 100_000_000
LIMIT = 60
DURATION = 60


def price(now=None):
    now = now or datetime.now(UTC)
    return (
        21
        if datetime(2026, 12, 22, tzinfo=UTC) <= now < datetime(2027, 1, 1, tzinfo=UTC)
        else LIST_RATE
    )


def payload(obs):
    verbs = {
        "Eat": "Walk to and eat cheese",
        "Hide": "Sprint to burrow for shelter",
        "Flee": "Sprint away from cat",
        "Rest": "Stop to recover energy",
        "Explore": "Walk toward compass direction",
    }
    criteria = {}
    for i, action in enumerate(obs["actions"]):
        verb, _, arg = action.partition(" ")
        criteria[f"a{i}"] = f"{verbs[verb]} {arg}".strip()
    return {
        "model": MODEL,
        "state": {k: v for k, v in obs.items() if k != "actions"},
        "questions": {
            "action": {
                "type": "choice",
                "instructions": "Choose the next action to survive. Hunger increases even in shelter and kills at 100. Cheese reduces hunger. Cats kill on contact but cannot enter burrows. Sprinting uses energy. Distances are meters.",
                "criteria": criteria,
            }
        },
    }


def unit(v):
    return type(v) in (float, int) and 0 <= v <= 1


def parse(body, actions, model=MODEL):
    if not isinstance(body, dict):
        return {"error": "Malformed response"}
    usage = body.get("usage")
    result = {}
    if isinstance(usage, dict):
        for key in ("input_tokens", "output_tokens", "cached_tokens"):
            n = usage.get(key)
            if type(n) is int and 0 <= n <= 2**31:
                result[key] = n
    invalid = {**result, "error": "Invalid Choice response"}
    if body.get("model") != model or not isinstance(body.get("answers"), dict):
        return invalid
    a = body["answers"].get("action")
    options = {f"a{i}": s for i, s in enumerate(actions)}
    if (
        not isinstance(a, dict)
        or a.get("type") != "choice"
        or not isinstance(a.get("choice"), str)
        or a["choice"] not in options
    ):
        return invalid
    result["selected"] = options[a["choice"]]
    if "confidence" in a:
        if not unit(a["confidence"]):
            return invalid
        result["confidence"] = a["confidence"]
    if "probabilities" in a:
        p = a["probabilities"]
        if (
            not isinstance(p, dict)
            or p.keys() != options.keys()
            or not all(unit(v) for v in p.values())
            or not math.isclose(sum(p.values()), 1, abs_tol=0.001)
        ):
            return invalid
        result["probabilities"] = {options[k]: v for k, v in p.items()}
    return result


async def choose(client, key, body, actions):
    try:
        response = await client.post(
            URL, headers={"Authorization": "Bearer " + key}, json=body, timeout=1.8
        )
        if response.status_code != 200:
            return {"error": f"HTTP {response.status_code}"}
        return parse(response.json(), actions, body["model"])
    except httpx.TimeoutException:
        return {"error": "Timeout"}
    except httpx.HTTPError:
        return {"error": "Network failure"}
    except (ValueError, TypeError):
        return {"error": "Malformed response"}
