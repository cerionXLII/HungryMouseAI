import asyncio
import json
import os
import ssl
import time
from pathlib import Path

import httpx
from dotenv import dotenv_values
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from . import jev
from .trial import Trial
from .world import HZ, World

app = FastAPI()
app.state.live_used = False


@app.websocket("/game")
async def game(ws: WebSocket):
    if ws.headers.get("origin") not in (
        "http://127.0.0.1:8765",
        "http://localhost:8765",
    ):
        return await ws.close()
    await ws.accept()
    directory = Path("data/logs")
    directory.mkdir(parents=True, exist_ok=True)
    key = os.environ.get("TYPESAFE_API_KEY") or dotenv_values(
        ".env", interpolate=False
    ).get("TYPESAFE_API_KEY")
    client = httpx.AsyncClient(verify=ssl.create_default_context(), trust_env=False)
    trial = None
    with (directory / f"{time.time_ns()}.jsonl").open("w", encoding="utf8") as file:

        def record(e):
            file.write(json.dumps(e) + "\n")

        world = World(emit=record)
        due = time.monotonic()
        tick_ms = 0
        try:
            while True:
                await ws.send_json(
                    dict(
                        world.snapshot(),
                        trial=trial.summary() if trial else None,
                        configured=bool(key),
                        used=app.state.live_used,
                        model=jev.MODEL,
                        price=jev.price() / 1000,
                        tick_ms=tick_ms,
                    )
                )
                file.flush()
                due += 1 / HZ
                while (delay := due - time.monotonic()) > 0:
                    try:
                        msg = await asyncio.wait_for(ws.receive_json(), delay)
                    except TimeoutError:
                        break
                    k, v = msg.get("k"), msg.get("v")
                    if k == "trial" and trial is None and v in ("demo", "confirm-paid"):
                        live = v == "confirm-paid"
                        if live and (not key or app.state.live_used):
                            continue
                        if live:
                            app.state.live_used = True
                        world.scheduler.close(world)
                        trial = Trial(world.seed, client, key if live else None, record)
                        world = trial.world
                    elif k == "reset":
                        if trial:
                            trial.stop("Reset")
                        trial = None
                        world.scheduler.close(world)
                        world = World(int(v[0]) % 1000000, bool(v[1]), record)
                    elif trial and k in ("pause", "stop"):
                        trial.stop("Stopped")
                    elif trial and k != "select":
                        continue
                    elif k != "input" or (
                        isinstance(v, list)
                        and len(v) == 3
                        and all(i in (-1, 0, 1) for i in v)
                    ):
                        world.command(k, v)
                before = time.monotonic()
                if trial:
                    trial.advance()
                else:
                    world.step()
                tick_ms = (time.monotonic() - before) * 1000
                if time.monotonic() - due > 0.25:
                    due = time.monotonic()
        except (WebSocketDisconnect, OSError):
            pass
        finally:
            if trial:
                trial.stop("Disconnected")
            world.scheduler.close(world)
            await client.aclose()


app.mount("/", StaticFiles(directory="frontend/dist", html=True, check_dir=False))
