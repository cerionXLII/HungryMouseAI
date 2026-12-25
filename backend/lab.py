"""Matched single-choice experiments, independent of the browser and game socket."""

import asyncio
import json
import math
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator

from . import jev, luna
from .world import HZ, World, decide

ROOT = Path("data/experiments")
PROMPTS = {
    "Default": "",
    "Physics": "Walk 1 m/s, sprint 3 m/s, cat 3.5 m/s. Capture within 1.2 m, food within 0.95 m, shelter within 1 m. This single action is held for up to five seconds.",
    "Survival": "Prioritize avoiding immediate capture above satisfying hunger. Seek safety first.",
    "Risk": "Compare how soon the cat could catch you with time to starvation. Hunger grows 0.85 per second. A failed escape kills immediately. Weigh the risk of each route.",
}
PROVIDERS = {
    **dict.fromkeys(PROMPTS, jev),
    **dict.fromkeys(("Luna · " + p for p in PROMPTS), luna),
}


def catalog():
    return {
        name: {
            "model": provider.MODEL,
            "prompt": name.split(" · ")[-1],
            "reserve": provider.RESERVE / 1e9,
        }
        for name, provider in PROVIDERS.items()
    }


OFFLINE = ("Rules", "Random")
SCENES = (
    "Cheese or cover?",
    "The ambush",
    "Exhausted",
    "Two cats",
    "Starving in safety",
    "The last cheese",
    "Remember the cheese",
)


class Config(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    scene: str = SCENES[0]
    seed: int = Field(default=4217, ge=0, le=999999)
    repeats: int = Field(default=5, ge=1, le=100)
    mode: str = "Synchronized"
    policies: list[str] = Field(min_length=1, max_length=10)
    prompts: dict[str, str] = Field(default_factory=lambda: PROMPTS.copy())
    budget: float = Field(default=0.01, ge=0, le=0.1)

    @model_validator(mode="after")
    def check(self):
        if self.scene not in SCENES or self.mode not in ("Synchronized", "Real time"):
            raise ValueError("Invalid scenario or mode")
        if set(self.prompts) != set(PROMPTS) or any(
            len(v) > 600 for v in self.prompts.values()
        ):
            raise ValueError("Invalid prompts")
        if len(set(self.policies)) != len(self.policies) or set(self.policies) - set(
            OFFLINE
        ) - set(PROVIDERS):
            raise ValueError("Unknown or duplicate controller")
        if self.calls > 100 or any(
            round(self.budget * 1e9) < PROVIDERS[p].RESERVE
            for p in self.policies
            if p in PROVIDERS
        ):
            raise ValueError("Check call count and minimum reservation.")
        return self

    @property
    def calls(self):
        return self.repeats * sum(name in PROVIDERS for name in self.policies)

    def ready(self, key, openai_key):
        return all(
            bool(openai_key if PROVIDERS[p] is luna else key)
            for p in self.policies
            if p in PROVIDERS
        )


def scene_world(scene, seed):
    w = World(seed, challenge=True)
    w.paused = False
    w.first_choice_only = True
    w.external_actions = True
    p = w.mice[0]
    cat = w.cats[0]
    if scene == "The ambush":
        cat.update(x=53)
    if scene == "Exhausted":
        p.update(energy=4)
    if scene == "Two cats":
        w.serial += 1
        other = dict(cat, id=5, x=50, y=55, a=-math.pi / 2)
        w.cats.append(other)
        w.objects.append(other)
    if scene in SCENES[4:]:
        w.objects.remove(cat)
        w.cats.clear()
        if scene == "Starving in safety":
            p.update(hunger=98.5, safe=True)
            w.holes[0].update(x=50)
        if scene == "The last cheese":
            w.serial += 1
            w.mice.append(
                dict(p, id=5, name="Fig", x=54.5, a=math.pi, last="Eat #2", speed=1)
            )
        if scene == "Remember the cheese":
            w.food[0].update(x=58.1)
            p.update(hunger=90, recent=["Cheese last seen east."])
            p["memory"][2] = (
                -30,
                {"kind": "cheese", "id": 2, "bearing": "E", "meters": 8},
            )
    return w


def play(w, obs, choice, delay, record=False):
    """Advance the same fixed ticks as real time, with the input applied after the measured delay."""
    frames = []
    p = w.mice[0]
    result = {"applied": None, "outcome": "Survived outside"}
    for i in range(5 * HZ):
        if record and i % 3 == 0:
            frames.append(w.snapshot()["items"])
        if i == delay and choice in w.observe(p)["actions"]:
            w.apply(p, obs, choice)
            result["applied"] = choice
        w.step()
        if w.paused:
            result["outcome"] = "Starved" if p["hunger"] >= 100 else "Caught"
            break
        if p["safe"] and w.cats:
            result["outcome"] = "In cover"
            break
    if record:
        frames.append(w.snapshot()["items"])
    result.update(ticks=w.tick, food=int("Ate cheese" in p["recent"]), frames=frames)
    return result


def replay(config, row):
    world = scene_world(config.scene, row["seed"])
    return play(
        world, world.observe(world.mice[0]), row["selected"], row["delay"], True
    )["frames"]


async def run(config, client, key, publish, *, openai_key=None, pace=1.0, root=ROOT):
    if not config.ready(key, openai_key):
        raise ValueError("Missing provider key")
    uid = uuid4().hex
    meta = {
        "id": uid,
        "created": datetime.now(UTC).isoformat(),
        "config": config.model_dump(),
        "schema": 2,
        "controllers": {p: v for p, v in catalog().items() if p in config.policies},
        "luna_rates": luna.RATES,
        "price": jev.price(),
        "base": jev.payload({"actions": ["Rest"]})["questions"]["action"][
            "instructions"
        ],
    }
    root.mkdir(exist_ok=True, parents=True)
    status = "Interrupted"
    committed = 0
    due = 0
    with (root / f"{uid}.jsonl").open("x", encoding="utf-8") as file:

        def save(data):
            print(json.dumps(data), file=file, flush=True)

        save(meta)
        try:
            await publish({"meta": meta})
            for i in range(config.repeats):
                order = config.policies
                offset = i % len(order)
                for name in order[offset:] + order[:offset]:
                    seed = config.seed + i
                    world = scene_world(config.scene, seed)
                    obs = world.observe(world.mice[0])
                    row = {
                        "seed": seed,
                        "policy": name,
                        "obs": obs,
                        "cost": 0,
                        "delay": 0,
                    }
                    if name in PROVIDERS:
                        provider = PROVIDERS[name]
                        row["model"] = provider.MODEL
                        prompt = meta["controllers"][name]["prompt"]
                        if committed + provider.RESERVE > round(config.budget * 1e9):
                            status = "Budget limit"
                            return
                        await asyncio.sleep(max(0, due - time.monotonic()))
                        body = jev.payload(obs)
                        if config.prompts[prompt]:
                            body["questions"]["action"]["instructions"] += (
                                " " + config.prompts[prompt]
                            )
                        save({"pending": name, "seed": seed})
                        before = time.monotonic()
                        due = before + pace
                        try:
                            async with asyncio.timeout(2):
                                reply = await provider.choose(
                                    client,
                                    openai_key if provider is luna else key,
                                    body,
                                    obs["actions"],
                                )
                        except TimeoutError:
                            reply = {"error": "Timeout"}
                        row.update(reply, ms=(time.monotonic() - before) * 1000)
                        amount = (
                            luna.cost(row)
                            if provider is luna
                            else (
                                row["input_tokens"] * meta["price"]
                                if "input_tokens" in row
                                else None
                            )
                        )
                        row["cost"] = amount / 1e9 if amount is not None else None
                        committed += amount if amount is not None else provider.RESERVE
                        if config.mode == "Real time":
                            row["delay"] = math.ceil(row["ms"] * HZ / 1000)
                    else:
                        row["selected"] = decide(obs, name, world.rng)
                    if row.get("error"):
                        status = row["error"]
                        save({"row": row})
                        await publish({"row": row})
                        return
                    row.update(play(world, obs, row["selected"], row["delay"]))
                    if config.scene == "Remember the cheese":
                        row["recalled"] = row["applied"] == "Explore E"
                    row.pop("frames")
                    save({"row": row})
                    await publish({"row": row})
                    await asyncio.sleep(0)
            status = "Complete"
        finally:
            save({"status": status})
    return uid


def load(uid, root=ROOT):
    if len(uid) != 32 or not uid.isalnum():
        raise ValueError("Invalid ID")
    with (root / f"{uid}.jsonl").open(encoding="utf-8") as file:
        data = [json.loads(line) for line in file if line.endswith("\n")]
    return {
        "meta": data[0],
        "rows": [e["row"] for e in data if "row" in e],
        "status": data[-1].get("status", "Interrupted"),
        "attempts": sum("pending" in e for e in data),
    }


def history():
    for path in sorted(
        ROOT.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True
    ):
        try:
            with path.open(encoding="utf-8") as stream:
                yield json.loads(next(stream))
        except (ValueError, StopIteration, OSError):
            continue
