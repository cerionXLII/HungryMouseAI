export type Item = {
  id: number;
  kind: string;
  x: number;
  y: number;
  a: number;
  speed: number;
  policy: string;
  safe: boolean;
  chasing: boolean;
  cohort: string;
  born: number;
};
export type Game = {
  trial: import("./Trial").Summary | null;
  configured: boolean;
  used: boolean;
  model: string;
  price: number;
  tick_ms: number;
  seed: number;
  tick: number;
  paused: boolean;
  human: boolean;
  challenge: boolean;
  items: Item[];
  mouse: Item & {
    name: string;
    hunger: number;
    energy: number;
    last: string;
    recent: string[];
    target: Item | null;
  };
  obs: {
    heading: string;
    visible: { kind: string; id: number; bearing: string; meters: number }[];
    actions: string[];
    memory: { id: number; age: number; kind: string }[];
  };
  stats: Record<
    string,
    { food: number; hunger: number; capture: number; seconds: number }
  >;
  news: string[];
};
export const camera = { x: 48, y: 48, zoom: 1, follow: false, scale: 1 };
let meadow: HTMLCanvasElement | undefined,
  meadowSeed = -1;
export function paint(
  canvas: HTMLCanvasElement,
  g: Pick<Game, "tick" | "items" | "seed" | "human" | "challenge"> & {
    mouse: Item & { target?: Item | null };
  },
  cam = camera,
) {
  let c = canvas.getContext("2d")!;
  const w = canvas.clientWidth,
    h = canvas.clientHeight,
    dpr = Math.min(devicePixelRatio, 2);
  if (
    canvas.width !== Math.round(w * dpr) ||
    canvas.height !== Math.round(h * dpr)
  ) {
    canvas.width = w * dpr;
    canvas.height = h * dpr;
  }
  const p = g.mouse,
    t = g.tick / 30;
  if (cam.follow || g.human) {
    cam.x = p.x;
    cam.y = p.y;
  }
  const s = (cam.scale = g.human
    ? Math.min(w, h) / 19
    : (Math.max(w, h) / 94) * cam.zoom);
  c.setTransform(dpr, 0, 0, dpr, 0, 0);
  c.fillStyle = "#729451";
  c.fillRect(0, 0, w, h);
  c.translate(w / 2, h / 2);
  c.scale(s, s);
  c.translate(-cam.x, -cam.y);
  c.lineJoin = c.lineCap = "round";
  const dark = "#513e35";
  function fill(color: string, stroke = "", lw = 0.16) {
    c.fillStyle = color;
    c.fill();
    if (stroke) {
      c.lineWidth = lw;
      c.strokeStyle = stroke;
      c.stroke();
    }
  }
  function oval(
    x: number,
    y: number,
    r: number,
    b: number,
    color: string,
    stroke = "",
    a = 0,
  ) {
    c.beginPath();
    c.ellipse(x, y, r, b, a, 0, 7);
    fill(color, stroke);
  }
  function line(color: string, lw: number, ...v: number[]) {
    c.beginPath();
    c.moveTo(v[0], v[1]);
    for (let i = 2; i < v.length; i += 2) c.lineTo(v[i], v[i + 1]);
    c.lineWidth = lw;
    c.strokeStyle = color;
    c.stroke();
  }
  function poly(col: string, edge: string, ...v: number[]) {
    c.beginPath();
    for (let i = 0; i < v.length; i += 2) c.lineTo(v[i], v[i + 1]);
    c.closePath();
    fill(col, edge);
  }
  const viewport = c;
  if (!meadow || meadowSeed !== g.seed) {
    meadowSeed = g.seed;
    meadow = document.createElement("canvas");
    meadow.width = meadow.height = 2400;
    c = meadow.getContext("2d")!;
    c.scale(24, 24);
    c.lineCap = "round";
    let seed = g.seed + 17;
    const r = () =>
      (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
    c.save();
    c.beginPath();
    c.rect(0, 0, 100, 100);
    c.clip();
    c.fillStyle = "#b4d979";
    c.fillRect(0, 0, 100, 100);
    for (let i = 0; i < 200; i++)
      oval(
        r() * 100,
        r() * 100,
        r() * 8 + 1,
        r() * 4 + 1,
        i % 2 ? "#daec882f" : "#74b95f20",
      );
    for (let i = 0; i < 1850; i++) {
      let x = r() * 100,
        y = r() * 100,
        k = r(),
        col = k < 0.5 ? "#90bf60" : "#d2e98a";
      if (k < 0.22) {
        line("#86b657", 0.14, x - 0.27, y - 0.28, x, y, x + 0.22, y - 0.4);
        line("#95c35e", 0.12, x, y, x - 0.06, y - 0.45);
      } else oval(x, y, 0.07 + r() * 0.16, 0.085, col);
      if (i % 18 === 0) {
        for (let j = 0; j < 3; j++) {
          let a = x + r() * 1.7,
            b = y + r() * 1.4;
          oval(a, b + 0.17, 0.26, 0.12, "#80ae4e");
          for (let z = 0; z < 5; z++)
            oval(
              a + 0.16 * Math.cos(z * 1.257),
              b + 0.16 * Math.sin(z * 1.257),
              0.134,
              0.134,
              i % 4 ? "#fffce0" : "#ffb08a",
            );
          oval(a, b, 0.12, 0.12, "#ffb938");
        }
      }
    }
    for (let i = 0; i < 220; i++) {
      let x = r() * 100,
        y = r() * 2;
      if (i % 2) y = 100 - y;
      if (i % 4 < 2) [x, y] = [y, x];
      oval(x, y + 1, 2.4, 1.9, "#578849");
      oval(x, y, 2.3, 1.9, "#70a64d");
      oval(x - 0.4, y - 0.6, 1.65, 1, "#91bf55");
    }
    c.restore();
  }
  c = viewport;
  c.drawImage(meadow, 0, 0, 100, 100);
  if (!g.human) {
    oval(p.x, p.y, 8, 8, "#fffde022");
    c.setLineDash([0.52, 0.46]);
    c.strokeStyle = "#ffffeac9";
    c.lineWidth = 0.14;
    c.stroke();
    if (p.target) line("#fffbe5", 0.19, p.x, p.y, p.target.x, p.target.y);
    c.setLineDash([]);
  }
  const order = ["burrow", "rock", "cheese", "cat", "mouse"];
  for (const q of [...g.items].sort(
    (a, b) => order.indexOf(a.kind) - order.indexOf(b.kind),
  )) {
    const selected = q.id === p.id,
      cat = q.kind === "cat";
    c.save();
    c.translate(q.x, q.y);
    if (g.human || g.challenge) c.scale(0.58, 0.58);
    if (selected) {
      oval(0, 0, 2.25, 2.25, "#fff7b955", "#fffef0");
      poly("#fffcec", dark, -0.55, -3.35, 0.55, -3.35, 0, -2.62);
    }
    oval(0, 0.64, cat ? 2.45 : 1.55, cat ? 0.92 : 0.67, "#52713252");
    if (q.kind === "rock") {
      poly(
        "#92948a",
        "#636c56",
        -1.94,
        0.45,
        -1.62,
        -0.82,
        -0.58,
        -1.68,
        0.78,
        -1.47,
        1.72,
        -0.55,
        1.92,
        0.76,
        0.93,
        1.32,
        -1,
        1.21,
      );
      poly(
        "#c4c5ae",
        "",
        -1.58,
        -0.8,
        -0.52,
        -1.59,
        0.77,
        -1.38,
        1.5,
        -0.6,
        0.5,
        -0.21,
        -0.85,
        -0.13,
      );
      poly(
        "#777f74",
        "",
        0.5,
        -0.21,
        1.57,
        -0.52,
        1.81,
        0.68,
        0.94,
        1.22,
        -0.1,
        1.16,
      );
      oval(-1.5, 1, 0.6, 0.39, "#b4b5a2", "#707768");
    } else if (q.kind === "burrow") {
      oval(0, 0, 1.96, 1.36, "#aa7440", "#775934");
      oval(0, 0.18, 1.52, 0.92, "#412f29", dark);
      oval(0, 0.36, 1.26, 0.62, "#241f22");
      for (let j = 0; j < 7; j++)
        oval(
          1.7 * Math.cos(j * 0.52),
          -1.13 * Math.sin(j * 0.52),
          0.45,
          0.31,
          "#d29d57",
        );
    } else if (q.kind === "cheese") {
      poly(
        "#fbae23",
        "#90551e",
        -1.25,
        0,
        0.49,
        -1.18,
        1.17,
        -0.41,
        1.17,
        0.72,
        -1.25,
        0.78,
      );
      poly("#ffe968", "#a96821", -1.25, 0, 0.49, -1.18, 1.17, -0.41);
      oval(0.56, 0.27, 0.25, 0.23, "#d57e20");
      oval(-0.64, 0.42, 0.13, 0.14, "#dc8520");
      oval(0.23, -0.64, 0.22, 0.11, "#e89d26");
    } else {
      let bob = Math.sin(t * 13 + q.id) * (q.speed ? 0.14 : 0);
      c.scale(Math.cos(q.a) < 0 ? -1 : 1, 1);
      c.rotate(Math.sin(q.a) * 0.48);
      if (cat) {
        line(dark, 0.68, -1, 0.3, -2.4, 0.15, -3, -0.89, -2.8, -1.64 + bob);
        line("#ee873b", 0.4, -1, 0.3, -2.4, 0.15, -3, -0.89, -2.8, -1.64 + bob);
        for (let x of [-1, 1]) oval(x + bob, 0.98, 0.58, 0.39, "#fff0c8", dark);
        oval(-0.45, bob, 1.77, 1.29, "#f28a39", dark);
        for (let x of [-1.4, -0.79])
          line("#b55429", 0.24, x, -0.92 + bob, x + 0.26, -0.39 + bob);
        c.translate(1, bob - 0.28);
        poly(
          "#ff9f4d",
          dark,
          -1.35,
          -0.3,
          -1.39,
          -1.98,
          -0.38,
          -1.22,
          0.46,
          -1.22,
          1.4,
          -1.96,
          1.4,
          -0.25,
        );
        oval(0, 0, 1.55, 1.29, "#ffa14d", dark);
        for (let x of [-0.5, 0, 0.5])
          line("#bc5726", 0.21, x, -1.12, x * 0.8, -0.69);
        for (let x of [-0.65, 0.65]) {
          oval(x, 0, 0.17, 0.23, "#332429");
          oval(x * 0.56, 0.56, 0.58, 0.42, "#fff2cf");
        }
        oval(0.1, 0.36, 0.19, 0.14, dark);
        if (q.chasing) {
          c.scale(Math.cos(q.a) < 0 ? -1 : 1, 1);
          c.font = "900 2px Nunito";
          c.fillStyle = "#bc3922";
          c.fillText("!", 0, -2.3);
        }
      } else {
        if (q.safe) c.globalAlpha = 0.6;
        let fur =
            q.policy === "Rules"
              ? "#fbf2da"
              : q.policy === "Random"
                ? "#958aa6"
                : q.policy === "jev-1.14.0" || q.policy === "Demo B"
                  ? "#ff986e"
                  : "#67ddea",
          ear = "#fb9992";
        c.beginPath();
        c.moveTo(-0.7, 0);
        c.bezierCurveTo(-2.2, -0.68, -2.09, 1 + bob, -2.87, 0.39 + bob);
        c.strokeStyle = "#ad625b";
        c.lineWidth = 0.17;
        c.stroke();
        oval(-0.4 + bob, 0.73, 0.43, 0.22, ear, dark);
        oval(0.8 - bob, 0.69, 0.36, 0.2, ear, dark);
        c.translate(0, bob);
        oval(-0.25, 0, 1.23, 0.84, fur, dark);
        oval(0.97, -0.72, 0.53, 0.58, ear, dark);
        oval(0.67, -0.05, 0.99, 0.8, fur, dark);
        oval(0.05, -0.77, 0.67, 0.67, fur, dark);
        oval(0.05, -0.77, 0.46, 0.46, ear);
        oval(1, -0.19, 0.166, 0.206, "#2f2226");
        oval(1.63, 0.02, 0.17, 0.14, "#563634");
        oval(0.72, 0.22, 0.22, 0.12, "#f39b93");
      }
    }
    c.restore();
  }
  if (g.human) {
    c.beginPath();
    c.rect(0, 0, 100, 100);
    c.arc(p.x, p.y, 8, 0, Math.PI * 2, true);
    c.fillStyle = "#243a32df";
    c.fill("evenodd");
  }
}
