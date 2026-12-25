"""OpenAI Responses adapter for the same single choice offered to Jev."""

import json

import httpx

MODEL = "gpt-6-luna"
URL = "https://api.openai.com/v1/responses"
# Standard tier nano-USD per token. Allow for schema and message overhead.
RATES = {"input": 100, "cached": 10, "write": 125, "output": 500}
MAX_OUTPUT = 64
RESERVE = 8192 * RATES["write"] + MAX_OUTPUT * RATES["output"]


def payload(body):
    question = body["questions"]["action"]
    return {
        "model": MODEL,
        "store": False,
        "service_tier": "default",
        "reasoning": {"effort": "none"},
        "max_output_tokens": MAX_OUTPUT,
        "instructions": question["instructions"],
        "input": json.dumps(
            {"state": body["state"], "actions": question["criteria"]},
            ensure_ascii=False,
        ),
        "text": {
            "format": {
                "type": "json_schema",
                "name": "mouse_choice",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": list(question["criteria"])}
                    },
                    "required": ["action"],
                    "additionalProperties": False,
                },
            }
        },
    }


def usage(data):
    if not isinstance(data, dict):
        return {}
    details = data.get("input_tokens_details")
    result = {}
    if isinstance(details, dict):
        result = {
            "cached_tokens": details.get("cached_tokens"),
            "cache_write_tokens": details.get("cache_write_tokens"),
        }
    result.update(
        input_tokens=data.get("input_tokens"), output_tokens=data.get("output_tokens")
    )
    return {k: v for k, v in result.items() if type(v) is int and 0 <= v <= 2**31}


def cost(row):
    try:
        cached, writes = row["cached_tokens"], row["cache_write_tokens"]
        normal = row["input_tokens"] - cached - writes
        if normal >= 0:
            return (
                normal * RATES["input"]
                + cached * RATES["cached"]
                + writes * RATES["write"]
                + row["output_tokens"] * RATES["output"]
            )
    except KeyError:
        pass
    return None


def parse(data, actions):
    if not isinstance(data, dict):
        return {"error": "Malformed response"}
    result = usage(data.get("usage"))
    invalid = {**result, "error": "Invalid OpenAI choice"}
    if data.get("model") != MODEL or data.get("status") != "completed":
        return invalid
    try:
        messages = [m for m in data["output"] if m["type"] == "message"]
        (message,) = messages
        (part,) = message["content"]
        if part["type"] != "output_text":
            return invalid
        answer = json.loads(part["text"])
        options = {f"a{i}": s for i, s in enumerate(actions)}
        if not isinstance(answer, dict) or set(answer) != {"action"}:
            return invalid
        return {**result, "selected": options[answer["action"]]}
    except (ValueError, TypeError, KeyError):
        return invalid


async def choose(client, key, body, actions):
    request = payload(body)
    if len(json.dumps(request, ensure_ascii=False).encode()) > 6000:
        return {"error": "Prompt too large"}
    try:
        response = await client.post(
            URL, headers={"Authorization": "Bearer " + key}, json=request, timeout=1.8
        )
        if response.status_code != 200:
            return {"error": f"HTTP {response.status_code}"}
        return parse(response.json(), actions)
    except httpx.TimeoutException:
        return {"error": "Timeout"}
    except httpx.HTTPError:
        return {"error": "Network failure"}
    except (ValueError, TypeError):
        return {"error": "Malformed response"}
