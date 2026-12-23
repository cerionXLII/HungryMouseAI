import { useState } from "react";
import { FlaskConical } from "lucide-react";
import type { Game } from "./field";

type Result = {
  number: number;
  mouse: number;
  status: string;
  ms?: number;
  selected?: string;
  applied?: string;
  reason?: string;
  error?: string;
  confidence?: number;
  probabilities?: Record<string, number>;
  observation: unknown;
  payload?: unknown;
  input_tokens?: number;
  output_tokens?: number;
  cached_tokens?: number;
  cost_nano?: number;
  rate: number;
};
export type Summary = {
  arena?: { prompt: string; swap: boolean };
  controls: {
    policy: string;
    first: string;
    outcome: string;
    ticks: number;
    food: number;
  }[];
  first?: string;
  ticks: number;
  food: number;
  live: boolean;
  elapsed: number;
  reason?: string;
  requests: number;
  applied: number;
  failures: number;
  skipped: number;
  stale: number;
  rate: number;
  p50: number | null;
  p95: number | null;
  unknown: number;
  spent: number;
  available: number;
  last?: Result;
};
const ms = (n?: number | null) => (n == null ? "—" : Math.round(n) + " ms");
export const usd = (v: number) => "$" + v.toFixed(7);
export function Trial({
  game: g,
  start,
  reset,
}: {
  game: Game;
  start: (mode: string) => void;
  reset: () => void;
}) {
  const [confirm, arm] = useState(false);
  const t = g.trial,
    r = t?.last;
  return (
    <article className="lab">
      <h3>
        <FlaskConical />
        {!t
          ? "Decision lab"
          : t.arena
            ? t.live
              ? "Live arena"
              : "Arena rehearsal"
            : t.live
              ? "Jev trial"
              : "Rules rehearsal"}
      </h3>
      {!t ? (
        <>
          <p>
            {g.challenge
              ? "One choice per mouse. Compare with Rules and Random from the same start. Stop at cover, capture or 5 simulated seconds."
              : "Restart this seed with one test mouse and 19 offline controls. Up to 60 calls in 60 seconds."}
          </p>
          <button
            className="primary"
            onClick={() => {
              arm(false);
              start("demo");
            }}
          >
            Rehearse for free
          </button>
          <details>
            <summary>Live trial · {g.model}</summary>
            <p>
              Send local mouse observations to TypeSafe. No retries. $
              {g.price.toFixed(3)} per million input tokens, output free. At 400
              tokens per request, {g.challenge ? "one request" : "60 requests"}{" "}
              would cost {usd(((g.challenge ? 1 : 60) * 400 * g.price) / 1e6)}.
              Conservative ceiling {g.challenge ? "$0.001377" : "$0.082576"}
              at list rate. Budget $0.10.
            </p>
            {g.used ? (
              <p>Live trial used. Restart the server to enable another.</p>
            ) : !g.configured ? (
              <p>
                Set TYPESAFE_API_KEY in the backend .env and restart. Never
                paste a key into the browser.
              </p>
            ) : confirm ? (
              <>
                <p>
                  Start one paid trial? Pausing ends the run. Outstanding calls
                  may still be billed.
                </p>
                <button
                  className="gold"
                  onClick={() => {
                    arm(false);
                    start("confirm-paid");
                  }}
                >
                  Confirm paid trial
                </button>{" "}
                <button onClick={() => arm(false)}>Cancel</button>
              </>
            ) : (
              <button onClick={() => arm(true)}>Review paid trial</button>
            )}
          </details>
        </>
      ) : (
        <>
          <p>
            {t.arena
              ? t.live
                ? "Two Jev versions · " + t.arena.prompt
                : "Two delayed rules · no API"
              : t.live
                ? g.model
                : "Local rules · 150 ms delay · no API"}
            <br />
            {t.reason || "Running"} ·{" "}
            {g.challenge
              ? (t.ticks / 30).toFixed(2) + " / 5 s"
              : Math.floor(t.elapsed) + " / 60 s"}{" "}
            · {t.requests} / {g.challenge ? "1 call" : "60 calls"}
          </p>
          <progress
            max={g.challenge ? 150 : 60}
            value={g.challenge ? t.ticks : t.elapsed}
          />
          {g.challenge && t.reason && (
            <>
              <h4>First move · outcome</h4>
              {[
                {
                  policy: t.live ? "Jev" : "Rehearsal",
                  first: t.first ?? "—",
                  outcome: t.reason,
                  ticks: t.ticks,
                  food: t.food,
                },
                ...t.controls,
              ].map((row) => (
                <p key={row.policy}>
                  <b>
                    {row.policy} · {row.first}
                  </b>
                  <br />
                  {row.outcome} · {(row.ticks / 30).toFixed(2)} s · {row.food}{" "}
                  cheese
                </p>
              ))}
              <small>Separate runs · immediate offline controls</small>
            </>
          )}
          <div className="sight">
            Applied / s{" "}
            <b>
              {t.applied} · {t.rate.toFixed(2)}/s
            </b>
          </div>
          <div className="sight">
            p50 / p95{" "}
            <b>
              {ms(t.p50)} / {ms(t.p95)}
            </b>
          </div>
          <p>
            Applied calls only · {t.stale} stale · {t.skipped} skipped ·{" "}
            {t.failures} failed
            <br />
            Physics step {g.tick_ms.toFixed(2)} ms
          </p>
          <p>
            {t.live ? "Calculated subtotal" : "API cost"} · {usd(t.spent)}
            {t.live && (
              <>
                <br />
                {t.unknown} unknown · {usd(t.available)} available after
                reservations
              </>
            )}
          </p>
          {r && (
            <details>
              <summary>
                Call {r.number} · Mouse #{r.mouse} · {ms(r.ms)}
              </summary>
              <p>
                Selected {r.selected ?? "—"} · Applied {r.applied ?? "—"}
                <br />
                {r.error || r.reason || r.status}
              </p>
              <p>
                Confidence{" "}
                {r.confidence == null
                  ? "unavailable"
                  : (100 * r.confidence).toFixed(1) + "%"}
              </p>
              {r.probabilities ? (
                Object.entries(r.probabilities).map(([k, v]) => (
                  <div key={k} className="sight">
                    {k}
                    <b>{(100 * v).toFixed(1)}%</b>
                  </div>
                ))
              ) : (
                <p>Probabilities unavailable</p>
              )}
              <p>
                Input {r.input_tokens ?? "—"} · Output {r.output_tokens ?? "—"}{" "}
                · Cached {r.cached_tokens ?? "—"}
                <br />
                Cost {r.cost_nano == null ? "unknown" : usd(r.cost_nano / 1e9)}
              </p>
              <details>
                <summary>Exact request</summary>
                <pre>{JSON.stringify(r.payload ?? r.observation, null, 2)}</pre>
              </details>
            </details>
          )}
          {t.reason && (
            <button onClick={reset}>
              {g.challenge ? "Reset scenario" : "Return to meadow"}
            </button>
          )}
        </>
      )}
    </article>
  );
}
