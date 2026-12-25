"""Circuit symbols for plainfig.Fig, in the same 1.6 px lines. Python 3 standard library only.

    from plainfig import figure, main
    from symbols import capacitor, nmos

    @figure("bypass", "Title", "Description.", "Caption.")
    def _(f):
        capacitor(f, 60, 60, upright=True)      # connect wires at (60, 36) and (60, 84)
        f.text(80, 65, "{C_1} 100 nF", "start")

End every wire exactly at a connection point. Fig itself has resistor, ground and buffer.

Two-terminal parts and transistors have their centre at (x, y). Gates and the flip-flop start at their
left edge x, like Fig.buffer, with the signal at height y.

    capacitor, inductor, diode, switch   (x - 24, y) and (x + 24, y); upright: (x, y - 24) and (x, y + 24)
    source                               plus (x, y - 24), minus (x, y + 24)
    nmos                                 gate (x - 40, y), drain (x, y - 24), source (x, y + 24)
    pmos                                 gate (x - 40, y), source (x, y - 24), drain (x, y + 24)
    supply                               (x, y), from below
    and_gate, or_gate                    inputs (x, y - 10) and (x, y + 10), output (x + 40, y)
    xor_gate                             inputs (x, y - 10) and (x, y + 10), output (x + 47, y)
    flipflop                             D (x, y), clock (x, y + 36), Q (x + 64, y)

With invert=True the output of a gate is 9 px further right.
Room for labels: write beside an upright part at x + 20, beside a source at x - 28 or x + 28, and
above a horizontal part at y - 18.
"""


def _put(x, y, upright):
    """Map a point along (a) and across (b) the part to the picture, as Fig.resistor does."""
    return lambda *pts: [(x + b, y + a) if upright else (x + a, y + b) for a, b in pts]


def _num(*v):
    return " ".join(f"{round(k, 1):g}" for k in v)


# ---------- two terminals ----------

def capacitor(f, x, y, upright=False):
    """Two plates, 8 px apart."""
    p = _put(x, y, upright)
    for s in (-1, 1):
        f.line(*p((24 * s, 0), (4 * s, 0)))
        f.line(*p((4 * s, -12), (4 * s, 12)))


def inductor(f, x, y, upright=False):
    """Four half circles, above the wire or, upright, to the right of it."""
    p = _put(x, y, upright)
    side = 1 if upright else -1
    (a, b), = p((-24, 0))
    d = f"M {_num(a, b)}"
    (a, b), = p((-20, 0))
    d += f" L {_num(a, b)}"
    for k in range(-20, 20, 10):
        for q in p((k + 5, 5 * side), (k + 10, 0)):
            d += f" A 5 5 0 0 1 {_num(*q)}"
    (a, b), = p((24, 0))
    f.path(d + f" L {_num(a, b)}")


def diode(f, x, y, upright=False, flip=False):
    """Current flows to the right or, upright, down. flip=True: to the left or up."""
    p, s = _put(x, y, upright), -1 if flip else 1
    f.line(*p((-24 * s, 0), (-8 * s, 0)))
    (a, b), (c, d), (e, g) = p((-8 * s, -10), (-8 * s, 10), (8 * s, 0))
    f.path(f"M {_num(a, b)} L {_num(c, d)} L {_num(e, g)} Z")
    f.line(*p((8 * s, -10), (8 * s, 10)))
    f.line(*p((8 * s, 0), (24 * s, 0)))


def switch(f, x, y, upright=False, closed=False):
    """Single contact. The open blade points up or, upright, to the left."""
    p = _put(x, y, upright)
    for s in (-1, 1):
        f.line(*p((24 * s, 0), (17 * s, 0)))
        f.circle(*p((14 * s, 0))[0], 3)
    f.line(*p((-11, 0), (11, 0)) if closed else p((-11.4, -1.5), (12, -14)))


def source(f, x, y):
    """Voltage source, always upright, plus at the top."""
    f.line((x, y - 24), (x, y - 16))
    f.circle(x, y, 16)
    f.line((x, y + 16), (x, y + 24))
    f.line((x - 4, y - 7), (x + 4, y - 7))
    f.line((x, y - 11), (x, y - 3))
    f.line((x - 4, y + 7), (x + 4, y + 7))


def supply(f, x, y, label):
    """Supply rail: a bar with its label above."""
    f.line((x - 12, y), (x + 12, y))
    f.text(x, y - 11, label)


# ---------- transistors ----------

def _mos(f, x, y, gate_end):
    f.line((x, y - 24), (x, y - 10), (x - 16, y - 10))
    f.line((x, y + 24), (x, y + 10), (x - 16, y + 10))
    f.line((x - 16, y - 15), (x - 16, y + 15))
    f.line((x - 22, y - 11), (x - 22, y + 11))
    f.line((x - 40, y), (gate_end, y))


def nmos(f, x, y):
    """N-channel MOSFET, without the body connection. The source is at the bottom."""
    _mos(f, x, y, x - 22)


def pmos(f, x, y):
    """P-channel MOSFET, with a circle at the gate. The source is at the top."""
    _mos(f, x, y, x - 31)
    f.circle(x - 26.5, y, 4.5)


# ---------- logic ----------

def _out(f, x, y, invert):
    if invert:
        f.circle(x + 4.5, y, 4.5)


def and_gate(f, x, y, invert=False):
    """AND, or NAND with invert=True."""
    f.path(f"M {_num(x, y - 20)} L {_num(x + 20, y - 20)} A 20 20 0 0 1 {_num(x + 40, y)} "
           f"A 20 20 0 0 1 {_num(x + 20, y + 20)} L {_num(x, y + 20)} Z")
    _out(f, x + 40, y, invert)


BACK = "A 36.3 36.3 0 0"      # back of OR and XOR: 6 px deep in the middle, 4.6 px at the inputs


def _or(f, x, y):
    f.path(f"M {_num(x, y - 20)} L {_num(x + 10, y - 20)} A 32.5 32.5 0 0 1 {_num(x + 40, y)} "
           f"A 32.5 32.5 0 0 1 {_num(x + 10, y + 20)} L {_num(x, y + 20)} {BACK} 0 {_num(x, y - 20)} Z")


def _inputs(f, x, y):
    for v in (y - 10, y + 10):
        f.line((x, v), (x + 4.6, v))


def or_gate(f, x, y, invert=False):
    """OR, or NOR with invert=True."""
    _inputs(f, x, y)
    _or(f, x, y)
    _out(f, x + 40, y, invert)


def xor_gate(f, x, y, invert=False):
    """XOR, or XNOR with invert=True."""
    _inputs(f, x, y)
    f.path(f"M {_num(x, y + 20)} {BACK} 0 {_num(x, y - 20)}")
    _or(f, x + 7, y)
    _out(f, x + 47, y, invert)


def flipflop(f, x, y, name=""):
    """D flip-flop for the rising clock edge, 64 px wide and 76 px high, with its bold name above."""
    f.rect(x, y - 20, 64, 76)
    f.text(x + 8, y + 5, "D", "start")
    f.text(x + 56, y + 5, "Q", "end")
    f.line((x, y + 29), (x + 11, y + 36), (x, y + 43))
    if name:
        f.text(x + 32, y - 30, name, cls="name")
