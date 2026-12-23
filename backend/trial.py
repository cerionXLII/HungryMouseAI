"""One trial owns one fresh meadow, one controller slot and one bounded ledger."""

import asyncio
from math import ceil
from random import Random
from time import monotonic

from . import jev
from .world import World, decide


class Trial:
    def __init__(self, seed, client, key, emit, *, clock=monotonic):
        self.live = bool(key)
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
        self.world = World(seed, emit=self.event, controllers={self.policy: self.run})
        self.world.stats[self.policy] = dict.fromkeys(
            ("food", "hunger", "capture", "seconds"), 0
        )
        self.world.mice[0].update(policy=self.policy, cohort=self.policy)
        self.write(
            "trial_start",
            model=jev.MODEL if self.live else "delayed rules",
            price_version=jev.PRICE_VERSION,
            budget_nano=jev.BUDGET,
            limit=jev.LIMIT,
            duration=jev.DURATION,
        )

    def write(self, event, **data):
        self.emit(
            dict(
                version=1, event=event, tick=self.world.tick, policy=self.policy, **data
            )
        )

    def event(self, e):
        self.emit(e)
        if e.get("policy") != self.policy:
            return
        if e["event"] == "skipped":
            self.skipped += 1
        if (
            e["event"] not in ("decision", "discard", "failure", "timeout")
            or not self.rows
        ):
            return
        row = self.rows[-1]
        if row["status"] != "pending":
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

    async def run(self, obs):
        # Pace by wall time even if physics catches up after a slow frame.
        await asyncio.sleep(max(0, self.next_call - self.clock()))
        if self.reason or self.world.paused or self.limit():
            return None
        started = self.clock()
        self.next_call = started + 1
        row = {
            "number": len(self.rows) + 1,
            "mouse": self.world.mice[0]["id"],
            "tick_sent": self.world.tick,
            "observation": obs,
            "status": "pending",
            "rate": jev.price() if self.live else 0,
        }
        self.rows.append(row)
        if self.live:
            row["payload"] = jev.payload(obs)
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
