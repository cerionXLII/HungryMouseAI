import asyncio
import json
import time
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from .world import HZ, World

app = FastAPI()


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
    with (directory / f"{time.time_ns()}.jsonl").open("w", encoding="utf8") as file:

        def record(e):
            file.write(json.dumps(e) + "\n")

        world = World(emit=record)
        due = time.monotonic()
        try:
            while True:
                await ws.send_json(world.snapshot())
                file.flush()
                due += 1 / HZ
                while (delay := due - time.monotonic()) > 0:
                    try:
                        msg = await asyncio.wait_for(ws.receive_json(), delay)
                    except TimeoutError:
                        break
                    k, v = msg.get("k"), msg.get("v")
                    if k == "reset":
                        world = World(int(v[0]) % 1000000, bool(v[1]), record)
                    elif k != "input" or (
                        isinstance(v, list)
                        and len(v) == 3
                        and all(i in (-1, 0, 1) for i in v)
                    ):
                        world.command(k, v)
                world.step()
                if time.monotonic() - due > 0.25:
                    due = time.monotonic()
        except (WebSocketDisconnect, OSError):
            pass


app.mount("/", StaticFiles(directory="frontend/dist", html=True, check_dir=False))
