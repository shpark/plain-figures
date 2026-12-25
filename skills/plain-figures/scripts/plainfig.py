"""Plain datasheet-style figures as inline SVG. Python 3 standard library only.

Wave draws timing diagrams and swimlanes on a real time axis, Seq draws sequence
diagrams, and Fig draws everything else. Black and grey only: a second curve is dashed,
a third is dotted, and a grey area is explained by a label or the caption. Line widths, letters and
greys come from plain-figures.css.

    from plainfig import figure, waveform, main

    @figure("ready", "Title", "Description with all values, for screen readers.", "Caption.")
    def _(f):                      # f is a Fig
        f.box(20, 20, 120, 40, "Block", name=True)

    @waveform("read", "Title", "Description.", "Caption.", scale=[(0, 0), (40, 620)], unit="ns", ticks=[0, 10])
    def _(w):                      # w is a Wave
        w.bit("CS", 0, [5, 10])

    main("figures")                # writes figures/NAME.html and figures/NAME.svg
"""
import math
import re
from html import escape
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "assets" / "plain-figures.css"

LEFT, ROW, GAP, AMP = 120, 34, 26, 24      # label column, row height, gap, signal swing
SLOPE = 4       # half the width of a rising or falling edge


def rich(s):
    """Escape a label. {V_DD} becomes V with the subscript DD."""
    out, low = "", False
    for part in re.split(r"(\{[^}]+\})", s):
        m = re.fullmatch(r"\{([^_}]+)_([^}]+)\}", part)
        if m:
            out += (f'<tspan dy="-4">{escape(m[1])}</tspan>' if low else escape(m[1])) + f'<tspan class="sub" dy="4">{escape(m[2])}</tspan>'
            low = True
        elif part:
            out += f'<tspan dy="-4">{escape(part)}</tspan>' if low else escape(part)
            low = False
    return out


def width(s):
    """Estimated width of a 14 px label. Capitals, m and w are wider than other letters."""
    s = re.sub(r"\{([^_}]+)_([^}]+)\}", r"\1\2", s)
    return len(s) * 7.4 + 2 * len(re.findall("[A-Z]", s)) + 5 * len(re.findall("[mwMW]", s))


def tip(x, y, dx, dy):
    """Filled arrowhead with its point at (x, y), looking in the direction (dx, dy)."""
    n = math.hypot(dx, dy)
    u, v = dx / n, dy / n
    p = [(x, y), (x - 9 * u - 3.8 * v, y - 9 * v + 3.8 * u), (x - 9 * u + 3.8 * v, y - 9 * v - 3.8 * u)]
    return '<path class="dot" d="M' + " L".join(f"{round(a, 1):g} {round(b, 1):g}" for a, b in p) + ' Z"/>'


class Wave:
    """Timing diagram or swimlanes. All positions come from real edge times.

    scale maps time to x: a list of (time, x) knots, linear between them, so a long quiet interval
    can be made short. Say "not to scale" in the caption when the knots are not on one straight line.
    Edges are sloped: the labelled time is the middle of the edge.
    """
    def __init__(self, name, title, desc, scale, unit="ps", ticks=None, width=760, axis="time"):
        assert all(a[0] < b[0] and a[1] < b[1] for a, b in zip(scale, scale[1:])), "scale must increase"
        self.name, self.title, self.desc, self.scale = name, title, desc, scale
        self.width, self.unit, self.o, self.y = width, unit, [], 14
        self.rows, self.lanes, self.t0, self.t1, self.free = {}, {}, scale[0][0], scale[-1][0], 0
        assert LEFT + scale[-1][1] <= width, f"{name}: the scale is wider than the picture"
        self.top = 31 if ticks else 5       # where guides start
        if ticks:
            self.y = 46
            self.text(LEFT - 12, 18, f"{axis} ({unit})", "end", "num")
            for t in ticks:
                t, lab = t if isinstance(t, tuple) else (t, f"{t:,}")
                self.text(self.x(t), 18, lab, "middle", "num")
                self.line(self.x(t), 24, self.x(t), 31, "axis")
            self.line(LEFT, 31, self.x(self.t1), 31, "axis")

    def x(self, t):
        assert self.t0 <= t <= self.t1, f"{self.name}: time {t} is outside the scale"
        for (a, p), (b, q) in zip(self.scale, self.scale[1:]):
            if t <= b:
                return round(LEFT + p + (t - a) * (q - p) / (b - a), 1)

    # primitives
    def line(self, x1, y1, x2, y2, cls):
        self.o.append(f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')

    def text(self, x, y, s, anchor="middle", cls=""):
        self.o.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{rich(s)}</text>')

    def _row(self, label):
        y = self.y
        self.rows[label] = y
        self.text(LEFT - 12, y + AMP / 2 + 5, label, "end")
        self.y += ROW + GAP
        self.free = GAP + 4       # empty height below the row, until something is written there
        return y

    # rows
    def bit(self, label, start, changes, cls="wave"):
        """changes: times at which the signal flips; start: 0 or 1."""
        y, v = self._row(label), start
        lev = lambda v: y if v else y + AMP
        d = f"M{self.x(self.t0)} {lev(v)}"
        xs = [self.x(t) for t in (self.t0, *changes, self.t1)]
        assert all(q - p >= 2 * SLOPE for p, q in zip(xs, xs[1:])), f"{self.name}: edges of {label} are too close"
        for x in xs[1:-1]:
            v = 1 - v
            d += f"H{round(x - SLOPE, 1)}L{round(x + SLOPE, 1)} {lev(v)}"
        self.o.append(f'<path class="{cls}" d="{d}H{self.x(self.t1)}"/>')

    def bus(self, label, parts):
        """parts: (from, to, kind, text); kind: 'stable', 'changing' or 'unknown' (undecided)."""
        y = self._row(label)
        joins = [False, *(p[2] == q[2] == "stable" and p[1] == q[0] for p, q in zip(parts, parts[1:])), False]
        for i, (a, b, kind, s) in enumerate(parts, 1):
            xa, xb = self.x(a), self.x(b)
            cross = joins[i - 1]      # one value directly after another: draw an X
            assert width(s) <= xb - xa - SLOPE * (cross + joins[i]), f"{self.name}: '{s}' does not fit into {label} from {a} to {b}"
            if kind == "stable":
                p = round(xa + SLOPE, 1) if cross else xa
                q = round(xb - SLOPE, 1) if joins[i] else xb
                self.line(p, y, q, y, "wave"); self.line(p, y + AMP, q, y + AMP, "wave")
                if cross:
                    o = round(xa - SLOPE, 1)
                    self.line(o, y, p, y + AMP, "wave"); self.line(o, y + AMP, p, y, "wave")
            else:
                self.o.append(f'<rect class="{kind}" x="{xa}" y="{y}" width="{round(xb - xa, 1)}" height="{AMP}"/>')
            if s:
                self.text(round((xa + xb) / 2, 1), y + AMP / 2 + 5, s, "middle", "lab" if kind == "stable" else "")
            if a > self.t0 and not cross:
                self.line(xa, y, xa, y + AMP, "wave")
            if kind == "stable" and b < (parts[i][0] if i < len(parts) else self.t1):      # nothing follows: close the box
                self.line(xb, y, xb, y + AMP, "wave")

    def lane(self, label, parts):
        """Swimlane of a task, thread, CPU, interrupt or device. parts: (from, to, kind, text).

        kind: 'run' (grey) or 'wait' (empty box: ready, blocked or queued). Idle time is only the thin line.
        """
        y = self._row(label)
        self.lanes[label] = parts
        self.line(n(self.x(self.t0)), n(y + AMP), n(self.x(self.t1)), n(y + AMP), "axis")
        for a, b, kind, s in parts:
            x, w = self.x(a), self.x(b) - self.x(a)
            assert width(s) <= w - 4, f"{self.name}: '{s}' does not fit into {label} from {a} to {b}"
            for cls in ("blank", {"run": "bar", "wait": "wave"}[kind]):
                self.o.append(f'<rect class="{cls}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{AMP}"/>')
            if s:
                self.text(n(x + w / 2), n(y + AMP / 2 + 5), s)

    def message(self, a, t, b, u, s="", side="right"):
        """Arrow from row a at time t to row b at time u, with its text beside it. Draw both rows first.

        It touches the box of a lane, or the line of a lane that is idle at that time.
        """
        down = self.rows[b] > self.rows[a]
        idle = lambda row, at: row in self.lanes and not any(v[0] <= at <= v[1] for v in self.lanes[row])
        p = self.x(t), self.rows[a] + (AMP if down or idle(a, t) else 0)
        q = self.x(u), self.rows[b] + (AMP if not down or idle(b, u) else 0)
        e = Fig._back(p, q)
        self.line(n(p[0]), n(p[1]), n(e[0]), n(e[1]), "wave")
        self.o.append(tip(*q, q[0] - p[0], q[1] - p[1]))
        if s:
            y = self.rows[a] + (AMP + 18 if down else -18)
            x = p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
            far = 8 + 6 * abs((q[0] - p[0]) / (q[1] - p[1]))      # further away from a flat arrow
            self.text(n(x + (far if side == "right" else -far)), n(y + 5), s, "start" if side == "right" else "end", "lab")

    def event(self, label, t, s=""):
        """Dot on the line of a lane: something happens at one moment. Its text stands above it."""
        x, y = self.x(t), self.rows[label] + AMP
        self.o.append(f'<circle class="dot" cx="{n(x)}" cy="{n(y)}" r="4"/>')
        if s:
            self.text(n(x), n(y - 9), s, "middle", "lab")

    def shorten(self, t):
        """Two strokes on the time axis at t, where the scale is shortened. Needs ticks."""
        for d in (-3, 3):
            self.line(n(self.x(t) + d - 3), 37, n(self.x(t) + d + 3), 25, "axis")

    # annotations
    def guide(self, t, cls="guide"):
        """Vertical dashed line through all rows drawn so far."""
        self.o.insert(0, f'<line class="{cls}" x1="{self.x(t)}" y1="{self.top}" x2="{self.x(t)}" y2="{self.y - GAP + 2}"/>')

    def band(self, label, a, b, cls):
        """Interval behind one row. cls: 'window' (setup or hold time) or 'shade'."""
        y = self.rows[label]
        self.o.insert(0, f'<rect class="{cls}" x="{self.x(a)}" y="{y - 5}" width="{round(self.x(b) - self.x(a), 1)}" height="{AMP + 10}"/>')

    def span(self, a, b, s, cls="dimline", side=None):
        """Dimension line with end bars, and arrows if there is room, in its own strip below the last row. side: None, 'left' or 'right'."""
        self.free = 0
        y, xa, xb = self.y - 4, self.x(a), self.x(b)
        self.line(xa, y, xb, y, cls)
        for v in (xa, xb):
            self.line(v, y - 5, v, y + 5, cls)
        if xb - xa >= 36:
            self.o += [tip(xa, y, -1, 0), tip(xb, y, 1, 0)]
        if side == "right":
            self.text(xb + 8, y + 5, s, "start", "num")
        elif side == "left":
            self.text(xa - 8, y + 5, s, "end", "num")
        else:
            self.text(round((xa + xb) / 2, 1), y - 8, s, "middle", "num")

    def strip(self, h=26):
        """Move down, to make room for the next span or note."""
        self.y += h
        self.free = 0

    def note(self, t, s, anchor="middle", cls=""):
        self.free = 0
        self.text(self.x(t), self.y, s, anchor, cls)
        self.y += 20

    def svg(self):
        h = round(self.y + 8 - self.free)
        body = "\n".join(self.o)
        return (f'<svg class="dia" viewBox="0 0 {self.width} {h}" role="img" aria-labelledby="{self.name}-t {self.name}-d" xmlns="http://www.w3.org/2000/svg">\n'
                f'<title id="{self.name}-t">{escape(self.title)}</title>\n<desc id="{self.name}-d">{escape(self.desc)}</desc>\n{body}\n</svg>\n')


PAD, LINE = 8, 18      # margin around the drawing; distance between two lines of text


def n(v):
    return f"{round(v, 1):g}"


class Fig:
    """Plot, block diagram, state machine, circuit or sketch, in pixels, y down, at most 760 wide.

    svg() cuts the picture to its contents, so all margins are equal.
    """
    def __init__(self):
        self.o, self.xs, self.ys = [], [], []

    def _see(self, *pts):
        self.xs += [p[0] for p in pts]
        self.ys += [p[1] for p in pts]

    # lines and shapes
    def line(self, *pts, cls="wave", arrow=""):
        """Straight pieces through pts. arrow: '', 'end' or 'both'."""
        self._see(*pts)
        pts = [tuple(p) for p in pts]
        heads = []
        if arrow:
            (a, b), (c, d) = pts[-2:]
            heads.append(tip(c, d, c - a, d - b))
            pts[-1] = self._back((a, b), (c, d))
        if arrow == "both":
            (a, b), (c, d) = pts[1], pts[0]
            heads.append(tip(c, d, c - a, d - b))
            pts[0] = self._back((a, b), (c, d))
        self.o.append(f'<path class="{cls}" fill="none" d="M ' + " L ".join(f"{n(x)} {n(y)}" for x, y in pts) + '"/>')
        self.o += heads

    @staticmethod
    def _back(a, b, by=6):
        """The point `by` px before b, so that the line does not show beside the arrowhead."""
        d = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5
        return b[0] - (b[0] - a[0]) * by / d, b[1] - (b[1] - a[1]) * by / d

    def path(self, d, cls="wave"):
        """SVG path with absolute M, L, H, V, C, A and Z only."""
        x = y = 0
        for c, a in re.findall(r"([MLHVCAZ])([^MLHVCAZ]*)", d):
            v = [float(k) for k in re.findall(r"-?[\d.]+", a)]
            if c == "H":
                x = v[-1]
            elif c == "V":
                y = v[-1]
            elif v:
                x, y = v[-2:]
            self._see((x, y))
        self.o.append(f'<path class="{cls}" d="{d}"/>')

    def bend(self, a, c1, c2, b, arrow=True):
        """Curved arrow from a to b with two control points, for example in a state diagram."""
        e = self._back(c2, b) if arrow else b
        self.path("M " + n(a[0]) + " " + n(a[1]) + " C " + " ".join(n(v) for p in (c1, c2, e) for v in p))
        self._see(*[tuple(.125 * a[i] + .375 * c1[i] + .375 * c2[i] + .125 * b[i] for i in (0, 1))])
        if arrow:
            self.o.append(tip(*b, b[0] - c2[0], b[1] - c2[1]))

    def rect(self, x, y, w, h, cls="wave", rx=0):
        self._see((x, y), (x + w, y + h))
        self.o.append(f'<rect class="{cls}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{rx}"' if rx else "") + "/>")

    def circle(self, x, y, r, cls="wave"):
        self._see((x - r, y - r), (x + r, y + r))
        self.o.append(f'<circle class="{cls}" cx="{n(x)}" cy="{n(y)}" r="{n(r)}"/>')

    def dot(self, x, y, r=3):
        """Joined wires: r = 3. Data points: r = 4."""
        self.circle(x, y, r, "dot")

    # text
    def text(self, x, y, s, anchor="middle", cls="", turn=False):
        w = len(re.sub(r"\{([^_}]+)_([^}]+)\}", r"\1\2", s)) * (6.4 if "small" in cls else 7.4)
        if turn:
            self._see((x - 11, y - w / 2), (x + 5, y + w / 2))
        else:
            left = x - {"start": 0, "middle": w / 2, "end": w}[anchor]
            self._see((left, y - 12), (left + w, y + 4))
        c = f' class="{cls}"' if cls else ""
        t = f' transform="rotate(-90 {n(x)} {n(y)})"' if turn else ""
        self.o.append(f'<text{c} x="{n(x)}" y="{n(y)}" text-anchor="{anchor}"{t}>{rich(s)}</text>')

    def box(self, x, y, w, h, *lines, cls="wave", name=False):
        """Box with centred lines of text. name=True: the first line is a bold name."""
        self.rect(x, y, w, h, cls)
        top = y + h / 2 + 5 - (len(lines) - 1) * LINE / 2
        for i, s in enumerate(lines):
            self.text(x + w / 2, top + i * LINE, s, cls="name" if name and i == 0 else "")

    def state(self, x, y, name, *lines, r=36):
        """State of a state machine. For a longer name, give a larger r here and the same r to rim."""
        assert width(name) <= 2 * r - 6, f"'{name}' is wider than its circle: use r={math.ceil(width(name) / 2 + 3)} or more, also in rim"
        self.circle(x, y, r)
        top = y + 5 - len(lines) * 8
        self.text(x, top, name, cls="name")
        for i, s in enumerate(lines):
            self.text(x, top + 17 + 15 * i, s, cls="small")

    def rim(self, x, y, angle, r=36):
        """Point on the circle of a state, for bend and line. angle: 0 right, 90 down, 180 left, -90 up."""
        return x + r * math.cos(math.radians(angle)), y + r * math.sin(math.radians(angle))

    # registers and memory
    def fields(self, x, y, w, parts, h=34):
        """Row of bit fields, highest bit first. parts: (number of bits, name, class). Bit numbers stand above.

        class: 'wave' (default) or 'bar' (grey), for reserved bits.
        """
        total = sum(p[0] for p in parts)
        high = total - 1
        for bits, name, *cls in parts:
            v = w * bits / total
            self.box(x, y, v, h, name, cls=cls[0] if cls else "wave")
            if bits == 1:
                self.text(x + v / 2, y - 7, f"{high}", cls="small")
            else:
                self.text(x + 3, y - 7, f"{high}", "start", "small")
                self.text(x + v - 3, y - 7, f"{high - bits + 1}", "end", "small")
            x += v
            high -= bits

    def memory(self, x, y, w, parts, last=""):
        """Memory map or stack. parts, from the top: (height, name, address of its top edge, class).

        class: 'wave' (default) or 'bar' (grey). last: the address of the bottom edge.
        """
        for h, name, address, *cls in parts:
            self.box(x, y, w, h, name, cls=cls[0] if cls else "wave")
            self.text(x - 8, y + 5, address, "end", "num")
            y += h
        if last:
            self.text(x - 8, y + 5, last, "end", "num")

    def span(self, x0, x1, y, s):
        """Horizontal dimension line with end bars, and its text above."""
        for x in (x0, x1):
            self.line((x, y - 5), (x, y + 5), cls="dimline")
        self.line((x0, y), (x1, y), cls="dimline", arrow="both" if x1 - x0 >= 36 else "")
        self.text((x0 + x1) / 2, y - 9, s, cls="num")

    # plots
    def axes(self, x0, x1, y0, y1, xt=(), yt=(), xl="", yl="", grid="xy"):
        """Plot frame. y0 is the bottom and y1 the top. xt, yt: ticks as (pixel, label)."""
        for p, _ in xt:
            if "x" in grid and p != x0:
                self.line((p, y0), (p, y1), cls="grid")
        for p, _ in yt:
            if "y" in grid and p != y0:
                self.line((x0, p), (x1, p), cls="grid")
        self.line((x0, y1), (x0, y0), (x1, y0))
        for p, s in xt:
            self.line((p, y0), (p, y0 + 5), cls="axis")
            self.text(p, y0 + 21, s, cls="num")
        for p, s in yt:
            self.line((x0 - 5, p), (x0, p), cls="axis")
            self.text(x0 - 10, p + 5, s, "end", "num")
        if xl:
            self.text((x0 + x1) / 2, y0 + (45 if xt else 25), xl)
        if yl:
            w = max((len(s) for _, s in yt), default=0) * 7.4
            self.text(x0 - 10 - w - (12 if yt else 4), (y0 + y1) / 2, yl, turn=True)

    def smooth(self, pts, cls="wave"):
        """Smooth curve through data points that never swings past them (monotone cubic)."""
        k = [(q[1] - p[1]) / (q[0] - p[0]) for p, q in zip(pts, pts[1:])]
        m = [k[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(k, k[1:])] + [k[-1]]
        d = f"M {n(pts[0][0])} {n(pts[0][1])}"
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            h = (q[0] - p[0]) / 3
            d += f" C {n(p[0] + h)} {n(p[1] + m[i] * h)} {n(q[0] - h)} {n(q[1] - m[i + 1] * h)} {n(q[0])} {n(q[1])}"
        self.path(d, cls)

    def lab(self, x, y, s, anchor="middle"):
        """Label inside a plot: it hides the grid behind it."""
        self.text(x, y, s, anchor, "lab")

    # waveforms that are not on an exact time scale
    def steps(self, x0, level, changes, x1, cls="wave"):
        """Level signal with sloped edges. changes: (x at the middle of the edge, new level)."""
        p = [(x0, level)]
        for x, v in changes:
            p += [(x - SLOPE, level), (x + SLOPE, v)]
            level = v
        self.line(*p, (x1, level), cls=cls)

    def time_axis(self, x0, x1, y, ticks, title):
        """Time axis above the waveforms, as in Wave."""
        self.line((x0, y), (x1, y), cls="axis")
        self.text(x0 - 12, y - 13, title, "end", "num")
        for p, s in ticks:
            self.line((p, y - 7), (p, y), cls="axis")
            self.text(p, y - 13, s, cls="num")

    # circuit symbols, 1.6 px lines, one size
    def resistor(self, x, y, upright=False):
        """Zigzag, 48 px long, around (x, y). Wires end 24 px from the centre."""
        p = ((-24, 0), (-20, -8), (-12, 8), (-4, -8), (4, 8), (12, -8), (20, 8), (24, 0))
        self.line(*[(x + b, y + a) if upright else (x + a, y + b) for a, b in p])

    def ground(self, x, y):
        for w, d in ((12, 0), (7.5, 5), (3, 10)):
            self.line((x - w, y + d), (x + w, y + d))

    def buffer(self, x, y, invert=False):
        """Triangle from x to x + 34 (43 with the inverting circle)."""
        self.path(f"M {x} {y - 20} L {x} {y + 20} L {x + 34} {y} Z")
        if invert:
            self.circle(x + 38.5, y, 4.5)

    def svg(self, title_desc, ident):
        x0, y0 = int(min(self.xs) - PAD), int(min(self.ys) - PAD)
        w, h = int(max(self.xs) + PAD + 1) - x0, int(max(self.ys) + PAD + 1) - y0
        assert w <= 780, f"{ident} is {w} px wide"
        self.min = round(w * 680 / 760)
        return (f'<svg class="dia" viewBox="{x0} {y0} {w} {h}" style="max-width:{w}px" role="img" '
                f'aria-labelledby="{ident}-t {ident}-d" xmlns="http://www.w3.org/2000/svg">\n{title_desc}\n' + "\n".join(self.o) + "\n</svg>")


class Seq(Fig):
    """Sequence diagram: who sends what to whom. Time runs down, not to scale. who: names from left to right."""

    def __init__(self, who, gap=170):
        super().__init__()
        self.at = {w: i * gap for i, w in enumerate(who)}
        self.y, self.last = 68, 32      # height of the next arrow, and of the last one
        self.busy, self.frames, self.back = {}, [], []
        for w, x in self.at.items():
            half = max(45, width(w) / 2 + 10)
            assert len(self.at) == 1 or 2 * half <= gap - 8, f"'{w}' is too long for gap={gap}"
            self.box(x - half, 0, 2 * half, 32, w, name=True)
        self.x0, self.x1 = min(self.xs) - 12, max(self.xs) + 12

    def _down(self, h):
        self.last = self.y
        self.y += h

    def _edge(self, who, side):
        return self.at[who] + (5 * side if who in self.busy else 0)

    def send(self, a, b, s, reply=False):
        """Arrow from a to b. reply=True: dashed, for an answer or a return value."""
        side = 1 if self.at[b] > self.at[a] else -1
        p, q = self._edge(a, side), self._edge(b, -side)
        assert width(s) <= abs(q - p) - 6, f"'{s}' is longer than its arrow: use a larger gap or fewer words"
        self.rect((p + q - width(s)) / 2 - 3, self.y - 20, width(s) + 6, 17, "blank")      # hides the line of a participant between a and b
        self.text((p + q) / 2, self.y - 7, s)
        self.line((p, self.y), (q, self.y), cls="wave second" if reply else "wave", arrow="end")
        self._down(36)

    def own(self, who, s):
        """Something that `who` does alone."""
        x, y = self._edge(who, 1), self.y
        self.line((x, y - 10), (x + 24, y - 10), (x + 24, y + 6), (x, y + 6), arrow="end")
        self.text(x + 32, y + 3, s, "start", "lab")
        self._down(40)

    def start(self, who):
        """Begin the narrow bar that shows `who` at work. Call it before the arrow that starts the work."""
        self.busy[who] = self.y

    def stop(self, who):
        """End the bar at the last arrow."""
        y = self.busy.pop(who)
        for cls in ("blank", "bar"):
            self.back.append(f'<rect class="{cls}" x="{n(self.at[who] - 5)}" y="{n(y)}" width="10" height="{n(max(self.last - y, 12))}"/>')

    def note(self, who, s):
        """Grey box on the line of one participant."""
        w = width(s) + 16
        for cls in ("blank", "shade"):
            self.rect(self.at[who] - w / 2, self.y - 17, w, 24, cls)
        self.text(self.at[who], self.y, s)
        self._down(40)

    def later(self, s):
        """Time passes: a dashed line across the whole figure with a text, such as '10 ms later'."""
        m, w = (self.x0 + self.x1) / 2, width(s) / 2 + 8
        self.rect(m - w, self.y - 14, 2 * w, 20, "blank")
        self.text(m, self.y, s)
        self.line((self.x0, self.y - 5), (m - w, self.y - 5), cls="guide")
        self.line((m + w, self.y - 5), (self.x1, self.y - 5), cls="guide")
        self._down(36)

    def _title(self, x, y, s):
        """Text of a frame. It hides the line of a participant behind it."""
        self.rect(x - 2, y - 14, width(s) + 4, 19, "blank")
        self.text(x, y, s, "start")

    def group(self, s):
        """Begin a dotted frame, such as 'repeat 3 times' or 'if the queue is full'. end() closes it."""
        d = 8 * len(self.frames)
        self.frames.append(self.y - 22)
        self._title(self.x0 - 8 + d, self.y - 5, s)
        self._down(34)

    def other(self, s):
        """The other case of a frame: a dashed line and its text."""
        d = 8 * (len(self.frames) - 1)
        self.line((self.x0 - 16 + d, self.y - 20), (self.x1 + 16 - d, self.y - 20), cls="guide")
        self._title(self.x0 - 8 + d, self.y - 3, s)
        self._down(36)

    def end(self):
        d, y = 8 * (len(self.frames) - 1), self.frames.pop()
        self.rect(self.x0 - 16 + d, y, self.x1 - self.x0 + 32 - 2 * d, self.y - 18 - y, "window")
        self.y += 10

    def svg(self, title_desc, ident):
        assert not self.busy and not self.frames, f"{ident}: a bar or a frame is not closed"
        y = self.y - 14
        self._see((0, y))
        self.o = [f'<line class="axis" x1="{n(x)}" y1="32" x2="{n(x)}" y2="{n(y)}"/>' for x in self.at.values()] + self.back + self.o
        return super().svg(title_desc, ident)


# ---------- figure list ----------

FIGURES = []


def figure(name, title, desc, caption):
    """@figure(...) def draw(f): f is a Fig."""
    def add(draw):
        FIGURES.append((name, title, desc, caption, draw, None))
        return draw
    return add


def waveform(name, title, desc, caption, scale, **options):
    """@waveform(...) def draw(w): w is a Wave with exact times."""
    def add(draw):
        FIGURES.append((name, title, desc, caption, draw, (scale, options)))
        return draw
    return add


def sequence(name, title, desc, caption, who, gap=170):
    """@sequence(...) def draw(s): s is a Seq."""
    def add(draw):
        FIGURES.append((name, title, desc, caption, draw, {"who": who, "gap": gap}))
        return draw
    return add


def render(entry):
    """One figure as (html, svg): an HTML fragment for a page, and the bare svg element."""
    name, title, desc, caption, draw, wave = entry
    assert re.fullmatch(r"[A-Za-z0-9_-]+", name), f"{name}: use only letters, digits, - and _ in a figure name"
    if isinstance(wave, tuple):
        w = Wave(name, title, desc, wave[0], **wave[1])
        draw(w)
        low, svg = 680 * w.width // 760, w.svg().rstrip()
    else:
        f = Seq(**wave) if wave else Fig()
        draw(f)
        svg = f.svg(f'<title id="{name}-t">{escape(title)}</title>\n<desc id="{name}-d">{escape(desc)}</desc>', name)
        low = f.min
    html = f'<figure class="diagram" style="--min:{low}px">\n{svg}\n<figcaption>{escape(caption)}</figcaption>\n</figure>\n'
    assert "\n\n" not in html, f"{name}: an empty line would end the HTML block in Markdown"
    return html, svg


def standalone(svg):
    """SVG file for an <img>: with its own style, black on white."""
    x, y, w, h = re.search(r'viewBox="([^"]+)"', svg)[1].split()
    css = "\n".join(l for l in CSS.read_text().splitlines() if l.startswith(".dia "))
    svg = re.sub(r' style="[^"]*"', "", svg, count=1).replace("<svg ", f'<svg width="{w}" height="{h}" style="color:#000;--figure-bg:#fff" ', 1)
    return svg.replace("</desc>", f'</desc>\n<style>\n{css}\n</style>\n<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff"/>', 1) + "\n"


def main(out, svg_files=True):
    """Draw all registered figures into the folder `out`: NAME.html, and NAME.svg if svg_files."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    names = [f[0] for f in FIGURES]
    assert len(set(names)) == len(names), "two figures have the same name"
    for entry in FIGURES:
        html, svg = render(entry)
        (out / f"{entry[0]}.html").write_text(html, encoding="utf-8")
        if svg_files:
            (out / f"{entry[0]}.svg").write_text(standalone(svg), encoding="utf-8")
    print(len(names), "figures drawn in", out)
