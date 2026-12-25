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

from . import jev, lab, luna
from .trial import Trial
from .world import HZ, World

app = FastAPI()
app.state.live_used = False
app.state.paid_busy = False


def key_for_server(name="TYPESAFE_API_KEY"):
    return os.environ.get(name) or dotenv_values(".env", interpolate=False).get(name)


@app.websocket("/lab")
async def experiments(ws: WebSocket):
    if ws.headers.get("origin") not in (
        "http://127.0.0.1:8765",
        "http://localhost:8765",
    ):
        return await ws.close()
    await ws.accept()
    key = key_for_server()
    openai_key = key_for_server("OPENAI_API_KEY")
    task = None

    async def index():
        await ws.send_json({"history": list(lab.history())})

    async def execute(config):
        try:
            async with httpx.AsyncClient(
                verify=ssl.create_default_context(), trust_env=False
            ) as client:
                await lab.run(config, client, key, ws.send_json, openai_key=openai_key)
            await ws.send_json({"done": True})
            await index()
        except OSError:
            await ws.send_json({"error": "Could not save this run."})
        finally:
            if config.calls:
                app.state.paid_busy = False

    async def finish(cancel=False):
        if cancel:
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    await ws.send_json(
        {
            "prompts": lab.PROMPTS,
            "scenes": lab.SCENES,
            "configured": bool(key),
            "openai": bool(openai_key),
            "controllers": lab.catalog(),
            "model": jev.MODEL,
            "price": jev.price() / 1000,
            "lunaRates": luna.RATES,
        }
    )
    await index()
    try:
        while True:
            msg = await ws.receive_json()
            try:
                if msg.get("stop") and task:
                    await finish(True)
                    await ws.send_json({"done": True})
                    await index()
                elif "run" in msg:
                    config = lab.Config.model_validate(msg["run"])
                    if task and not task.done():
                        raise ValueError
                    if config.calls:
                        if (
                            not config.ready(key, openai_key)
                            or msg.get("confirm") != config.calls
                            or app.state.paid_busy
                        ):
                            await ws.send_json(
                                {
                                    "error": "Check the key, request count and other active paid runs."
                                }
                            )
                            continue
                        app.state.paid_busy = True
                    task = asyncio.create_task(execute(config))
                elif "id" in msg:
                    data = lab.load(msg["id"])
                    if "replay" in msg:
                        pos = (
                            len(data["rows"]) - 1
                            if msg.get("latest")
                            else int(msg["replay"])
                        )
                        row = data["rows"][pos]
                        frames = lab.replay(
                            lab.Config.model_validate(data["meta"]["config"]), row
                        )
                        await ws.send_json(
                            {"frames": frames, "seed": row["seed"], "index": pos}
                        )
                    else:
                        await ws.send_json({"result": data})
            except (ValueError, TypeError, KeyError, IndexError, OSError):
                await ws.send_json(
                    {"error": "Invalid configuration or unavailable saved run."}
                )
    except WebSocketDisconnect:
        pass
    finally:
        if task:
            await finish(True)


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
    key = key_for_server()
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
                    if (
                        k == "trial"
                        and trial is None
                        and v in ("demo", "confirm-paid", "arena-demo", "arena-paid")
                    ):
                        live = v in ("confirm-paid", "arena-paid")
                        arena = None
                        if v.startswith("arena"):
                            if world.challenge or msg.get("prompt") not in lab.PROMPTS:
                                continue
                            arena = {
                                "prompt": msg["prompt"],
                                "swap": bool(msg.get("swap")),
                            }
                        if live and (
                            not key or app.state.live_used or app.state.paid_busy
                        ):
                            continue
                        if live:
                            app.state.live_used = True
                            app.state.paid_busy = True
                        world.scheduler.close(world)
                        trial = Trial(
                            world.seed,
                            client,
                            key if live else None,
                            record,
                            challenge=world.challenge,
                            arena=arena,
                        )
                        trial_released = False
                        world = trial.world
                    elif k == "reset":
                        if trial:
                            trial.stop("Reset")
                            if trial.live and not trial_released:
                                app.state.paid_busy = False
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
                    if trial.live and trial.reason and not trial_released:
                        app.state.paid_busy = False
                        trial_released = True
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
                if trial.live and not trial_released:
                    app.state.paid_busy = False
            world.scheduler.close(world)
            await client.aclose()


app.mount("/", StaticFiles(directory="frontend/dist", html=True, check_dir=False))
