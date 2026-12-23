"""Async policies never mutate world state. Only the tick loop applies results."""

import asyncio
from collections.abc import Awaitable, Callable
from copy import deepcopy
from dataclasses import dataclass
from time import monotonic

Controller = Callable[[dict], Awaitable[str]]


@dataclass
class Pending:
    mouse: dict
    observation: dict
    tick: int
    task: asyncio.Task


async def request(controller, observation):
    start = monotonic()
    try:
        action = await controller(observation)
    except Exception:  # noqa: BLE001 - isolate arbitrary controller failures at the adapter boundary
        # A provider exception may contain credentials. Never write its contents.
        action = None
    return action, (monotonic() - start) * 1000


class Scheduler:
    def __init__(self, controllers: dict[str, Controller], max_ticks: int):
        self.controllers = controllers
        self.max_ticks = max_ticks
        self.pending: dict[int, Pending] = {}

    def submit(self, world, p, obs):
        controller = self.controllers.get(p["policy"])
        if controller is None:
            return False
        if p["id"] in self.pending:
            world.log("skipped", p, reason="pending")
            return True
        task = asyncio.create_task(request(controller, deepcopy(obs)))
        self.pending[p["id"]] = Pending(p, obs, world.tick, task)
        world.log("request", p, observation=obs)
        return True

    def cancel(self, world, p, reason):
        item = self.pending.pop(p["id"], None)
        if item:
            item.task.cancel()
            world.log(
                "timeout" if reason == "expired" else "discard",
                p,
                reason=reason,
                requested_tick=item.tick,
            )

    def close(self, world):
        for item in list(self.pending.values()):
            self.cancel(world, item.mouse, "run ended")

    def poll(self, world):
        for key, item in list(self.pending.items()):
            if world.tick - item.tick >= self.max_ticks:
                self.cancel(world, item.mouse, "expired")
            elif item.task.done():
                del self.pending[key]
                if item.task.cancelled():
                    world.log(
                        "discard",
                        item.mouse,
                        reason="cancelled",
                        requested_tick=item.tick,
                    )
                    continue
                choice, ms = item.task.result()
                if choice is None:
                    world.log(
                        "failure", item.mouse, requested_tick=item.tick, latency_ms=ms
                    )
                else:
                    world.apply(
                        item.mouse,
                        item.observation,
                        choice,
                        requested_tick=item.tick,
                        latency_ms=ms,
                    )
