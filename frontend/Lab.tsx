import { useEffect, useRef, useState, ReactNode } from "react";
import {
  FlaskConical,
  History,
  ChartColumn,
  Play,
  Download,
} from "lucide-react";
import { Item, paint } from "./field";
import { usd } from "./Trial";
import "./lab.css";

type Config = {
  name: string;
  seed: number;
  scene: string;
  repeats: number;
  mode: string;
  policies: string[];
  prompts: Record<string, string>;
  budget: number;
};
type Meta = {
  id: string;
  created: string;
  controllers?: Setup["controllers"];
  config: Config;
  base: string;
};
type Row = {
  model?: string;
  cached_tokens?: number;
  cache_write_tokens?: number;
  recalled?: boolean;
  seed: number;
  policy: string;
  selected?: string;
  applied?: string;
  error?: string;
  outcome?: string;
  ticks: number;
  food: number;
  ms?: number;
  cost: number | null;
  confidence?: number;
  probabilities?: Record<string, number>;
  input_tokens?: number;
  output_tokens?: number;
};
type Result = { meta: Meta; rows: Row[]; status: string; attempts?: number };
type Setup = {
  configured: boolean;
  openai: boolean;
  controllers: Record<
    string,
    { model: string; prompt: string; reserve: number }
  >;
  price: number;
  lunaRates: { input: number; output: number };
  model: string;
  prompts: Config["prompts"];
  scenes: string[];
};
const controls = ["Rules", "Random"];
const initial: Config = {
  name: "First move comparison",
  seed: 4217,
  repeats: 5,
  scene: "Cheese or cover?",
  mode: "Synchronized",
  policies: controls,
  prompts: {},
  budget: 0.01,
};
function exportRun(data: Result, csv = false) {
  const fields: (keyof Row)[] = [
    "recalled",
    "seed",
    "policy",
    "model",
    "cached_tokens",
    "cache_write_tokens",
    "selected",
    "applied",
    "outcome",
    "ticks",
    "food",
    "ms",
    "confidence",
    "input_tokens",
    "output_tokens",
    "cost",
    "error",
  ];
  const content = csv
    ? [
        fields.join(","),
        ...data.rows.map((r) =>
          fields.map((k) => JSON.stringify(r[k] ?? "")).join(","),
        ),
      ].join("\n")
    : JSON.stringify(data, null, 2);
  const url = URL.createObjectURL(
    new Blob([content], { type: csv ? "text/csv" : "application/json" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = data.meta.id + (csv ? ".csv" : ".json");
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
function Replay({ frames, seed }: { frames: Item[][]; seed: number }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    let n = 0;
    function draw() {
      if (!ref.current) return;
      const i = n++ % (frames.length + 8),
        items = frames[Math.min(frames.length - 1, i)];
      paint(
        ref.current,
        {
          items,
          tick: i * 3,
          challenge: true,
          seed,
          human: false,
          mouse: items.find((q) => q.kind === "mouse")!,
        },
        { x: 50, y: 50, zoom: 4.7, follow: false, scale: 1 },
      );
    }
    draw();
    const id = setInterval(draw, 100);
    return () => clearInterval(id);
  }, [frames, seed]);
  return <canvas className="replay" ref={ref} />;
}
function totals(rows: Row[]) {
  const times = rows
    .flatMap((r) => (r.ms == null ? [] : [r.ms]))
    .sort((a, b) => a - b);
  const pct = (q: number) =>
    times.length
      ? Math.round(times[Math.ceil(q * times.length) - 1]) + " ms"
      : "—";
  const known = rows.filter((r) => r.outcome);
  const alive = known.filter(
    (r) => r.outcome === "In cover" || r.outcome === "Survived outside",
  ).length;
  const cost = rows.some((r) => r.cost == null)
    ? "Unknown"
    : usd(rows.reduce((s, r) => s + (r.cost ?? 0), 0));
  return {
    alive,
    n: known.length,
    survival: known.length ? alive / known.length : 0,
    food: known.reduce((s, r) => s + r.food, 0),
    p50: pct(0.5),
    p95: pct(0.95),
    cost,
  };
}
function Board({ data }: { data: Result }) {
  const rows = data.meta.config.policies
    .map((name) => {
      const group = data.rows.filter((r) => r.policy === name);
      const choices: Record<string, number> = {};
      for (const row of group)
        if (row.selected) {
          const verb = row.selected.split(" ")[0];
          choices[verb] = (choices[verb] || 0) + 1;
        }
      const probs = group.filter((r) => r.probabilities);
      const means: Record<string, number> = {};
      for (const r of probs)
        for (const [k, v] of Object.entries(r.probabilities!))
          means[k] = (means[k] || 0) + v / probs.length;
      return {
        name,
        choices,
        means,
        recall: group.filter((r) => r.recalled).length,
        ...totals(group),
      };
    })
    .sort((a, b) => b.survival - a.survival);
  return (
    <div className="scrolltable">
      <table>
        <thead>
          <tr>
            {["Controller", "Survived", "Food", "p50", "p95", "API cost"].map(
              (x) => (
                <th key={x}>
                  {x === "Food" &&
                  data.meta.config.scene === "Remember the cheese"
                    ? "Recall"
                    : x}
                </th>
              ),
            )}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.name}>
              <td>
                <details>
                  <summary>
                    {controls.includes(r.name) || r.name.startsWith("Luna · ")
                      ? r.name
                      : "Jev · " + r.name}
                  </summary>
                  {data.meta.controllers?.[r.name]?.model}
                  <p>
                    {Object.entries(r.choices)
                      .map(([k, v]) => k + " × " + v)
                      .join(" · ")}
                  </p>
                  {Object.keys(r.means).length > 0 && (
                    <p>
                      Mean probabilities
                      <br />
                      {Object.entries(r.means)
                        .sort((a, b) => b[1] - a[1])
                        .map(([k, v]) => (
                          <span key={k}>
                            {k} {Math.round(v * 100)}%<br />
                          </span>
                        ))}
                    </p>
                  )}
                </details>
              </td>
              <td>
                {r.alive}/{r.n}{" "}
                {r.n > 0 && <b> · {Math.round(r.survival * 100)}%</b>}
                <progress value={r.survival} max={1} />
              </td>
              <td>
                {data.meta.config.scene === "Remember the cheese"
                  ? r.recall
                  : r.food}
              </td>
              <td>{r.p50}</td>
              <td>{r.p95}</td>
              <td>{r.cost}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Lab({ ws, icon }: { ws: WebSocket; icon: ReactNode }) {
  const [setup, init] = useState<Setup>(),
    [cfg, config] = useState(initial),
    [history, list] = useState<Meta[]>([]),
    [data, set] = useState<Result>(),
    [other, compare] = useState<Result>(),
    [busy, run] = useState(false),
    [error, warn] = useState(""),
    [index, select] = useState(0),
    [movie, show] = useState<{ frames: Item[][]; seed: number }>(),
    [watch, watching] = useState(false);
  const id = useRef(""),
    auto = useRef(true),
    watchRef = useRef(false);
  const send = (obj: unknown) => {
    if (ws.readyState === 1) ws.send(JSON.stringify(obj));
  };
  function open(uid: string) {
    id.current = uid;
    select(0);
    show(undefined);
    send({ id: uid });
  }
  useEffect(() => {
    ws.onmessage = (e) => {
      const m = JSON.parse(e.data);
      if (m.scenes) {
        init(m);
        config({ ...initial, prompts: m.prompts });
      }
      if (m.history) {
        list(m.history);
        const requested = new URLSearchParams(location.search).get("run");
        if (auto.current && m.history.length)
          open(
            m.history.find((item: Meta) => item.id === requested)?.id ??
              m.history[0].id,
          );
        auto.current = false;
      }
      if (m.meta) {
        id.current = m.meta.id;
        set({ meta: m.meta, status: "Running", rows: [] });
        select(0);
        show(undefined);
      }
      if (m.row) {
        set((old) => old && { ...old, rows: [...old.rows, m.row] });
        if (watchRef.current && !m.row.error)
          send({ id: id.current, replay: m.row.seed, latest: true });
      }
      if (m.frames) {
        show(m);
        select(m.index);
      }
      if (m.done) {
        run(false);
        open(id.current);
      }
      if (m.error) {
        warn(m.error);
        run(false);
      }
      if (m.result) {
        if (m.result.meta.id === id.current) set(m.result);
        else compare(m.result);
      }
    };
    ws.onclose = () => {
      run(false);
      warn("Connection closed. Refresh to reload saved runs.");
    };
  }, []);
  if (!setup) return <p>{error || "Opening the lab…"}</p>;
  const paid =
      cfg.policies.filter((p) => !controls.includes(p)).length * cfg.repeats,
    total = cfg.policies.length * cfg.repeats;
  const edit = (fields: Partial<Config>) => config({ ...cfg, ...fields });
  const current = data?.rows[index];
  const selected = cfg.policies.flatMap((p) =>
    setup.controllers[p] ? [setup.controllers[p]] : [],
  );
  const jevCalls =
    selected.filter((p) => p.model === setup.model).length * cfg.repeats;
  const lunaCalls = paid - jevCalls;
  const minimum = Math.max(0, ...selected.map((p) => p.reserve));
  const missing =
    (jevCalls > 0 && !setup.configured) || (lunaCalls > 0 && !setup.openai);
  const breakdown = [
    jevCalls && "TypeSafe (Jev) × " + jevCalls,
    lunaCalls && "OpenAI (GPT-6 Luna) × " + lunaCalls,
  ]
    .filter(Boolean)
    .join(", ");
  function start() {
    if (
      paid &&
      !window.confirm(
        "Send selected prompts and mouse observations for up to " +
          breakdown +
          " calls? Shared budget $" +
          cfg.budget +
          ". In-flight calls may still be billed after stopping.",
      )
    )
      return;
    warn("");
    run(true);
    compare(undefined);
    send({ run: cfg, confirm: paid });
  }
  return (
    <>
      <header>
        <div className="brand">{icon}Hungry Mouse</div>
        <div className="tabs">
          <button onClick={() => location.assign("/")} disabled={busy}>
            Meadow
          </button>
          <button className="active">
            <FlaskConical />
            Experiments
          </button>
        </div>
        <div className="offline">
          <i />
          {busy && paid ? "Experiment running" : "Local lab"}
        </div>
      </header>
      <div className="workspace">
        <article>
          <h3>
            <FlaskConical />
            New experiment
          </h3>
          <fieldset disabled={busy}>
            <label>
              Name
              <input
                maxLength={80}
                value={cfg.name}
                onChange={(e) => edit({ name: e.target.value })}
              />
            </label>
            <label>
              Scenario
              <select
                value={cfg.scene}
                onChange={(e) => edit({ scene: e.target.value })}
              >
                {setup.scenes.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
            <div className="pair">
              <label>
                First seed
                <input
                  type="number"
                  min={0}
                  max={999999}
                  value={cfg.seed}
                  onChange={(e) => edit({ seed: +e.target.value })}
                />
              </label>
              <label>
                Repetitions
                <input
                  type="number"
                  min={1}
                  max={100}
                  value={cfg.repeats}
                  onChange={(e) => edit({ repeats: +e.target.value })}
                />
              </label>
            </div>
            <label>
              Timing
              <select
                value={cfg.mode}
                onChange={(e) => edit({ mode: e.target.value })}
              >
                <option>Synchronized</option>
                <option>Real time</option>
              </select>
            </label>
            <p>
              {cfg.mode === "Real time"
                ? "Apply each choice after its measured delay."
                : "Apply each choice immediately, ignoring latency."}{" "}
              One choice per encounter, held for up to five seconds.
              {cfg.scene === "Remember the cheese" &&
                " Recall counts choices to explore east toward remembered food."}
            </p>
            <h4>Controllers</h4>
            {[...controls, ...Object.keys(setup.controllers)].map((name) => (
              <label className="check" key={name}>
                <input
                  type="checkbox"
                  checked={cfg.policies.includes(name)}
                  onChange={(e) =>
                    edit({
                      policies: e.target.checked
                        ? [...cfg.policies, name]
                        : cfg.policies.filter((x) => x !== name),
                    })
                  }
                />
                {setup.controllers[name]?.model === setup.model
                  ? "Jev · " + name
                  : name}
              </label>
            ))}
            <details>
              <summary>Edit shared instructions</summary>
              <p>
                Added to the shared survival prompt. Stored locally. Never
                include secrets.
              </p>
              {Object.keys(setup.prompts).map((k) => (
                <label key={k}>
                  {k}
                  <textarea
                    maxLength={600}
                    rows={3}
                    value={cfg.prompts[k]}
                    placeholder="Base instructions only"
                    onChange={(e) =>
                      edit({ prompts: { ...cfg.prompts, [k]: e.target.value } })
                    }
                  />
                </label>
              ))}
            </details>
            {paid > 0 && (
              <label>
                Budget in USD
                <input
                  type="number"
                  value={cfg.budget}
                  min={minimum}
                  max={0.1}
                  step="any"
                  onChange={(e) => edit({ budget: +e.target.value })}
                />
              </label>
            )}
            <label className="check">
              <input
                type="checkbox"
                checked={watch}
                onChange={(e) => {
                  watching(e.target.checked);
                  watchRef.current = e.target.checked;
                }}
              />
              Watch latest encounter
            </label>
            <p>
              {total} trials · {paid} paid calls ·{" "}
              {usd(
                (jevCalls * 750 * setup.price +
                  lunaCalls *
                    ((750 * setup.lunaRates.input +
                      16 * setup.lunaRates.output) /
                      1000)) /
                  1e6,
              )}{" "}
              estimate
              {paid > 0 && (
                <>
                  <br />
                  {breakdown}
                  <br />
                  Assumes 750 input tokens per call and 16 output tokens for
                  Luna. Minimum budget ${minimum.toFixed(6)}. Runs may stop
                  early to reserve the next call.
                </>
              )}
            </p>
            {lunaCalls > 0 && !setup.openai && (
              <p>Set OPENAI_API_KEY in .env to enable Luna.</p>
            )}
            {jevCalls > 0 && !setup.configured && (
              <p>Set TYPESAFE_API_KEY in .env to enable Jev.</p>
            )}
            {paid > 100 && <p>Reduce repetitions to stay within 100 calls.</p>}
          </fieldset>
          {error && <p role="alert">{error}</p>}
          {busy ? (
            <button className="gold" onClick={() => send({ stop: true })}>
              Stop experiment
            </button>
          ) : (
            <button
              className="primary"
              disabled={
                !cfg.name.trim() ||
                total < 1 ||
                paid > 100 ||
                missing ||
                cfg.repeats > 100 ||
                (paid > 0 && cfg.budget < minimum) ||
                cfg.budget > 0.1
              }
              onClick={start}
            >
              <Play />
              {paid ? "Review paid run" : "Run offline"}
            </button>
          )}
        </article>
        <div className="results">
          <article>
            <h3>
              <History />
              Run history
            </h3>
            <div className="pair">
              <select
                aria-label="Saved experiment"
                disabled={busy}
                value={data?.meta.id ?? ""}
                onChange={(e) => {
                  compare(undefined);
                  open(e.target.value);
                }}
              >
                <option value="" disabled>
                  Saved runs
                </option>
                {history.map((m) => (
                  <option value={m.id} key={m.id}>
                    {m.config.name} · {new Date(m.created).toLocaleString()}
                  </option>
                ))}
              </select>
              <select
                aria-label="Compare with"
                disabled={busy}
                value={other?.meta.id ?? ""}
                onChange={(e) =>
                  e.target.value
                    ? send({ id: e.target.value })
                    : compare(undefined)
                }
              >
                <option value="">Compare with…</option>
                {history
                  .filter((m) => m.id !== data?.meta.id)
                  .map((m) => (
                    <option value={m.id} key={m.id}>
                      {m.config.name} · {new Date(m.created).toLocaleString()}
                    </option>
                  ))}
              </select>
            </div>
          </article>
          {!data ? (
            <article>
              <h3>Try a matched comparison</h3>
              <p>
                Start with Rules and Random. Each controller gets the same
                starting scene for each seed. Your results appear here and stay
                on this computer.
              </p>
            </article>
          ) : (
            <>
              {[data, ...(other ? [other] : [])].map((d) => (
                <article key={d.meta.id}>
                  <h3>
                    <ChartColumn />
                    {d.meta.config.name}
                  </h3>
                  <p>
                    {d.meta.config.scene} · {d.meta.config.mode} · Seed{" "}
                    {d.meta.config.seed} · {d.status}
                  </p>
                  <progress
                    max={d.meta.config.repeats * d.meta.config.policies.length}
                    value={d.rows.length}
                  />
                  <p>
                    {d.rows.length} /{" "}
                    {d.meta.config.repeats * d.meta.config.policies.length}{" "}
                    trials · {d.rows.filter((r) => r.error).length} failures ·{" "}
                    {d.rows.filter((r) => r.selected && !r.applied).length}{" "}
                    unapplied ·{" "}
                    {d.rows.reduce((s, r) => s + (r.input_tokens ?? 0), 0)}{" "}
                    reported input tokens ·{" "}
                    {d.attempts != null &&
                    d.attempts > d.rows.filter((r) => r.ms != null).length
                      ? "Incomplete billing"
                      : totals(d.rows).cost}
                  </p>
                  <Board data={d} />
                  <div className="buttons">
                    <button
                      disabled={busy}
                      onClick={() => config(d.meta.config)}
                    >
                      Reuse setup
                    </button>
                    <button onClick={() => exportRun(d)}>
                      <Download /> JSON
                    </button>
                    <button onClick={() => exportRun(d, true)}>CSV</button>
                  </div>
                </article>
              ))}
              <article>
                <h3>Decision inspector</h3>
                <select
                  value={index}
                  aria-label="Decision"
                  onChange={(e) => {
                    select(+e.target.value);
                    show(undefined);
                  }}
                >
                  {data.rows.map((r, i) => (
                    <option key={i} value={i}>
                      {r.seed} ·{" "}
                      {r.model && !r.policy.startsWith("Luna · ")
                        ? "Jev · "
                        : ""}
                      {r.policy} · {r.selected || r.error} · {r.outcome}
                    </option>
                  ))}
                </select>
                {current && (
                  <>
                    <p>
                      Applied {current.applied ?? "—"} ·{" "}
                      {current.ms == null
                        ? "Local"
                        : Math.round(current.ms) + " ms"}{" "}
                      · Confidence {current.confidence ?? "—"} ·{" "}
                      {current.cost == null
                        ? "Unknown cost"
                        : usd(current.cost)}
                    </p>
                    {!current.error && (
                      <button
                        onClick={() =>
                          send({ id: data.meta.id, replay: index })
                        }
                      >
                        <Play />
                        Replay encounter
                      </button>
                    )}
                    {movie && <Replay {...movie} />}
                    {Object.entries(current.probabilities ?? {})
                      .sort((a, b) => b[1] - a[1])
                      .map(([k, v]) => (
                        <div key={k} className="prob">
                          {k}
                          <progress max={1} value={v} />
                          {Math.round(v * 100)}%
                        </div>
                      ))}
                    <details>
                      <summary>Observation and decision record</summary>
                      {current.ms != null && (
                        <p>
                          {data.meta.base}{" "}
                          {
                            data.meta.config.prompts[
                              data.meta.controllers?.[current.policy]?.prompt ??
                                current.policy
                            ]
                          }
                        </p>
                      )}
                      <pre>{JSON.stringify(current, null, 2)}</pre>
                    </details>
                  </>
                )}
              </article>
            </>
          )}
        </div>
      </div>
    </>
  );
}
