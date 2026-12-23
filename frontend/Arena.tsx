import { Trophy } from "lucide-react";
import { useState } from "react";
import { Game } from "./field";

export function Arena({
  game: g,
  start,
}: {
  game: Game;
  start: (mode: string, prompt: string, swap: boolean) => void;
}) {
  const [prompt, choose] = useState("Survival"),
    [swap, rotate] = useState(false);
  const t = g.trial;
  if (!t)
    return (
      <article className="arena">
        <details style={{ margin: 0, padding: 0, border: 0 }}>
          <summary>Competition arena</summary>
          <p>
            Two test mice, nine Rules and nine Random. Everyone decides every
            two seconds. Swap starting slots for the next race.
          </p>
          <label>
            Shared prompt{" "}
            <select value={prompt} onChange={(e) => choose(e.target.value)}>
              {["Default", "Physics", "Survival", "Risk"].map((p) => (
                <option key={p}>{p}</option>
              ))}
            </select>
          </label>
          <p>
            <label>
              <input
                type="checkbox"
                checked={swap}
                onChange={(e) => rotate(e.target.checked)}
              />{" "}
              Swap test starts
            </label>
          </p>
          <button onClick={() => start("arena-demo", prompt, swap)}>
            Rehearse with rules
          </button>
          <p>
            Live · Jev 1.16 vs 1.14 · up to 60 calls total in 60 seconds. One at
            a time. Budget $0.10.
          </p>
          <button
            className="gold"
            disabled={!g.configured || g.used}
            onClick={() => {
              if (
                window.confirm(
                  "Authorize up to 60 paid TypeSafe calls across both Jev versions, sending mouse observations and the selected preset? Budget $0.10. Stop ends the match.",
                )
              )
                start("arena-paid", prompt, swap);
            }}
          >
            Review live match
          </button>
        </details>
      </article>
    );
  const teams = Object.entries(g.stats)
    .map(([name, s]) => {
      const slots = g.items.filter(
        (x) => x.kind === "mouse" && x.policy === name,
      );
      return {
        name,
        alive: slots.filter((x) => !x.born).length,
        n: slots.length,
        food: s.food,
        deaths: s.hunger + s.capture,
      };
    })
    .filter((x) => x.n)
    .sort(
      (a, b) => b.alive / b.n - a.alive / a.n || b.food / b.n - a.food / a.n,
    );
  return (
    <article>
      <h3>
        <Trophy />
        Arena standings
      </h3>
      <p>Original survivors · cheese per slot</p>
      {teams.map((x) => (
        <div key={x.name} className="sight">
          <b>
            {x.name.startsWith("jev") ? (
              <>
                <i
                  style={{
                    background: x.name.includes("1.16") ? "#67ddea" : "#ff986e",
                  }}
                />{" "}
                {t.live
                  ? x.name.slice(4)
                  : x.name.includes("1.16")
                    ? "Demo A"
                    : "Demo B"}
              </>
            ) : (
              x.name
            )}
          </b>
          <span>
            {x.alive}/{x.n} · {(x.food / x.n).toFixed(1)}
          </span>
        </div>
      ))}
    </article>
  );
}
