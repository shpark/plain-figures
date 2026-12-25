/* Plain datasheet-style figures as inline SVG, for pages that redraw a figure in the browser.
   A port of plainfig.py without dependencies: the same method names, the same positional arguments,
   and the same SVG text. Python keyword arguments go into an options object at the end:

       f.text(150, 50, "start", {cls: "small"})        Python: f.text(150, 50, "start", cls="small")

   Load plain-figures.css once per page. Then:

       import { waveform, show } from "./plainfig.js";
       const read = ns => waveform("read", "Title", "Description.", "Caption.",
         {scale: [[0, 0], [40, 620]], unit: "ns", ticks: [0, 20, 40]},
         w => { w.bit("CS", 0, [5, ns]); });
       show(document.querySelector("#place"), read(20));      // call it again after every change

   Under node, render(figure(...)) returns [html, svg]; show() needs a page. Only plainfig.py writes .svg files.
   Use plainfig.py for figures that do not change: they work without JavaScript.
   JavaScript cannot see that 5.0 is a float. Such a tick is written 5, and Python writes 5.0.
   tests/same.mjs in the repository compares both languages. Change them together. */

export const LEFT = 120, ROW = 34, GAP = 26, AMP = 24;      // label column, row height, gap, signal swing
export const SLOPE = 4;                                     // half the width of a rising or falling edge
export const PAD = 8, LINE = 18;                            // margin around the drawing; distance between two lines of text

// ---------- Python behaviour ----------

function check(ok, message) {
  if (!ok) throw new Error(message);
}

/** Python round(v, 1) and round(v, 0): the exact value decides, and a tie goes to the even digit. */
function round(v, digits = 1) {
  const p = digits ? 10 : 1, down = Math.floor(v * p);
  const tie = digits ? Number.isInteger(v * 4) && !Number.isInteger(v * 2) : v - down === .5;
  return tie ? (down % 2 ? down + 1 : down) / p || v * 0 : Number(v.toFixed(digits));
}

/** Python str() of a float: always with a decimal point. */
function float(v) {
  const s = Object.is(v, -0) ? "-0" : String(v);
  return Number.isInteger(v) && !s.includes("e") ? s + ".0" : s;
}

/** Python f"{v:,}": thousands separators. */
function thousands(v) {
  let s = String(v);
  if (v && Math.abs(v) < 1e-4) s = v.toExponential().replace(/-(\d)$/, "-0$1");
  const [whole, part] = s.split(".");
  return whole.replace(/\B(?=(\d{3})+$)/g, ",") + (part ? "." + part : "");
}

/** A coordinate with at most one decimal. */
export function n(v) {
  const r = round(v);
  return Object.is(r, -0) ? "-0" : String(r);
}

function escape(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
}

const isOptions = v => v !== null && typeof v === "object" && !Array.isArray(v);

/** Optional arguments: by position, or by name in an options object at the end. */
function options(given, defaults) {
  const names = Object.keys(defaults), out = { ...defaults };
  given.forEach((v, i) => {
    const named = isOptions(v) && i === given.length - 1;
    check(named || i < names.length, "too many arguments");
    for (const [k, value] of Object.entries(named ? v : { [names[i]]: v })) {
      check(k in defaults, `unknown option ${k}; known: ${names.join(", ")}`);
      if (value !== undefined) out[k] = value;
    }
  });
  return out;
}

/** Split (...items, options) into [items, options]. */
function rest(given, defaults) {
  const named = isOptions(given.at(-1));
  return [named ? given.slice(0, -1) : given, options(named ? given.slice(-1) : [], defaults)];
}

// ---------- labels and arrowheads ----------

/** Escape a label. {V_DD} becomes V with the subscript DD. */
export function rich(s) {
  let out = "", low = false;
  for (const part of s.split(/(\{[^}]+\})/)) {
    const m = part.match(/^\{([^_}]+)_([^}]+)\}$/);
    if (m) {
      out += (low ? `<tspan dy="-4">${escape(m[1])}</tspan>` : escape(m[1])) + `<tspan class="sub" dy="4">${escape(m[2])}</tspan>`;
      low = true;
    } else if (part) {
      out += low ? `<tspan dy="-4">${escape(part)}</tspan>` : escape(part);
      low = false;
    }
  }
  return out;
}

/** Estimated width of a 14 px label. Capitals, m and w are wider than other letters. */
export function width(s) {
  s = s.replace(/\{([^_}]+)_([^}]+)\}/g, "$1$2");
  return [...s].length * 7.4 + 2 * (s.match(/[A-Z]/g) ?? []).length + 5 * (s.match(/[mwMW]/g) ?? []).length;
}

/** Filled arrowhead with its point at (x, y), looking in the direction (dx, dy). */
export function tip(x, y, dx, dy) {
  const d = Math.sqrt(dx * dx + dy * dy), u = dx / d, v = dy / d;
  const p = [[x, y], [x - 9 * u - 3.8 * v, y - 9 * v + 3.8 * u], [x - 9 * u + 3.8 * v, y - 9 * v - 3.8 * u]];
  return `<path class="dot" d="M${p.map(([a, b]) => `${n(a)} ${n(b)}`).join(" L")} Z"/>`;
}

// ---------- timing diagrams ----------

/** Timing diagram or swimlanes. All positions come from real edge times.
    scale maps time to x: a list of [time, x] knots, linear between them. Say "not to scale" in the caption
    when the knots are not on one straight line. The labelled time is the middle of a sloped edge. */
export class Wave {
  constructor(name, title, desc, scale, ...more) {
    const { unit, ticks, width, axis } = options(more, { unit: "ps", ticks: null, width: 760, axis: "time" });
    check(scale.slice(1).every((b, i) => scale[i][0] < b[0] && scale[i][1] < b[1]), "scale must increase");
    Object.assign(this, { name, title, desc, scale, width, unit, o: [], y: 14, rows: Object.create(null), lanes: Object.create(null) });
    this.t0 = scale[0][0];
    this.t1 = scale.at(-1)[0];
    this.free = 0;
    check(LEFT + scale.at(-1)[1] <= width, `${name}: the scale is wider than the picture`);
    this.top = ticks?.length ? 31 : 5;      // where guides start
    this.fraction = false;      // true after strip(2.5): Python then writes every y as a float
    if (ticks?.length) {
      this.y = 46;
      this.text(LEFT - 12, 18, `${axis} (${unit})`, "end", "num");
      for (const tick of ticks) {
        const [t, lab] = Array.isArray(tick) ? tick : [tick, thousands(tick)], x = float(this.x(t));
        this.text(x, 18, lab, "middle", "num");
        this.line(x, 24, x, 31, "axis");
      }
      this.line(LEFT, 31, float(this.x(this.t1)), 31, "axis");
    }
  }

  x(t) {
    check(this.t0 <= t && t <= this.t1, `${this.name}: time ${t} is outside the scale`);
    for (let i = 1; i < this.scale.length; i++) {
      const [a, p] = this.scale[i - 1], [b, q] = this.scale[i];
      if (t <= b) return round(LEFT + p + (t - a) * (q - p) / (b - a));
    }
  }

  // primitives
  line(x1, y1, x2, y2, cls) {
    this.o.push(`<line class="${cls}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>`);
  }

  text(x, y, s, ...more) {
    const { anchor, cls } = options(more, { anchor: "middle", cls: "" });
    this.o.push(`<text class="${cls}" x="${x}" y="${y}" text-anchor="${anchor}">${rich(s)}</text>`);
  }

  _y(v) {
    return this.fraction ? float(v) : String(v);
  }

  _row(label) {
    const y = this.y;
    this.rows[label] = y;
    this.text(LEFT - 12, float(y + AMP / 2 + 5), label, "end");
    this.y += ROW + GAP;
    this.free = GAP + 4;      // empty height below the row, until something is written there
    return y;
  }

  // rows
  /** changes: times at which the signal flips; start: 0 or 1. */
  bit(label, start, changes, ...more) {
    const { cls } = options(more, { cls: "wave" });
    const y = this._row(label), lev = v => this._y(v ? y : y + AMP);
    let v = start, d = `M${float(this.x(this.t0))} ${lev(v)}`;
    const xs = [this.t0, ...changes, this.t1].map(t => this.x(t));
    check(xs.slice(1).every((q, i) => q - xs[i] >= 2 * SLOPE), `${this.name}: edges of ${label} are too close`);
    for (const x of xs.slice(1, -1)) {
      v = 1 - v;
      d += `H${float(round(x - SLOPE))}L${float(round(x + SLOPE))} ${lev(v)}`;
    }
    this.o.push(`<path class="${cls}" d="${d}H${float(this.x(this.t1))}"/>`);
  }

  /** parts: [from, to, kind, text]; kind: 'stable', 'changing' or 'unknown' (undecided). */
  bus(label, parts) {
    const y = this._row(label), top = this._y(y), low = this._y(y + AMP);
    const joins = [false, ...parts.slice(1).map((q, i) => q[2] === "stable" && parts[i][2] === "stable" && parts[i][1] === q[0]), false];
    parts.forEach(([a, b, kind, s], i) => {
      const xa = this.x(a), xb = this.x(b);
      const cross = joins[i];      // one value directly after another: draw an X
      check(width(s) <= xb - xa - SLOPE * (cross + joins[i + 1]), `${this.name}: '${s}' does not fit into ${label} from ${a} to ${b}`);
      if (kind === "stable") {
        const p = float(cross ? round(xa + SLOPE) : xa);
        const q = float(joins[i + 1] ? round(xb - SLOPE) : xb);
        this.line(p, top, q, top, "wave");
        this.line(p, low, q, low, "wave");
        if (cross) {
          const o = float(round(xa - SLOPE));
          this.line(o, top, p, low, "wave");
          this.line(o, low, p, top, "wave");
        }
      } else {
        this.o.push(`<rect class="${kind}" x="${float(xa)}" y="${top}" width="${float(round(xb - xa))}" height="${AMP}"/>`);
      }
      if (s) this.text(float(round((xa + xb) / 2)), float(y + AMP / 2 + 5), s, "middle", kind === "stable" ? "lab" : "");
      if (a > this.t0 && !cross) this.line(float(xa), top, float(xa), low, "wave");
      if (kind === "stable" && b < (parts[i + 1]?.[0] ?? this.t1)) this.line(float(xb), top, float(xb), low, "wave");      // nothing follows: close the box
    });
  }

  /** Swimlane of a task, thread, CPU, interrupt or device. parts: [from, to, kind, text].
      kind: 'run' (grey) or 'wait' (empty box: ready, blocked or queued). Idle time is only the thin line. */
  lane(label, parts) {
    const y = this._row(label);
    this.lanes[label] = parts;
    this.line(n(this.x(this.t0)), n(y + AMP), n(this.x(this.t1)), n(y + AMP), "axis");
    for (const [a, b, kind, s] of parts) {
      const x = this.x(a), w = this.x(b) - this.x(a), look = { run: "bar", wait: "wave" }[kind];
      check(look, `${this.name}: kind is 'run' or 'wait'`);
      check(width(s) <= w - 4, `${this.name}: '${s}' does not fit into ${label} from ${a} to ${b}`);
      for (const cls of ["blank", look]) this.o.push(`<rect class="${cls}" x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${AMP}"/>`);
      if (s) this.text(n(x + w / 2), n(y + AMP / 2 + 5), s);
    }
  }

  /** Arrow from row a at time t to row b at time u, with its text beside it. Draw both rows first.
      It touches the box of a lane, or the line of a lane that is idle at that time. */
  message(a, t, b, u, ...more) {
    const { s, side } = options(more, { s: "", side: "right" });
    check(a in this.rows && b in this.rows, `${this.name}: no row ${a} or ${b}`);
    const down = this.rows[b] > this.rows[a];
    const idle = (row, at) => row in this.lanes && !this.lanes[row].some(v => v[0] <= at && at <= v[1]);
    const p = [this.x(t), this.rows[a] + (down || idle(a, t) ? AMP : 0)], q = [this.x(u), this.rows[b] + (!down || idle(b, u) ? AMP : 0)], e = Fig._back(p, q);
    this.line(n(p[0]), n(p[1]), n(e[0]), n(e[1]), "wave");
    this.o.push(tip(...q, q[0] - p[0], q[1] - p[1]));
    if (s) {
      const y = this.rows[a] + (down ? AMP + 18 : -18), x = p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]);
      const far = 8 + 6 * Math.abs((q[0] - p[0]) / (q[1] - p[1]));      // further away from a flat arrow
      this.text(n(x + (side === "right" ? far : -far)), n(y + 5), s, side === "right" ? "start" : "end", "lab");
    }
  }

  /** Dot on the line of a lane: something happens at one moment. Its text stands above it. */
  event(label, t, ...more) {
    const { s } = options(more, { s: "" });
    check(label in this.rows, `${this.name}: no row ${label}`);
    const x = this.x(t), y = this.rows[label] + AMP;
    this.o.push(`<circle class="dot" cx="${n(x)}" cy="${n(y)}" r="4"/>`);
    if (s) this.text(n(x), n(y - 9), s, "middle", "lab");
  }

  /** Two strokes on the time axis at t, where the scale is shortened. Needs ticks. */
  shorten(t) {
    for (const d of [-3, 3]) this.line(n(this.x(t) + d - 3), 37, n(this.x(t) + d + 3), 25, "axis");
  }

  // annotations
  /** Vertical dashed line through all rows drawn so far. */
  guide(t, ...more) {
    const { cls } = options(more, { cls: "guide" }), x = float(this.x(t));
    this.o.unshift(`<line class="${cls}" x1="${x}" y1="${this.top}" x2="${x}" y2="${this._y(this.y - GAP + 2)}"/>`);
  }

  /** Interval behind one row. cls: 'window' (setup or hold time) or 'shade'. */
  band(label, a, b, cls) {
    check(label in this.rows, `${this.name}: no row ${label}`);
    this.o.unshift(`<rect class="${cls}" x="${float(this.x(a))}" y="${this._y(this.rows[label] - 5)}" width="${float(round(this.x(b) - this.x(a)))}" height="${AMP + 10}"/>`);
  }

  /** Dimension line with end bars, and arrows if there is room, in its own strip below the last row. side: null, 'left' or 'right'. */
  span(a, b, s, ...more) {
    const { cls, side } = options(more, { cls: "dimline", side: null });
    this.free = 0;
    const y = this.y - 4, xa = this.x(a), xb = this.x(b);
    this.line(float(xa), this._y(y), float(xb), this._y(y), cls);
    for (const v of [xa, xb]) this.line(float(v), this._y(y - 5), float(v), this._y(y + 5), cls);
    if (xb - xa >= 36) this.o.push(tip(xa, y, -1, 0), tip(xb, y, 1, 0));
    if (side === "right") this.text(float(xb + 8), this._y(y + 5), s, "start", "num");
    else if (side === "left") this.text(float(xa - 8), this._y(y + 5), s, "end", "num");
    else this.text(float(round((xa + xb) / 2)), this._y(y - 8), s, "middle", "num");
  }

  /** Move down, to make room for the next span or note. */
  strip(...more) {
    const { h } = options(more, { h: 26 });
    this.y += h;
    this.free = 0;
    this.fraction ||= !Number.isInteger(h);
  }

  note(t, s, ...more) {
    const { anchor, cls } = options(more, { anchor: "middle", cls: "" });
    this.free = 0;
    this.text(float(this.x(t)), this._y(this.y), s, anchor, cls);
    this.y += 20;
  }

  svg() {
    return `<svg class="dia" viewBox="0 0 ${this.width} ${round(this.y + 8 - this.free, 0)}" role="img" aria-labelledby="${this.name}-t ${this.name}-d" xmlns="http://www.w3.org/2000/svg">\n` +
      `<title id="${this.name}-t">${escape(this.title)}</title>\n<desc id="${this.name}-d">${escape(this.desc)}</desc>\n${this.o.join("\n")}\n</svg>\n`;
  }
}

// ---------- everything else ----------

/** Plot, block diagram, state machine, circuit or sketch, in pixels, y down, at most 760 wide.
    svg() cuts the picture to its contents, so all margins are equal. */
export class Fig {
  constructor() {
    Object.assign(this, { o: [], xs: [], ys: [] });
  }

  _see(...pts) {
    for (const [x, y] of pts) {
      this.xs.push(x);
      this.ys.push(y);
    }
  }

  // lines and shapes
  /** Straight pieces through the points. arrow: '', 'end' or 'both'. */
  line(...given) {
    const [all, { cls, arrow }] = rest(given, { cls: "wave", arrow: "" });
    this._see(...all);
    const pts = [...all], heads = [];
    if (arrow) {
      const [a, b] = pts.slice(-2);
      heads.push(tip(...b, b[0] - a[0], b[1] - a[1]));
      pts[pts.length - 1] = Fig._back(a, b);
    }
    if (arrow === "both") {
      const [b, a] = pts;
      heads.push(tip(...b, b[0] - a[0], b[1] - a[1]));
      pts[0] = Fig._back(a, b);
    }
    this.o.push(`<path class="${cls}" fill="none" d="M ${pts.map(([x, y]) => `${n(x)} ${n(y)}`).join(" L ")}"/>`, ...heads);
  }

  /** The point `by` px before b, so that the line does not show beside the arrowhead. */
  static _back(a, b, by = 6) {
    const d = Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2);
    return [b[0] - (b[0] - a[0]) * by / d, b[1] - (b[1] - a[1]) * by / d];
  }

  /** SVG path with absolute M, L, H, V, C, A and Z only. */
  path(d, ...more) {
    const { cls } = options(more, { cls: "wave" });
    let x = 0, y = 0;
    for (const [, c, a] of d.matchAll(/([MLHVCAZ])([^MLHVCAZ]*)/g)) {
      const v = (a.match(/-?[\d.]+/g) ?? []).map(Number);
      if (c === "H") x = v.at(-1);
      else if (c === "V") y = v.at(-1);
      else if (v.length) [x, y] = v.slice(-2);
      this._see([x, y]);
    }
    this.o.push(`<path class="${cls}" d="${d}"/>`);
  }

  /** Curved arrow from a to b with two control points, for example in a state diagram. */
  bend(a, c1, c2, b, ...more) {
    const { arrow } = options(more, { arrow: true });
    const e = arrow ? Fig._back(c2, b) : b;
    this.path(`M ${n(a[0])} ${n(a[1])} C ${[...c1, ...c2, ...e].map(n).join(" ")}`);
    this._see([0, 1].map(i => .125 * a[i] + .375 * c1[i] + .375 * c2[i] + .125 * b[i]));
    if (arrow) this.o.push(tip(...b, b[0] - c2[0], b[1] - c2[1]));
  }

  rect(x, y, w, h, ...more) {
    const { cls, rx } = options(more, { cls: "wave", rx: 0 });
    this._see([x, y], [x + w, y + h]);
    this.o.push(`<rect class="${cls}" x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}"${rx ? ` rx="${rx}"` : ""}/>`);
  }

  circle(x, y, r, ...more) {
    const { cls } = options(more, { cls: "wave" });
    this._see([x - r, y - r], [x + r, y + r]);
    this.o.push(`<circle class="${cls}" cx="${n(x)}" cy="${n(y)}" r="${n(r)}"/>`);
  }

  /** Joined wires: r = 3. Data points: r = 4. */
  dot(x, y, ...more) {
    this.circle(x, y, options(more, { r: 3 }).r, "dot");
  }

  // text
  text(x, y, s, ...more) {
    const { anchor, cls, turn } = options(more, { anchor: "middle", cls: "", turn: false });
    const w = [...s.replace(/\{([^_}]+)_([^}]+)\}/g, "$1$2")].length * (cls.includes("small") ? 6.4 : 7.4);
    if (turn) {
      this._see([x - 11, y - w / 2], [x + 5, y + w / 2]);
    } else {
      const left = x - { start: 0, middle: w / 2, end: w }[anchor];
      this._see([left, y - 12], [left + w, y + 4]);
    }
    const c = cls ? ` class="${cls}"` : "", t = turn ? ` transform="rotate(-90 ${n(x)} ${n(y)})"` : "";
    this.o.push(`<text${c} x="${n(x)}" y="${n(y)}" text-anchor="${anchor}"${t}>${rich(s)}</text>`);
  }

  /** Box with centred lines of text. name: true makes the first line a bold name. */
  box(x, y, w, h, ...given) {
    const [lines, { cls, name }] = rest(given, { cls: "wave", name: false });
    this.rect(x, y, w, h, cls);
    const top = y + h / 2 + 5 - (lines.length - 1) * LINE / 2;
    lines.forEach((s, i) => this.text(x + w / 2, top + i * LINE, s, { cls: name && i === 0 ? "name" : "" }));
  }

  /** State of a state machine. */
  state(x, y, name, ...given) {
    const [lines, { r }] = rest(given, { r: 36 });
    check(width(name) <= 2 * r - 6, `'${name}' is wider than its circle: use r=${Math.ceil(width(name) / 2 + 3)} or more, also in rim`);
    this.circle(x, y, r);
    const top = y + 5 - lines.length * 8;
    this.text(x, top, name, { cls: "name" });
    lines.forEach((s, i) => this.text(x, top + 17 + 15 * i, s, { cls: "small" }));
  }

  /** Point on the circle of a state, for bend and line. angle: 0 right, 90 down, 180 left, -90 up. */
  rim(x, y, angle, ...more) {
    const { r } = options(more, { r: 36 }), a = angle * (Math.PI / 180);
    return [x + r * Math.cos(a), y + r * Math.sin(a)];
  }

  // registers and memory
  /** Row of bit fields, highest bit first. parts: [number of bits, name, class]. Bit numbers stand above.
      class: 'wave' (default) or 'bar' (grey), for reserved bits. */
  fields(x, y, w, parts, ...more) {
    const { h } = options(more, { h: 34 }), total = parts.reduce((sum, p) => sum + p[0], 0);
    let high = total - 1;
    for (const [bits, name, cls = "wave"] of parts) {
      const v = w * bits / total;
      this.box(x, y, v, h, name, { cls });
      if (bits === 1) this.text(x + v / 2, y - 7, `${high}`, { cls: "small" });
      else {
        this.text(x + 3, y - 7, `${high}`, "start", "small");
        this.text(x + v - 3, y - 7, `${high - bits + 1}`, "end", "small");
      }
      x += v;
      high -= bits;
    }
  }

  /** Memory map or stack. parts, from the top: [height, name, address of its top edge, class].
      class: 'wave' (default) or 'bar' (grey). last: the address of the bottom edge. */
  memory(x, y, w, parts, ...more) {
    const { last } = options(more, { last: "" });
    for (const [h, name, address, cls = "wave"] of parts) {
      this.box(x, y, w, h, name, { cls });
      this.text(x - 8, y + 5, address, "end", "num");
      y += h;
    }
    if (last) this.text(x - 8, y + 5, last, "end", "num");
  }

  /** Horizontal dimension line with end bars, and its text above. */
  span(x0, x1, y, s) {
    for (const x of [x0, x1]) this.line([x, y - 5], [x, y + 5], { cls: "dimline" });
    this.line([x0, y], [x1, y], { cls: "dimline", arrow: x1 - x0 >= 36 ? "both" : "" });
    this.text((x0 + x1) / 2, y - 9, s, { cls: "num" });
  }

  // plots
  /** Plot frame. y0 is the bottom and y1 the top. xt, yt: ticks as [pixel, label]. */
  axes(x0, x1, y0, y1, ...more) {
    const { xt, yt, xl, yl, grid } = options(more, { xt: [], yt: [], xl: "", yl: "", grid: "xy" });
    for (const [p] of xt) if (grid.includes("x") && p !== x0) this.line([p, y0], [p, y1], { cls: "grid" });
    for (const [p] of yt) if (grid.includes("y") && p !== y0) this.line([x0, p], [x1, p], { cls: "grid" });
    this.line([x0, y1], [x0, y0], [x1, y0]);
    for (const [p, s] of xt) {
      this.line([p, y0], [p, y0 + 5], { cls: "axis" });
      this.text(p, y0 + 21, s, { cls: "num" });
    }
    for (const [p, s] of yt) {
      this.line([x0 - 5, p], [x0, p], { cls: "axis" });
      this.text(x0 - 10, p + 5, s, "end", "num");
    }
    if (xl) this.text((x0 + x1) / 2, y0 + (xt.length ? 45 : 25), xl);
    if (yl) {
      const w = Math.max(0, ...yt.map(([, s]) => [...s].length)) * 7.4;
      this.text(x0 - 10 - w - (yt.length ? 12 : 4), (y0 + y1) / 2, yl, { turn: true });
    }
  }

  /** Smooth curve through data points that never swings past them (monotone cubic). */
  smooth(pts, ...more) {
    const { cls } = options(more, { cls: "wave" });
    const k = pts.slice(1).map((q, i) => (q[1] - pts[i][1]) / (q[0] - pts[i][0]));
    const m = [k[0], ...k.slice(1).map((b, i) => k[i] * b <= 0 ? 0 : 2 * k[i] * b / (k[i] + b)), k.at(-1)];
    let d = `M ${n(pts[0][0])} ${n(pts[0][1])}`;
    pts.slice(1).forEach((q, i) => {
      const p = pts[i], h = (q[0] - p[0]) / 3;
      d += ` C ${n(p[0] + h)} ${n(p[1] + m[i] * h)} ${n(q[0] - h)} ${n(q[1] - m[i + 1] * h)} ${n(q[0])} ${n(q[1])}`;
    });
    this.path(d, cls);
  }

  /** Label inside a plot: it hides the grid behind it. */
  lab(x, y, s, ...more) {
    this.text(x, y, s, options(more, { anchor: "middle" }).anchor, "lab");
  }

  // waveforms that are not on an exact time scale
  /** Level signal with sloped edges. changes: [x at the middle of the edge, new level]. */
  steps(x0, level, changes, x1, ...more) {
    const { cls } = options(more, { cls: "wave" }), p = [[x0, level]];
    for (const [x, v] of changes) {
      p.push([x - SLOPE, level], [x + SLOPE, v]);
      level = v;
    }
    this.line(...p, [x1, level], { cls });
  }

  /** Time axis above the waveforms, as in Wave. */
  time_axis(x0, x1, y, ticks, title) {
    this.line([x0, y], [x1, y], { cls: "axis" });
    this.text(x0 - 12, y - 13, title, "end", "num");
    for (const [p, s] of ticks) {
      this.line([p, y - 7], [p, y], { cls: "axis" });
      this.text(p, y - 13, s, { cls: "num" });
    }
  }

  // circuit symbols, 1.6 px lines, one size
  /** Zigzag, 48 px long, around (x, y). Wires end 24 px from the centre. */
  resistor(x, y, ...more) {
    const { upright } = options(more, { upright: false });
    const p = [[-24, 0], [-20, -8], [-12, 8], [-4, -8], [4, 8], [12, -8], [20, 8], [24, 0]];
    this.line(...p.map(([a, b]) => upright ? [x + b, y + a] : [x + a, y + b]));
  }

  ground(x, y) {
    for (const [w, d] of [[12, 0], [7.5, 5], [3, 10]]) this.line([x - w, y + d], [x + w, y + d]);
  }

  /** Triangle from x to x + 34 (43 with the inverting circle). */
  buffer(x, y, ...more) {
    const { invert } = options(more, { invert: false });
    this.path(`M ${x} ${y - 20} L ${x} ${y + 20} L ${x + 34} ${y} Z`);
    if (invert) this.circle(x + 38.5, y, 4.5);
  }

  svg(titleDesc, ident) {
    const x0 = Math.trunc(Math.min(...this.xs) - PAD), y0 = Math.trunc(Math.min(...this.ys) - PAD);
    const w = Math.trunc(Math.max(...this.xs) + PAD + 1) - x0, h = Math.trunc(Math.max(...this.ys) + PAD + 1) - y0;
    check(w <= 780, `${ident} is ${w} px wide`);
    this.min = round(w * 680 / 760, 0);
    return `<svg class="dia" viewBox="${x0} ${y0} ${w} ${h}" style="max-width:${w}px" role="img" ` +
      `aria-labelledby="${ident}-t ${ident}-d" xmlns="http://www.w3.org/2000/svg">\n${titleDesc}\n${this.o.join("\n")}\n</svg>`;
  }
}

/** Sequence diagram: who sends what to whom. Time runs down, not to scale. who: names from left to right. */
export class Seq extends Fig {
  constructor(who, ...more) {
    super();
    const { gap } = options(more, { gap: 170 });
    this.at = new Map(who.map((w, i) => [w, i * gap]));
    Object.assign(this, { y: 68, last: 32, busy: new Map(), frames: [], back: [] });      // y: next arrow, last: the one before
    for (const [w, x] of this.at) {
      const half = Math.max(45, width(w) / 2 + 10);
      check(this.at.size === 1 || 2 * half <= gap - 8, `'${w}' is too long for gap=${gap}`);
      this.box(x - half, 0, 2 * half, 32, w, { name: true });
    }
    this.x0 = Math.min(...this.xs) - 12;
    this.x1 = Math.max(...this.xs) + 12;
  }

  _down(h) {
    this.last = this.y;
    this.y += h;
  }

  _x(who) {
    check(this.at.has(who), `no participant ${who}`);
    return this.at.get(who);
  }

  _edge(who, side) {
    return this._x(who) + (this.busy.has(who) ? 5 * side : 0);
  }

  /** Arrow from a to b. reply: true is dashed, for an answer or a return value. */
  send(a, b, s, ...more) {
    const { reply } = options(more, { reply: false }), side = this._x(b) > this._x(a) ? 1 : -1;
    const p = this._edge(a, side), q = this._edge(b, -side);
    check(width(s) <= Math.abs(q - p) - 6, `'${s}' is longer than its arrow: use a larger gap or fewer words`);
    this.rect((p + q - width(s)) / 2 - 3, this.y - 20, width(s) + 6, 17, "blank");      // hides the line of a participant between a and b
    this.text((p + q) / 2, this.y - 7, s);
    this.line([p, this.y], [q, this.y], { cls: reply ? "wave second" : "wave", arrow: "end" });
    this._down(36);
  }

  /** Something that `who` does alone. */
  own(who, s) {
    const x = this._edge(who, 1), y = this.y;
    this.line([x, y - 10], [x + 24, y - 10], [x + 24, y + 6], [x, y + 6], { arrow: "end" });
    this.text(x + 32, y + 3, s, "start", "lab");
    this._down(40);
  }

  /** Begin the narrow bar that shows `who` at work. Call it before the arrow that starts the work. */
  start(who) {
    this.busy.set(who, this.y);
  }

  /** End the bar at the last arrow. */
  stop(who) {
    check(this.busy.has(who), `${who} has no open bar`);
    const y = this.busy.get(who);
    this.busy.delete(who);
    for (const cls of ["blank", "bar"]) this.back.push(`<rect class="${cls}" x="${n(this._x(who) - 5)}" y="${n(y)}" width="10" height="${n(Math.max(this.last - y, 12))}"/>`);
  }

  /** Grey box on the line of one participant. */
  note(who, s) {
    const w = width(s) + 16;
    for (const cls of ["blank", "shade"]) this.rect(this._x(who) - w / 2, this.y - 17, w, 24, cls);
    this.text(this._x(who), this.y, s);
    this._down(40);
  }

  /** Time passes: a dashed line across the whole figure with a text, such as '10 ms later'. */
  later(s) {
    const m = (this.x0 + this.x1) / 2, w = width(s) / 2 + 8;
    this.rect(m - w, this.y - 14, 2 * w, 20, "blank");
    this.text(m, this.y, s);
    this.line([this.x0, this.y - 5], [m - w, this.y - 5], { cls: "guide" });
    this.line([m + w, this.y - 5], [this.x1, this.y - 5], { cls: "guide" });
    this._down(36);
  }

  /** Text of a frame. It hides the line of a participant behind it. */
  _title(x, y, s) {
    this.rect(x - 2, y - 14, width(s) + 4, 19, "blank");
    this.text(x, y, s, "start");
  }

  /** Begin a dotted frame, such as 'repeat 3 times' or 'if the queue is full'. end() closes it. */
  group(s) {
    const d = 8 * this.frames.length;
    this.frames.push(this.y - 22);
    this._title(this.x0 - 8 + d, this.y - 5, s);
    this._down(34);
  }

  /** The other case of a frame: a dashed line and its text. */
  other(s) {
    const d = 8 * (this.frames.length - 1);
    this.line([this.x0 - 16 + d, this.y - 20], [this.x1 + 16 - d, this.y - 20], { cls: "guide" });
    this._title(this.x0 - 8 + d, this.y - 3, s);
    this._down(36);
  }

  end() {
    check(this.frames.length, "no open frame");
    const d = 8 * (this.frames.length - 1), y = this.frames.pop();
    this.rect(this.x0 - 16 + d, y, this.x1 - this.x0 + 32 - 2 * d, this.y - 18 - y, "window");
    this.y += 10;
  }

  svg(titleDesc, ident) {
    check(!this.busy.size && !this.frames.length, `${ident}: a bar or a frame is not closed`);
    const y = this.y - 14;
    this._see([0, y]);
    this.o = [...[...this.at.values()].map(x => `<line class="axis" x1="${n(x)}" y1="32" x2="${n(x)}" y2="${n(y)}"/>`), ...this.back, ...this.o];
    return super.svg(titleDesc, ident);
  }
}

// ---------- from a figure to a page ----------

/** An entry for render() and show(). draw(f) gets a Fig. */
export const figure = (name, title, desc, caption, draw) => [name, title, desc, caption, draw, null];

/** An entry for render() and show(). draw(w) gets a Wave. The options are scale (needed), unit, ticks, width and axis. */
export const waveform = (name, title, desc, caption, { scale, ...more }, draw) => [name, title, desc, caption, draw, [scale, more]];

/** An entry for render() and show(). draw(s) gets a Seq. The options are who (needed) and gap. */
export const sequence = (name, title, desc, caption, { who, ...more }, draw) => [name, title, desc, caption, draw, { who, more }];

/** One figure as [html, svg]: an HTML fragment for a page, and the bare svg element. */
export function render([name, title, desc, caption, draw, wave]) {
  check(/^[A-Za-z0-9_-]+$/.test(name), `${name}: use only letters, digits, - and _ in a figure name`);
  let low, svg;
  if (Array.isArray(wave)) {
    const w = new Wave(name, title, desc, wave[0], wave[1]);
    draw(w);
    low = Math.floor(680 * w.width / 760);
    svg = w.svg().trimEnd();
  } else {
    const f = wave ? new Seq(wave.who, wave.more) : new Fig();
    draw(f);
    svg = f.svg(`<title id="${name}-t">${escape(title)}</title>\n<desc id="${name}-d">${escape(desc)}</desc>`, name);
    low = f.min;
  }
  const html = `<figure class="diagram" style="--min:${low}px">\n${svg}\n<figcaption>${escape(caption)}</figcaption>\n</figure>\n`;
  check(!html.includes("\n\n"), `${name}: an empty line would end the HTML block in Markdown`);
  return [html, svg];
}

/** Draw a figure into an element of the page. A narrow screen keeps its sideways scroll position. */
export function show(place, entry) {
  const left = place.querySelector("figure")?.scrollLeft ?? 0;
  place.innerHTML = render(entry)[0];
  place.querySelector("figure").scrollLeft = left;
}
