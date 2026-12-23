import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Pause,
  Play,
  StepForward,
  RotateCcw,
  Shuffle,
  Plus,
  Minus,
  Scan,
  Focus,
  Gamepad2,
  Timer,
  Cat,
  PanelRight,
  Activity,
  TreePine,
  FlaskConical,
} from "lucide-react";
import "@fontsource/nunito/latin-700.css";
import "@fontsource/nunito/latin-900.css";
import "./style.css";
import { paint, camera as cam, Game } from "./field";
import { Trial, usd } from "./Trial";
import { Lab } from "./Lab";
import { Arena } from "./Arena";
const inLab = location.search.includes("lab");
const ws = new WebSocket("ws://" + location.host + (inLab ? "/lab" : "/game"));
function send(k: string, v?: unknown) {
  if (ws.readyState === 1) ws.send(JSON.stringify({ k, v }));
}
function clock(sec: number) {
  return [Math.floor(sec / 60), Math.floor(sec % 60)]
    .map((n) => ("0" + n).slice(-2))
    .join(":");
}
const icon = (
  <svg
    width="50"
    height="46"
    viewBox="0 0 52 46"
    fill="#faf1d8"
    stroke="#483b32"
    strokeWidth="2.6"
  >
    <circle cx="13" cy="14" r="11" />
    <circle cx="38" cy="14" r="11" />
    <g fill="#ffa798" stroke="none">
      <circle cx="13" cy="14" r="7" />
      <circle cx="38" cy="14" r="7" />
    </g>
    <path d="M9 29Q10 10 26 10Q42 10 43 29Q41 42 26 43Q11 42 9 29Z" />
    <g fill="#483b32" stroke="none">
      <ellipse cx="19" cy="25" rx="2.4" ry="3" />
      <ellipse cx="33" cy="25" rx="2.4" ry="3" />
      <ellipse cx="26" cy="31" rx="3" ry="2" />
    </g>
    <path
      strokeWidth="1.6"
      d="M14 31L3 29M14 34L4 36M38 31L49 29M38 34L48 36"
    />
  </svg>
);
function App() {
  const [game, set] = useState<Game>(),
    [closed, close] = useState(false),
    [panel, toggle] = useState(true),
    [follow, track] = useState(false);
  const canvas = useRef<HTMLCanvasElement>(null),
    drag = useRef<number[]>([]);
  function followMouse(on: boolean) {
    cam.follow = on;
    track(on);
  }
  function reset(seed: number, challenge: boolean) {
    followMouse(challenge);
    Object.assign(cam, { x: 48, y: 48, zoom: challenge ? 2.8 : 1 });
    send("reset", [seed, challenge]);
  }
  function zoom(f: number) {
    cam.zoom = Math.max(0.65, Math.min(4, cam.zoom * f));
  }
  useEffect(() => {
    let current: Game | undefined,
      frame = 0,
      last = 0;
    let previous = new Map<number, Game["items"][number]>(),
      received = 0;
    ws.onmessage = (e) => {
      previous = new Map(current?.items.map((q) => [q.id, q]));
      received = performance.now();
      current = JSON.parse(e.data);
      if (performance.now() - last > 80 || current?.paused || !last) {
        set(current);
        last = performance.now();
      }
    };
    ws.onclose = () => close(true);
    function draw() {
      if (current && canvas.current) {
        const progress = Math.min(1, (performance.now() - received) * 0.03);
        const items = current.items.map((q) => {
          const before = previous.get(q.id);
          if (
            !before ||
            current?.paused ||
            Math.hypot(before.x - q.x, before.y - q.y) > 1
          )
            return q;
          return {
            ...q,
            x: before.x + (q.x - before.x) * progress,
            y: before.y + (q.y - before.y) * progress,
          };
        });
        paint(canvas.current, { ...current, items });
      }
      frame = requestAnimationFrame(draw);
    }
    draw();
    const keys = new Set<string>();
    function input() {
      if (current?.human)
        send("input", [
          +keys.has("d") - +keys.has("a"),
          +keys.has("s") - +keys.has("w"),
          keys.has("shift"),
        ]);
    }
    function key(e: KeyboardEvent) {
      if (e.repeat) return;
      if (
        e.code === "Space" &&
        e.target === document.body &&
        e.type === "keydown"
      ) {
        e.preventDefault();
        send("pause");
      }
      const k = e.key.toLowerCase();
      if (["w", "a", "s", "d", "shift"].includes(k)) {
        if (e.type === "keydown") keys.add(k);
        else keys.delete(k);
        input();
      }
    }
    window.onkeydown = window.onkeyup = key;
    window.onblur = () => {
      keys.clear();
      input();
    };
    return () => cancelAnimationFrame(frame);
  }, []);
  if (!game)
    return (
      <h2>
        {closed
          ? "Connection lost. Restart the server and refresh."
          : "Growing the meadow…"}
      </h2>
    );
  const g = game,
    p = g.mouse,
    o = g.obs,
    all = Object.values(g.stats),
    food = all.reduce((a, b) => a + b.food, 0),
    deaths = all.reduce((a, b) => a + b.capture + b.hunger, 0);
  const me = g.human;
  return (
    <>
      <header>
        <div className="brand">{icon}Hungry Mouse</div>
        <div className="tabs">
          {[false, true].map((challenge, i) => (
            <button
              key={i}
              className={challenge === g.challenge ? "active" : ""}
              onClick={() => {
                if (challenge !== g.challenge) reset(g.seed, challenge);
              }}
            >
              {challenge ? <FlaskConical /> : <TreePine />}
              {challenge ? "Cheese or cover?" : "Meadow"}
            </button>
          ))}
          <button
            disabled={!!g.trial && !g.trial.reason}
            onClick={() => location.assign("/?lab")}
          >
            Experiments
          </button>
        </div>
        <div className="offline">
          <i />
          {closed
            ? "Disconnected · refresh"
            : g.trial?.live
              ? "Jev trial"
              : "Offline mode"}{" "}
          <span>
            {g.trial?.live
              ? g.trial.unknown
                ? "Cost incomplete"
                : usd(g.trial.spent)
              : "$0.00"}
          </span>
        </div>
      </header>
      <main className={panel ? "" : "wide"}>
        <section>
          <div className="tools">
            <button
              className="primary"
              onClick={() =>
                g.trial?.reason ? reset(g.seed, g.challenge) : send("pause")
              }
            >
              {g.paused ? <Play /> : <Pause />}
              {g.trial
                ? g.trial.reason
                  ? "Exit"
                  : "Stop"
                : g.paused
                  ? "Play"
                  : "Pause"}
            </button>
            <button
              title="Step one tick"
              disabled={!g.paused || !!g.trial}
              onClick={() => send("step")}
            >
              <StepForward />
            </button>
            <button
              title="Restart this seed"
              onClick={() => reset(g.seed, g.challenge)}
            >
              <RotateCcw />
            </button>
            <b className="time">
              <Timer />
              {clock(g.tick / 30)}
              {g.paused && <small>+{g.tick % 30}t</small>}
            </b>
            <div className="space" />
            <span className="seed">Seed {g.seed}</span>
            <button
              title="New seed"
              onClick={() =>
                reset(Math.floor(Math.random() * 99999), g.challenge)
              }
            >
              <Shuffle />
            </button>
            <button title="Toggle inspector" onClick={() => toggle(!panel)}>
              <PanelRight />
            </button>
          </div>
          <div className="field">
            <canvas
              ref={canvas}
              onWheel={(e) => zoom(e.deltaY > 0 ? 0.9 : 1.1)}
              onPointerDown={(e) => {
                drag.current = [e.clientX, e.clientY, cam.x, cam.y];
                e.currentTarget.setPointerCapture(e.pointerId);
              }}
              onPointerMove={(e) => {
                if (me || !drag.current.length) return;
                let [x, y, a, b] = drag.current;
                if (Math.hypot(x - e.clientX, y - e.clientY) > 4) {
                  followMouse(false);
                  cam.x = Math.max(
                    0,
                    Math.min(100, a + (x - e.clientX) / cam.scale),
                  );
                  cam.y = Math.max(
                    0,
                    Math.min(100, b + (y - e.clientY) / cam.scale),
                  );
                }
              }}
              onPointerUp={(e) => {
                const [x, y] = drag.current;
                drag.current = [];
                if (me || Math.hypot(x - e.clientX, y - e.clientY) > 5) return;
                const b = e.currentTarget.getBoundingClientRect();
                const q = g.items.find(
                  (q) =>
                    q.kind === "mouse" &&
                    Math.hypot(
                      (q.x - cam.x) * cam.scale +
                        b.width / 2 +
                        b.left -
                        e.clientX,
                      (q.y - cam.y) * cam.scale +
                        b.height / 2 +
                        b.top -
                        e.clientY,
                    ) < Math.max(14, cam.scale * 1.9),
                );
                if (q) {
                  send("select", q.id);
                  toggle(true);
                }
              }}
            />
            {!me && (
              <div className="zoom">
                <button title="Zoom in" onClick={() => zoom(1.2)}>
                  <Plus />
                </button>
                <button title="Zoom out" onClick={() => zoom(0.83)}>
                  <Minus />
                </button>
                <button
                  title="Center meadow"
                  onClick={() => {
                    followMouse(false);
                    Object.assign(cam, { x: 50, y: 50, zoom: 1 });
                  }}
                >
                  <Scan />
                </button>
              </div>
            )}
            {g.paused && !g.trial && (
              <button className="banner" onClick={() => send("pause")}>
                <Play />
                Paused · {g.challenge ? "Play scenario" : "Resume"}
              </button>
            )}
            {me && (
              <button className="human" onClick={() => send("human")}>
                WASD · Shift to sprint · Release mouse
              </button>
            )}
          </div>
          <footer>
            {g.trial && !g.trial.arena && (
              <b>
                <i style={{ background: "#67ddea" }} />
                Test
              </b>
            )}
            <b>
              <i className="white" />
              Rules
            </b>
            <b>
              <i className="purple" />
              Random
            </b>
            <b>
              <Cat /> {g.challenge ? "1 cat" : "3 cats"}
            </b>
            <div className="space" />
            <span>
              {me ? "8 m vision" : "Click a mouse to inspect · Drag to pan"}
            </span>
          </footer>
        </section>
        {panel && (
          <aside>
            {!g.challenge && (!g.trial || g.trial.arena) && (
              <Arena
                game={g}
                start={(v, prompt, swap) => {
                  followMouse(false);
                  Object.assign(cam, { x: 50, y: 50, zoom: 1 });
                  ws.send(JSON.stringify({ k: "trial", v, prompt, swap }));
                }}
              />
            )}
            <Trial
              game={g}
              start={(mode) => {
                followMouse(true);
                cam.zoom = g.challenge ? 2.8 : 1.35;
                send("trial", mode);
              }}
              reset={() => reset(g.seed, g.challenge)}
            />
            <article>
              <h3>
                <Activity />
                Run overview
              </h3>
              <div className="numbers">
                {[
                  [g.challenge ? 1 : 20, g.challenge ? "Mouse" : "Mice"],
                  [food, "Cheese"],
                  [deaths, "Deaths"],
                ].map(([n, l]) => (
                  <div key={l}>
                    <strong>{n}</strong>
                    {l}
                  </div>
                ))}
              </div>
              <details>
                <summary>Survival by controller</summary>
                {Object.entries(g.stats).map(([name, s]) => (
                  <p key={name}>
                    <b>{name}</b> · {s.food} eaten · {s.capture} caught ·{" "}
                    {s.hunger} starved
                    <br />
                    Mean completed life{" "}
                    {s.capture + s.hunger
                      ? clock(s.seconds / (s.capture + s.hunger))
                      : "—"}
                  </p>
                ))}
              </details>
            </article>
            <article>
              <h3>
                <Focus />
                Mouse inspector
              </h3>
              <div className="identity">
                <div className="face">{icon}</div>
                <div>
                  <strong>{p.name}</strong> <small>#{p.id}</small>
                  <br />
                  <small>
                    Age {clock((g.tick - p.born) / 30)} · {o.heading}
                  </small>
                </div>
                <div className="space" />
                {g.trial ? (
                  p.policy
                ) : me ? (
                  "Human"
                ) : (
                  <select
                    aria-label="Controller"
                    value={p.policy}
                    onChange={(e) => send("policy", e.target.value)}
                  >
                    <option>Rules</option>
                    <option>Random</option>
                  </select>
                )}
              </div>
              {(["hunger", "energy"] as const).map((k) => (
                <div className="meter" key={k}>
                  {k}
                  <div className={k}>
                    <div style={{ width: p[k] + "%" }} />
                  </div>
                  {Math.round(p[k])}%
                </div>
              ))}
              <div className="choice">
                <small>{p.safe ? "In cover" : "Current action"}</small>
                <b>{p.last}</b>
              </div>
              <div className="buttons">
                <button
                  className="gold"
                  disabled={!!g.trial}
                  onClick={() => {
                    send("human");
                    followMouse(!me);
                  }}
                >
                  <Gamepad2 />
                  {me ? "Release" : "Play as " + p.name}
                </button>
                {!me && (
                  <button
                    className={follow ? "active" : ""}
                    onClick={() => followMouse(!follow)}
                  >
                    <Focus />
                    {follow ? "Unfollow" : "Follow"}
                  </button>
                )}
              </div>
              <details open>
                <summary>In sight · {o.visible.length}</summary>
                {o.visible.length ? (
                  o.visible.map((q) => (
                    <div className="sight" key={q.id}>
                      {q.kind} #{q.id}
                      <span>
                        {q.meters.toFixed(1)} m {q.bearing}
                      </span>
                    </div>
                  ))
                ) : (
                  <small>Nothing within 8 m</small>
                )}
              </details>
              <details>
                <summary>Decision details</summary>
                <p>{o.actions.join(" · ")}</p>
                <p>
                  {g.trial &&
                  (p.policy === "Jev" || p.policy.startsWith("jev-"))
                    ? "See the Jev trial panel for returned values."
                    : "Confidence and probabilities unavailable"}
                </p>
                <p>
                  Memory ·{" "}
                  {o.memory
                    .map((q) => q.kind + " #" + q.id + " (" + q.age + "s)")
                    .join(", ") || "Empty"}
                </p>
                <p>Recent · {p.recent.join(" · ") || "None"}</p>
              </details>
            </article>
            {!me && (
              <article>
                <h3>
                  <Timer />
                  Meadow events
                </h3>
                {g.news.map((n, i) => (
                  <p key={i}>{n}</p>
                ))}
              </article>
            )}
          </aside>
        )}
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  inLab ? <Lab ws={ws} icon={icon} /> : <App />,
);
