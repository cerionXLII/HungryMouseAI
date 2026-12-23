"""Seeded offline world. Distances in metres, time in ticks."""

import math as m
from random import Random

from .decisions import Scheduler

HZ = 30
DIRECTIONS = ["E", "SE", "S", "SW", "W", "NW", "N", "NE"]
NAMES = [
    "Pip",
    "Clover",
    "Basil",
    "Peanut",
    "Olive",
    "Fig",
    "Maple",
    "Mochi",
    "Dot",
    "Muffin",
    "Poppy",
    "Scout",
    "Crumb",
    "Gus",
    "Pepper",
    "Bean",
    "Pebble",
    "Nibbles",
    "Hazel",
    "Brie",
]


def dist(a, b):
    return m.hypot(a["x"] - b["x"], a["y"] - b["y"])


def angle(a, b):
    return m.atan2(b["y"] - a["y"], b["x"] - a["x"])


def compass(a):
    return DIRECTIONS[round(a * 4 / m.pi) % 8]


def decide(obs, policy, rng):
    choices = obs["actions"]
    if policy == "Random":
        return rng.choice(choices)

    def first(verb):
        return next((s for s in choices if s.startswith(verb)), None)

    if first("Flee"):
        if obs["safe"]:
            return "Rest"
        return first("Hide") or first("Flee")
    if first("Eat"):
        return first("Eat")
    if obs["energy"] < 35:
        return "Rest"
    return "Explore " + (
        obs["heading"] if rng.random() < 0.8 else rng.choice(DIRECTIONS)
    )


class World:
    def __init__(
        self, seed=4217, challenge=False, emit=lambda e: None, *, controllers=None
    ):
        self.seed, self.challenge, self.emit = seed, challenge, emit
        self.tick = self.serial = self.selected = 0
        self.paused = challenge
        self.first_choice_only = False
        self.external_actions = False
        self.interval = HZ
        self.rng = Random(seed)
        self.human = False
        self.input = (0, 0, False)
        self.stats = {
            p: {"food": 0, "capture": 0, "hunger": 0, "seconds": 0}
            for p in ["Rules", "Random", "Human", "Mixed"]
        }
        self.objects = []
        self.mice = []
        self.news = []
        self.scheduler = Scheduler(controllers or {}, max_ticks=2 * HZ)
        self.log("start", seed=seed, challenge=challenge)
        for kind, n in [
            ("rock", 22),
            ("burrow", 10),
            ("cheese", 40),
            ("cat", 3),
            ("mouse", 20),
        ]:
            for i in range(
                1 if challenge and kind != "rock" else (0 if challenge else n)
            ):
                p = self.spawn(kind)
                if challenge:
                    p.update(
                        x={"mouse": 50, "cat": 56, "cheese": 52, "burrow": 46}[kind],
                        y=50,
                        a=m.pi if kind == "cat" else 0,
                        speed=3.5 if kind == "cat" else 0,
                    )
                if kind == "mouse":
                    self.mice.append(self.mouse(p, "Rules" if i % 2 == 0 else "Random"))
                else:
                    self.objects.append(p)
        self.rocks = [p for p in self.objects if p["kind"] == "rock"]
        self.holes = [p for p in self.objects if p["kind"] == "burrow"]
        self.cats = [p for p in self.objects if p["kind"] == "cat"]
        self.food = [p for p in self.objects if p["kind"] == "cheese"]

    def spawn(self, kind):
        self.serial += 1
        while True:
            p = {
                "id": self.serial,
                "kind": kind,
                "x": self.rng.uniform(3, 97),
                "y": self.rng.uniform(3, 97),
                "a": self.rng.random() * 6.28,
                "speed": 0,
            }
            if kind == "mouse" and not self.mice and not self.challenge:
                p.update(x=50, y=50)
                return p
            if kind != "mouse" and m.hypot(p["x"] - 50, p["y"] - 50) < (
                5 if kind == "rock" else 4
            ):
                continue
            if all(
                dist(p, q) > (5 if "rock" in (kind, q["kind"]) else 2.8)
                for q in self.objects + self.mice
            ):
                return p

    def mouse(self, p, policy):
        return dict(
            p,
            name=NAMES[(p["id"] - 1 - len(self.objects)) % 20],
            policy=policy,
            cohort=policy,
            born=self.tick,
            hunger=78 if self.challenge else self.rng.randrange(15, 55),
            energy=100,
            safe=False,
            last="Rest",
            recent=[],
            memory={},
            target=None,
        )

    def log(self, event, p=None, **data):
        if p:
            data.update(mouse=p["id"], policy=p["policy"])
            if event not in {
                "decision",
                "request",
                "skipped",
                "discard",
                "failure",
                "timeout",
            }:
                p["recent"] = (p["recent"] + [event])[-3:]
                self.news = ([f"{p['name']} · {event}"] + self.news)[:4]
        self.emit(dict(version=1, tick=self.tick, event=event, **data))

    def visible(self, p, q):
        d = dist(p, q)
        if d > 8:
            return False
        if not d:
            return True
        x, y = (q["x"] - p["x"]) / d, (q["y"] - p["y"]) / d
        for r in self.rocks:
            if r is q:
                continue
            a, b = r["x"] - p["x"], r["y"] - p["y"]
            if 0 < a * x + b * y < d and abs(a * y - b * x) < 1.65:
                return False
        return True

    def observe(self, p):
        seen = []
        for q in self.objects + self.mice:
            if q is p or q.get("safe") or not self.visible(p, q):
                continue
            seen.append(
                {
                    "id": q["id"],
                    "kind": q["kind"],
                    "meters": round(dist(p, q), 2),
                    "bearing": compass(angle(p, q)),
                    "heading": compass(q["a"]),
                    "speed": q["speed"],
                }
            )
        seen.sort(key=lambda q: q["meters"])
        actions = ["Rest"] + ["Explore " + d for d in DIRECTIONS]
        for q in seen:
            verb = {"cheese": "Eat", "cat": "Flee", "burrow": "Hide"}.get(q["kind"])
            if verb:
                actions.append(f"{verb} #{q['id']}")
        return {
            "visible": seen,
            "actions": actions,
            "heading": compass(p["a"]),
            "energy": p["energy"],
            "hunger": p["hunger"],
            "safe": p["safe"],
            "recent": p["recent"],
            "intention": p["last"],
            "memory": [
                dict(q, age=round((self.tick - t) / HZ, 1))
                for t, q in p["memory"].values()
                if self.tick - t < 300
            ],
        }

    def choose(self, p):
        obs = self.observe(p)
        for q in obs["visible"]:
            if q["kind"] in ("cheese", "burrow"):
                p["memory"][q["id"]] = (self.tick, q)
        p["memory"] = dict(sorted(p["memory"].items(), key=lambda x: x[1][0])[-3:])
        if self.scheduler.submit(self, p, obs):
            return
        self.apply(p, obs, decide(obs, p["policy"], self.rng))

    def apply(self, p, obs, choice, **timing):
        if choice not in obs["actions"] or (
            timing and choice not in self.observe(p)["actions"]
        ):
            self.log("discard", p, reason="unavailable action", **timing)
            return
        p.update(last=choice, target=None)
        if choice.startswith("Explore"):
            p["a"] = DIRECTIONS.index(choice.split()[1]) * m.pi / 4
        elif "#" in choice:
            q = next(o for o in self.objects if o["id"] == int(choice.split("#")[1]))
            p["a"] = angle(p, q) + (m.pi if choice.startswith("Flee") else 0)
            if not choice.startswith("Flee"):
                p["target"] = {"x": q["x"], "y": q["y"], "id": q["id"]}
        self.log(
            "decision", p, observation=obs, selected=choice, applied=choice, **timing
        )

    def move(self, p, speed):
        p["speed"] = speed
        if not speed:
            return
        for off in [0, 0.5, -0.5, 1, -1, 1.55, -1.55]:
            a = p["a"] + off
            q = {
                "x": p["x"] + speed * m.cos(a) / HZ,
                "y": p["y"] + speed * m.sin(a) / HZ,
            }
            if not all(0.45 < v < 99.55 for v in q.values()):
                continue
            if any(dist(q, r) < 2 for r in self.rocks):
                continue
            if p["kind"] == "cat" and any(dist(q, r) < 1.4 for r in self.holes):
                continue
            p.update(q, a=a)
            return
        p["a"] += m.pi
        p["speed"] = 0

    def step(self, force=False):
        if self.paused and not force:
            return
        self.scheduler.poll(self)
        for i, p in enumerate(self.mice):
            if self.human and i == self.selected:
                x, y, run = self.input
                if x or y:
                    p["a"] = m.atan2(y, x)
                speed = 3 if run and p["energy"] > 1 else 1
                if not (x or y):
                    speed = 0
                p["last"] = ["Rest", "Walk", "", "Sprint"][speed]
            else:
                if (
                    not self.external_actions
                    and (not self.first_choice_only or self.tick == 0)
                ) and self.tick % self.interval == i * self.interval // len(self.mice):
                    self.choose(p)
                speed = (
                    0
                    if p["last"] == "Rest"
                    else 3
                    if p["last"].startswith(("Hide", "Flee")) and p["energy"] > 1
                    else 1
                )
                if p["target"]:
                    if dist(p, p["target"]) < 0.2:
                        speed = 0
                    else:
                        p["a"] = angle(p, p["target"])
            self.move(p, speed)
            p["energy"] = max(
                0,
                min(
                    100,
                    p["energy"] + (-16 if speed == 3 else 12 if not speed else 1) / HZ,
                ),
            )
            p["hunger"] += 0.85 / HZ
            safe = any(dist(p, h) < 1 for h in self.holes)
            if safe != p["safe"]:
                self.log("In cover" if safe else "Left cover", p)
            p["safe"] = safe
            for f in self.food:
                if dist(p, f) < 0.95:
                    p["hunger"] = max(0, p["hunger"] - 35)
                    self.stats[p["cohort"]]["food"] += 1
                    self.log("Ate cheese", p, cohort=p["cohort"])
                    f.update(self.spawn("cheese"))
                    break
        for cat in self.cats:
            prey = min(
                (p for p in self.mice if not p["safe"] and self.visible(cat, p)),
                key=lambda p: dist(p, cat),
                default=None,
            )
            if prey and self.tick >= cat.get("ready", 0):
                if not cat.get("chasing"):
                    cat.update(chasing=True, end=self.tick + 105)
                cat["a"] = angle(cat, prey)
            if cat.get("chasing") and (not prey or self.tick >= cat["end"]):
                cat.update(chasing=False, ready=self.tick + 150, a=cat["a"] + m.pi)
            if not cat.get("chasing") and self.tick % 90 == 0:
                cat["a"] += self.rng.uniform(-1, 1)
            self.move(cat, 3.5 if cat.get("chasing") else 1.15)
        self.tick += 1
        for i, p in enumerate(self.mice):
            cause = (
                "hunger"
                if p["hunger"] >= 100
                else "capture"
                if not p["safe"] and any(dist(c, p) < 1.2 for c in self.cats)
                else None
            )
            if cause:
                self.scheduler.cancel(self, p, "life ended")
                age = (self.tick - p["born"]) / HZ
                stats = self.stats[p["cohort"]]
                stats[cause] += 1
                stats["seconds"] += age
                self.log(
                    "Caught" if cause == "capture" else "Starved",
                    p,
                    age=age,
                    cohort=p["cohort"],
                )
                if self.first_choice_only:
                    self.paused = True
                    continue
                self.mice[i] = self.mouse(self.spawn("mouse"), p["policy"])
                self.mice[i]["name"] = p["name"]
                if self.selected == i and self.human:
                    self.human = False
                if self.challenge:
                    self.paused = True

    def command(self, k, v=None):
        p = self.mice[self.selected]
        if k == "pause":
            self.paused = not self.paused
        if k == "step" and self.paused:
            self.step(True)
        if k == "select" and not self.human:
            self.selected = next(
                (i for i, q in enumerate(self.mice) if q["id"] == v), self.selected
            )
        if k == "input" and self.human:
            self.input = v
        if k == "human" or (
            k == "policy" and not self.human and v in ["Rules", "Random"]
        ):
            self.scheduler.cancel(self, p, "controller changed")
            if k == "human":
                self.human = not self.human
                self.input = (0, 0, False)
            else:
                p["policy"] = v
            p.update(
                cohort=("Human" if self.human else p["policy"])
                if self.tick == p["born"]
                else "Mixed",
                last="Rest",
                target=None,
            )
            self.log("Human" if self.human else p["policy"], p)

    def snapshot(self):
        p = self.mice[self.selected]
        obs = self.observe(p)
        ids = {o["id"] for o in obs["visible"]} | {p["id"]}
        items = [
            {k: v for k, v in q.items() if k not in ("memory", "recent", "target")}
            for q in self.objects + self.mice
            if not self.human or q["id"] in ids
        ]
        return {
            "seed": self.seed,
            "tick": self.tick,
            "paused": self.paused,
            "challenge": self.challenge,
            "human": self.human,
            "items": items,
            "mouse": p,
            "obs": obs,
            "stats": self.stats,
            "news": [] if self.human else self.news,
        }
