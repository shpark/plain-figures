// plainfig.js must give the same text as plainfig.py. Run: node tests/same.mjs     (needs node 18 and python3)
// Every figure is a list of calls, [method, arguments, options]. Both languages draw the same list.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { Fig, Seq, Wave, figure, n, render, rich, sequence, tip, waveform } from "../skills/plain-figures/scripts/plainfig.js";

const PYTHON = `
import inspect, json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import plainfig as p
def tuples(v):
    return tuple(tuples(k) for k in v) if isinstance(v, list) else v
def draw(calls):
    def run(t):
        for method, args, options in calls:
            getattr(t, method)(*[tuples(a) for a in args], **options)
    return run
job = json.load(sys.stdin)
methods = {c.__name__: [k for k, v in vars(c).items() if inspect.isroutine(v) and k[0] != "_"] for c in (p.Wave, p.Fig, p.Seq)}
json.dump({
    "methods": methods,
    "figures": [p.render((*f["head"], draw(f["calls"]), f["wave"] if isinstance(f["wave"], dict) else tuples(f["wave"][:1]) + ({k: tuples(v) for k, v in f["wave"][1].items()},) if f["wave"] else None)) for f in job["figures"]],
    "rich": [p.rich(s) for s in job["rich"]],
    "tip": [p.tip(*v) for v in job["tip"]],
    "n": [p.n(v) for v in job["n"]],
    "x": [p.Wave("x", "", "", tuples(s)).x(t) for s, t in job["x"]],
}, sys.stdout)
`;

const head = name => [name, `Title <${name}> & "more"`, "It's a description.", "Caption with <, & and 'quotes'."];
const fig = (name, ...calls) => ({ head: head(name), wave: null, calls: calls.map(([m, a, o = {}]) => [m, a, o]) });
const wave = (name, scale, options, ...calls) => ({ ...fig(name, ...calls), wave: [scale, options] });

const seq = (name, who, options, ...calls) => ({ ...fig(name, ...calls), wave: { who, ...options } });

const figures = [
  wave("lanes", [[0, 0], [10, 100], [1000, 620]], { unit: "µs", ticks: [0, 10, 500, 1000] },
    ["lane", ["ISR", [[1, 3, "run", ""], [600, 900, "run", "copy"]]]], ["lane", ["task", [[3, 10.5, "wait", "ready"], [10.5, 700, "run", "work {t_1}"]]]], ["lane", ["idle", []]],
    ["message", ["ISR", 3, "task", 10.5, "wake"]], ["message", ["idle", 700, "ISR", 800, "irq"], { side: "left" }], ["message", ["task", 700, "idle", 700]],
    ["message", ["idle", 200, "task", 200]], ["message", ["task", 5, "idle", 6, "start"]], ["event", ["idle", 300, "tick"]], ["event", ["idle", 333.3]], ["shorten", [250]]),
  wave("gap", [[0, 0], [100, 620]], {}, ["bus", ["B", [[10, 30, "stable", "a"], [40, 60, "stable", "b"], [60, 80, "stable", "c"], [85, 95, "changing", ""]]]]),
  fig("registers", ["fields", [0, 40, 700, [[20, "tag"], [1, "V", "bar"], [11, "offset"]]]], ["fields", [0, 120, 333, [[3, "a"], [4, "b"]], 20]],
    ["memory", [120, 160, 140.5, [[40, "code", "0x0"], [30.25, "free", "0x1000", "bar"]], "0x2000"]], ["memory", [320, 160, 80, [[40, "x", ""]]]],
    ["span", [0, 200, 300, "wide"]], ["span", [210, 230, 300, "s"]], ["rim", [0, 0, 30]], ["rim", [0, 0, 30, 10]]),
  seq("sequence", ["App", "Driver {n_1}", "Device"], { gap: 200.5 },
    ["start", ["Driver {n_1}"]], ["send", ["App", "Driver {n_1}", "read()"]], ["group", ["repeat"]], ["send", ["Driver {n_1}", "Device", "poll"]], ["group", ["if ready"]], ["send", ["Device", "Driver {n_1}", "yes"], { reply: true }],
    ["other", ["else"]], ["send", ["Device", "App", "no", true]], ["end", []], ["end", []], ["later", ["10 ms later"]], ["own", ["Driver {n_1}", "check"]], ["own", ["App", "go on"]], ["note", ["Device", "sleeps"]],
    ["send", ["Driver {n_1}", "App", "data"], { reply: true }], ["stop", ["Driver {n_1}"]], ["start", ["App"]], ["stop", ["App"]]),
  seq("alone", ["One"], {}, ["own", ["One", "think"]]),
  wave("bits", [[0, 0], [40, 620]], { unit: "ns", ticks: [0, 5, 12.5, [30, "{t_30}"]] },
    ["bit", ["CS", 0, [5, 10]]], ["bit", ["{V_IN}", 1, [7.3, 21.9, 33]], { cls: "wave second" }], ["bit", ["quiet", 1, []]],
    ["guide", [5]], ["guide", [21.9], { cls: "axis" }], ["band", ["CS", 3, 5, "window"]], ["band", ["quiet", 11, 17.77, "shade"]],
    ["span", [5, 10, "5 ns"]], ["strip", []], ["span", [5, 6, "right"], { side: "right" }], ["strip", [30]],
    ["span", [12.3, 13, "left"], { side: "left", cls: "axis" }], ["strip", [], { h: 20 }],
    ["note", [20, "a note"]], ["note", [3, "small note", "start"], { cls: "small" }], ["note", [3, "last", "end", "num"]]),
  wave("bus", [[0, 0], [3000, 200], [250000, 610]], { ticks: [0, 1500, 125000, 250000], width: 740, axis: "clock time" },
    ["bus", ["DQ", [[0, 700, "changing", ""], [700, 1400, "stable", "A"], [1400, 2100, "stable", "B"], [2100, 3000, "unknown", "?"], [3000, 250000, "stable", "C & D"]]]],
    ["bus", ["ALL", [[0, 1000, "stable", ""], [1000, 250000, "changing", "busy"]]]]),
  wave("no-ticks", [[-5, 0], [5, 333.3]], {}, ["bit", ["A", 0, [0]]], ["line", [10, 20, 30, 40.5, "axis"]], ["text", [10.5, 20, "x"]], ["text", [10, 20, "x", "end"], { cls: "num" }]),
  wave("tick-labels", [[-1234567.5, 0], [0, 200], [1, 600]], { ticks: [-1234567.5, -1000, 0.00005, 0.25, 1] }, ["bit", ["A", 0, []]]),
  wave("half-pixels", [[0, 0], [7, 600]], { ticks: [] },
    ["bit", ["A", 0, [1]]], ["strip", [2.5]], ["bus", ["B", [[0, 3, "stable", "x"], [3, 7, "changing", "y"]]]], ["guide", [3]], ["band", ["B", 1, 2, "shade"]],
    ["strip", [3]], ["span", [1, 3, "s"]], ["strip", [.5]], ["note", [2, "tie"]]),
  wave("tie-down", [[0, 0], [7, 600]], {}, ["bit", ["A", 0, []]], ["strip", [2.5]]),
  wave("tie-up", [[0, 0], [7, 600]], {}, ["bit", ["A", 0, []]], ["strip", [1.5]]),
  fig("shapes",
    ["line", [[0, 0], [100, 0], [100, 50.25]]], ["line", [[10, 10], [47.3, 91.7]], { arrow: "end" }], ["line", [[200, 10], [220, 60], [280, 20]], { arrow: "both", cls: "wave third" }],
    ["line", [[300, 80], [260, 80]], { arrow: "both" }], ["path", ["M 20 100 L 60 100 H 90 V 120.5 C 95 130 110 -12.5 120 100 A 10 10 0 0 1 140 100 Z"]], ["path", ["M -0.04 3 L 5 5", "axis"]],
    ["bend", [[96, 160], [130, 130], [170, 130], [204.4, 160]]], ["bend", [[96, 180], [130, 210], [170, 210], [204, 180]], { arrow: false }],
    ["rect", [10, 220, 50.55, 20.25]], ["rect", [80, 220, 50, 20, "shade"], { rx: 4 }], ["rect", [80, 250, 50, 20], { rx: 2.5, cls: "blank" }],
    ["circle", [30, 280, 10]], ["circle", [60.75, 280.25, 10.05, "changing"]], ["dot", [90, 280]], ["dot", [110, 280, 4]], ["dot", [130, 280], { r: 4 }]),
  fig("words",
    ["text", [100, 20, "{V_DD} = 1.2 V"]], ["text", [100, 40, "{a_b}{c_d} < {e_f}", "end"]], ["text", [-20.05, 60, "small", "start", "small"]], ["text", [10, 160, "turned Ω 😀"], { turn: true }],
    ["box", [40, 100, 140, 60, "Block", "one line", "two"], { name: true }], ["box", [200, 100, 80, 41, "plain"], { cls: "shade" }], ["box", [300, 100, 50, 30]],
    ["state", [60, 220, "IDLE"]], ["state", [160, 220, "BUSY", "ready = 0", "n = {n_max}"], { r: 45 }]),
  fig("plot",
    ["axes", [60, 420, 300, 40, [[60, "0"], [180, "1"], [420, "3"]], [[300, "0"], [170.5, "1,000"], [40, "2,000"]], "Clock frequency (GHz)", "Power (mW)"]],
    ["smooth", [[[60, 300], [120, 250.3], [180, 251], [300, 251], [420, 47.7]]]], ["smooth", [[[60, 100], [420, 200]]], { cls: "wave second" }],
    ["lab", [200, 100, "label"]], ["lab", [200, 130, "right", "end"]]),
  fig("bare-axes", ["axes", [0, 200, 100, 0], { xl: "x", yl: "y" }]),
  fig("one-grid", ["axes", [0, 200, 100, 0], { xt: [[0, "0"], [100, "1"]], yt: [[50, "5"]], grid: "y" }], ["axes", [0, 200, 220, 120], { xt: [[100, "1"]], yt: [[150, "5"]], grid: "x", yl: "{I_D} (mA)" }]),
  fig("signals", ["time_axis", [100, 400, 30, [[100, "0"], [250, "{T_1}"]], "time (ns)"]], ["steps", [100, 80, [[150, 50], [250.25, 80]], 400]], ["steps", [100, 120, [], 400], { cls: "wave second" }]),
  fig("symbols", ["resistor", [50, 50]], ["resistor", [100, 50.5, true]], ["resistor", [140, 50], { upright: true }], ["ground", [100, 80]], ["buffer", [160, 50]], ["buffer", [220.5, 50.5], { invert: true }]),
];

// Random numbers (the same ones on every run), with many exact ties such as 0.25 and 0.75.
let seed = 1;
const random = () => (seed = seed * 48271 % 2147483647) / 2147483647;
const number = i => i % 3 ? (random() - .3) * 640 : Math.round((random() - .3) * 5120) / 8;
const numbers = (count, from = 0) => Array.from({ length: count }, (_, i) => number(from + i));
const pairs = from => [numbers(2, from), numbers(2, from), numbers(2, from)];
for (let i = 0; i < 60; i++) {
  const p = pairs(i), small = numbers(3, i).map(v => v / 3);
  figures.push(fig(`random-${i}`, ["line", p, { arrow: "both" }], ["bend", [...p, numbers(2, i)]], ["rect", [...small, 40.25]], ["steps", [0, small[0], [[50.25, small[1]]], 200]],
    ["smooth", [[[0, small[0]], [70.75, small[1]], [150, small[2]], [300, small[0]]]]], ["resistor", small.slice(1)]));
  const t = [10, 100, 200, 300].map(v => v + Math.floor(random() * 80));
  figures.push(wave(`random-wave-${i}`, [[-1, 0], [130 + i, 201.7], [400, 600]], { ticks: t }, ["bit", ["A", i % 2, t]], ["bus", ["B", [[-1, t[1], "stable", "b"], [t[1], t[2], "stable", "c"], [t[2], 400, "changing", "d"]]]],
    ["guide", [t[1]]], ["span", [t[0], t[3], "all"]], ["strip", []], ["span", [t[1], t[1] + 5, "r"], { side: "right" }], ["span", [t[2], t[2] + 5, "l"], { side: "left" }]));
}

const job = {
  figures,
  rich: ["", "plain", "a < b & \"c\" 'd'", "{V_DD}", "{V_DD} and {V_SS}{I_D} end", "{no}", "{_x}", "{a_b_c}", "{open", "{}"],
  tip: [[0, 0, 1, 0], [10.25, 3.75, 0, -1], [5, 5, 3, 4], [0, 0, -5, 12], ...Array.from({ length: 200 }, (_, i) => numbers(4, i))],
  n: [0, -.04, .05, .15, .25, .35, .45, .75, -.05, -.25, -.75, 1.25, 1e-9, 99999.95, 2.675, 100, -7, ...numbers(3000)],
  x: numbers(300).map(v => [[[0, 0], [9.7, 201.25], [300, 640]], Math.abs(v) % 300]),
};

const run = spawnSync("python3", ["-c", PYTHON, fileURLToPath(new URL("../skills/plain-figures/scripts", import.meta.url))],
  { input: JSON.stringify(job), encoding: "utf8", maxBuffer: 1 << 28, env: { ...process.env, PYTHONIOENCODING: "utf-8" } });
if (run.status !== 0) {
  console.error(run.error?.message ?? run.stderr);
  process.exit(1);
}
const python = JSON.parse(run.stdout);

const entry = ({ head, wave, calls }) => {
  const draw = target => calls.forEach(([method, args, options]) => target[method](...args, ...(Object.keys(options).length ? [options] : [])));
  if (wave && !Array.isArray(wave)) return sequence(...head, wave, draw);
  return wave ? waveform(...head, { scale: wave[0], ...wave[1] }, draw) : figure(...head, draw);
};
const script = {
  figures: figures.map(f => render(entry(f))),
  rich: job.rich.map(rich),
  tip: job.tip.map(v => tip(...v)),
  n: job.n.map(n),
  x: job.x.map(([scale, t]) => new Wave("x", "", "", scale).x(t)),
};

let failed = 0, compared = 0;
const fail = (...lines) => {
  if (++failed <= 10) console.error("FAIL", ...lines);
};

for (const [name, list] of Object.entries(script)) {
  if (list.length !== python[name].length) fail(`${name}: different number of results`);
  list.forEach((mine, i) => {
    compared++;
    const label = name === "figures" ? figures[i].head[0] : `${name}(${JSON.stringify(job[name][i])})`;
    const a = String(name === "figures" ? mine[0] + mine[1] : mine).split("\n"), b = String(name === "figures" ? python[name][i][0] + python[name][i][1] : python[name][i]).split("\n");
    const at = a.findIndex((line, k) => line !== b[k]);
    if (at >= 0 || a.length !== b.length) fail(`${label}, line ${at + 1}\n  Python:     ${b[at]}\n  JavaScript: ${a[at]}`);
  });
}

// A method that is new in Python must also be in JavaScript, and must be drawn here.
for (const [name, type, used] of [["Wave", Wave, figures.filter(f => Array.isArray(f.wave))], ["Seq", Seq, figures.filter(f => f.wave?.who)], ["Fig", Fig, figures.filter(f => !f.wave)]]) {
  const drawn = new Set(["x", "svg", ...used.flatMap(f => f.calls.map(c => c[0]))]);
  for (const method of python.methods[name]) {
    if (typeof type.prototype[method] !== "function") fail(`${name}.${method} is missing in plainfig.js`);
    else if (!drawn.has(method)) fail(`${name}.${method} is not drawn in this test`);
  }
}

// Wrong use must be reported and not drawn.
const refuse = (what, use) => {
  try {
    use();
  } catch {
    return;
  }
  fail(`no error for ${what}`);
};
refuse("an unknown option", () => new Fig().text(0, 0, "x", { colour: "red" }));
refuse("too many arguments", () => new Fig().dot(0, 0, 3, 4));
refuse("a time outside the scale", () => new Wave("w", "", "", [[0, 0], [10, 100]]).x(11));
refuse("edges that are too close", () => new Wave("w", "", "", [[0, 0], [100, 100]]).bit("A", 0, [50, 51]));
refuse("a scale that goes back", () => new Wave("w", "", "", [[0, 0], [10, 100], [5, 200]]));
refuse("a text that does not fit into a lane", () => new Wave("w", "", "", [[0, 0], [100, 100]]).lane("A", [[0, 5, "run", "long text"]]));
refuse("an open frame", () => render(sequence("w", "", "", "", { who: ["A", "B"] }, s => s.group("x"))));
refuse("a figure that is too wide", () => render(figure("w", "", "", "", f => f.line([0, 0], [900, 0]))));

console.log(failed ? `${failed} differences or errors` : `same: ${figures.length} figures and ${compared - figures.length} single values`);
process.exit(failed ? 1 : 0);
