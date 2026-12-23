"""One trial owns one fresh meadow, one controller slot and one bounded ledger."""

import asyncio
from math import ceil
from random import Random
from time import monotonic

from . import jev
from .lab import PROMPTS
from .world import HZ, World, decide

MODELS = (jev.MODEL, "jev-1.14.0")


def outcome(world):
    if world.paused:
        return "Caught"
    if world.mice[0]["safe"]:
        return "In cover"
    if world.tick >= 5 * HZ:
        return "Survived outside"
    return None


def baseline(seed, policy):
    world = World(seed, challenge=True)
    world.first_choice_only = True
    world.command("policy", policy)
    world.paused = False
    world.step()
    first = world.mice[0]["last"]
    while not outcome(world):
        world.step()
    return {
        "policy": policy,
        "first": first,
        "outcome": outcome(world),
        "ticks": world.tick,
        "food": world.stats[policy]["food"],
    }


class Trial:
    def __init__(
        self, seed, client, key, emit, *, clock=monotonic, challenge=False, arena=None
    ):
        self.arena = arena
        self.lock = asyncio.Lock()
        self.live = bool(key)
        self.teams = MODELS if self.live else ("Demo A", "Demo B")
        self.policy = "Jev" if self.live else "Rehearsal"
        self.key = key
        self.client = client
        self.emit = emit
        self.clock = clock
        self.start = clock()
        self.until = self.start + jev.DURATION
        self.next_call = self.start
        self.rng = Random(seed)
        self.rows = []
        self.reason = None
        self.skipped = 0
        self.controls = (
            [baseline(seed, policy) for policy in ("Rules", "Random")]
            if challenge
            else []
        )
        self.world = World(
            seed,
            challenge=challenge,
            emit=self.event,
            controllers={self.policy: self.run},
        )
        self.world.paused = False
        self.world.first_choice_only = challenge
        self.world.stats[self.policy] = dict.fromkeys(
            ("food", "hunger", "capture", "seconds"), 0
        )
        self.world.mice[0].update(policy=self.policy, cohort=self.policy)
        if arena:
            self.world.interval = 2 * HZ
            self.world.scheduler.controllers.clear()
            del self.world.stats[self.policy]
            self.world.mice[1].update(policy="Rules", cohort="Rules")
            for i, model in enumerate(self.teams):
                slot = (i + int(arena["swap"])) % 2 * 10
                self.world.mice[slot].update(policy=model, cohort=model)
                self.world.stats[model] = dict.fromkeys(
                    ("food", "hunger", "capture", "seconds"), 0
                )
                self.world.scheduler.controllers[model] = self.controller(slot, model)
        self.write(
            "trial_start",
            model=jev.MODEL if self.live else "delayed rules",
            price_version=jev.PRICE_VERSION,
            budget_nano=jev.BUDGET,
            limit=1 if challenge else jev.LIMIT,
            duration=jev.DURATION,
            controls=self.controls,
            arena=arena,
            assignments=[p["policy"] for p in self.world.mice],
        )

    def write(self, event, **data):
        self.emit(
            dict(
                version=1, event=event, tick=self.world.tick, policy=self.policy, **data
            )
        )

    def event(self, e):
        self.emit(e)
        if e.get("policy") not in (self.teams if self.arena else (self.policy,)):
            return
        if e["event"] == "skipped":
            self.skipped += 1
        if (
            e["event"] not in ("decision", "discard", "failure", "timeout")
            or not self.rows
        ):
            return
        row = next(
            (
                r
                for r in reversed(self.rows)
                if r["mouse"] == e["mouse"] and r["status"] == "pending"
            ),
            None,
        )
        if row is None:
            return
        row.update(
            status=e["event"],
            applied=e.get("applied"),
            resolved_tick=e["tick"],
            reason=e.get("reason"),
        )
        self.write("trial_result", **row)

    def committed(self):
        return sum(r.get("cost_nano", jev.RESERVE) for r in self.rows)

    def limit(self):
        if self.clock() >= self.until:
            return "Time limit"
        if len(self.rows) >= jev.LIMIT:
            return "Request limit"
        if self.live and self.committed() + jev.RESERVE > jev.BUDGET:
            return "Budget limit"
        if self.rows and self.rows[-1].get("error"):
            return self.rows[-1]["error"]
        return None

    def controller(self, slot, model):
        async def submit(obs):
            async with self.lock:
                return await self.run(obs, slot, model)

        return submit

    async def run(self, obs, slot=0, model=jev.MODEL):
        # Pace by wall time even if physics catches up after a slow frame.
        await asyncio.sleep(max(0, self.next_call - self.clock()))
        if self.reason or self.world.paused or self.limit():
            return None
        started = self.clock()
        self.next_call = started + 1
        row = {
            "number": len(self.rows) + 1,
            "mouse": self.world.mice[slot]["id"],
            "model": model if self.live else "delayed rules",
            "tick_sent": self.world.tick,
            "observation": obs,
            "status": "pending",
            "rate": (jev.price() if model == jev.MODEL else jev.LIST_RATE)
            if self.live
            else 0,
        }
        self.rows.append(row)
        if self.live:
            row["payload"] = jev.payload(obs)
            row["payload"]["model"] = model
            if self.arena:
                row["payload"]["questions"]["action"]["instructions"] += (
                    " " + PROMPTS[self.arena["prompt"]]
                )
        else:
            row["cost_nano"] = 0
        self.write("trial_sent", **row)
        try:
            if self.live:
                async with asyncio.timeout(min(1.9, self.until - started)):
                    row.update(
                        await jev.choose(
                            self.client, self.key, row["payload"], obs["actions"]
                        )
                    )
                if "input_tokens" in row:
                    row["cost_nano"] = row["input_tokens"] * row["rate"]
                    if row["input_tokens"] > 32768:
                        row["error"] = "Usage exceeded context"
            else:
                await asyncio.sleep(0.15)
                row["selected"] = decide(obs, "Rules", self.rng)
        except TimeoutError:
            row["error"] = "Timeout"
        finally:
            row["ms"] = (self.clock() - started) * 1000
        return None if row.get("error") else row.get("selected")

    def stop(self, reason):
        if self.reason:
            return
        self.reason = reason
        self.until = min(self.clock(), self.until)
        self.world.paused = True
        self.world.scheduler.close(self.world)
        self.write("trial_end", summary=self.summary(include_last=False))

    def advance(self):
        if self.reason:
            return
        if self.clock() >= self.until:
            self.stop("Time limit")
            return
        self.world.step()
        if self.world.challenge and (end := outcome(self.world)):
            self.stop(end)
            return
        reason = self.limit()
        if reason and (self.rows and self.rows[-1]["status"] != "pending"):
            self.stop(reason)

    def summary(self, include_last=True):
        elapsed = max(0, min(self.clock(), self.until) - self.start)
        latencies = sorted(
            r["ms"] for r in self.rows if "ms" in r and r["status"] == "decision"
        )

        def percentile(p):
            return latencies[ceil(len(latencies) * p) - 1] if latencies else None

        applied = sum(r["status"] == "decision" for r in self.rows)
        unknown = sum(
            "cost_nano" not in r and r["status"] != "pending" for r in self.rows
        )
        resolved = [r for r in self.rows if r["status"] != "pending"]
        return {
            "controls": self.controls,
            "first": next((r["applied"] for r in resolved if r.get("applied")), None),
            "ticks": self.world.tick,
            "food": sum(s["food"] for s in self.world.stats.values())
            if self.arena
            else self.world.stats[self.policy]["food"],
            "arena": self.arena,
            "live": self.live,
            "reason": self.reason,
            "elapsed": elapsed,
            "requests": len(self.rows),
            "applied": applied,
            "skipped": self.skipped,
            "stale": sum(r["status"] in ("timeout", "discard") for r in resolved),
            "failures": sum(r["status"] == "failure" for r in resolved),
            "unknown": unknown,
            "rate": applied / elapsed if elapsed else 0,
            "p50": percentile(0.5),
            "p95": percentile(0.95),
            "spent": sum(r.get("cost_nano", 0) for r in self.rows) / 1e9,
            "available": max(0, jev.BUDGET - self.committed()) / 1e9,
            "last": resolved[-1] if include_last and resolved else None,
        }
