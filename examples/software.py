"""Software: layers, a pipeline with back pressure, a ring buffer, an index tree and a queueing delay."""
import math

from plainfig import figure


@figure("service-layers", "Layers of a service",
        "Three layers in one process, from top to bottom. Entry points: web API, command line, timer jobs. Business rules: orders, stock, invoices. "
        "Clients: database client, broker client, mail client. Each layer calls the one below it. All three use the shared code: log, settings, metrics. "
        "Each client talks over the network to its own system: database, message broker, mail server.",
        "Calls go down one layer at a time, never up, so a new kind of database should change only the clients. "
        "Every layer may use the shared code on the right. Dashed: messages over the network to other systems.")
def _(f):
    left, w, h, gap, pitch = 130, 130, 40, 16, 104
    right = left + 3 * w + 3 * gap
    mid = [left + i * (w + gap) + w / 2 for i in range(3)]
    layers = [(("Entry", "points"), ("Web API", "Command line", "Timer jobs")),
              (("Business", "rules"), ("Orders", "Stock", "Invoices")),
              (("Clients",), ("Database client", "Broker client", "Mail client"))]
    side = right + 50
    for i, (names, parts) in enumerate(layers):
        y = i * pitch
        f.rect(0, y, right, h + 2 * gap)
        for k, s in enumerate(names):
            f.text(gap, y + gap + h / 2 + 5 + 18 * k - 9 * (len(names) - 1), s, "start", "name")
        for x, s in zip(mid, parts):
            f.box(x - w / 2, y + gap, w, h, s)
        f.line((right, y + gap + h / 2), (side, y + gap + h / 2), arrow="end")
        if i:
            f.line((mid[1], y - pitch + h + 2 * gap), (mid[1], y), arrow="end")
            f.text(mid[1] + 12, y - (pitch - h - 2 * gap) / 2 + 5, "calls", "start")
    bottom = 2 * pitch + h + 2 * gap
    f.box(side, 0, 110, bottom, "Shared code", "log", "settings", "metrics", name=True)
    y = bottom + 48
    f.text(gap, y + h / 2 - 4, "Other", "start", "name")
    f.text(gap, y + h / 2 + 14, "systems", "start", "name")
    for x, s in zip(mid, ("Database", "Message broker", "Mail server")):
        f.box(x - w / 2, y, w, h, s)
        f.line((x, bottom - gap), (x, y), cls="wave second", arrow="both")


SLOTS, PAUSE, RESUME = 8, 6, 2


@figure("back-pressure", "Pipeline with back pressure",
        f"A reader puts records into a queue with {SLOTS} slots. Three workers take records from it and pass results to one writer. "
        f"{PAUSE} slots are full and {SLOTS - PAUSE} are empty. The queue tells the reader to pause when {PAUSE} slots are full and to resume when only {RESUME} are full.",
        f"Grey: full slots, the oldest record on the right. The queue has just reached {PAUSE} records, so it stops the reader. The {SLOTS - PAUSE} empty slots take records that are already on the way. "
        f"The reader goes on when only {RESUME} are left. Solid arrows: data. Dashed: control. Illustrative numbers.")
def _(f):
    y, q, s = 110, 178, 28
    end = q + SLOTS * s
    f.box(0, y - 28, 100, 56, "Reader", name=True)
    f.line((100, y), (q, y), arrow="end")
    f.text(139, y - 10, "records")
    for i in range(SLOTS):
        f.rect(q + i * s, y - 20, s, 40, "bar" if i >= SLOTS - PAUSE else "wave")
    f.text(q + SLOTS * s / 2 + 12, y - 32, "Queue", "start", "name")
    # levels, counted from the exit on the right
    for full, word in ((PAUSE, "pause"), (RESUME, "resume")):
        x = end - full * s
        f.line((x, y + 20), (x, y + 38), cls="axis")
        f.text(x, y + 54, f"{word} at {full}")
    # control
    f.line((q + SLOTS * s / 2, y - 20), (q + SLOTS * s / 2, y - 78), (50, y - 78), (50, y - 28), cls="wave second", arrow="end")
    f.text(170, y - 88, "pause / resume")
    # workers
    a, b, w = end + 30, 648, 90
    wx = a + 30
    f.line((end, y), (a, y))
    f.dot(a, y)
    f.line((a, y - 70), (a, y + 70))
    f.line((wx + w + 30, y - 70), (wx + w + 30, y + 70))
    for i, d in enumerate((-70, 0, 70), 1):
        f.box(wx, y + d - 20, w, 40, f"Worker {i}", name=True)
        f.line((a, y + d), (wx, y + d), arrow="end")
        f.line((wx + w, y + d), (wx + w + 30, y + d))
    f.dot(wx + w + 30, y)
    f.line((wx + w + 30, y), (b, y), arrow="end")
    f.box(b, y - 28, 90, 56, "Writer", name=True)


SIZE, HEAD, TAIL = 8, 3, 6      # head: next slot to write; tail: next slot to read
FULL = [(TAIL + i) % SIZE for i in range((HEAD - TAIL) % SIZE)]
assert FULL == [6, 7, 0, 1, 2]


@figure("ring-buffer", "Ring buffer",
        f"A buffer with {SIZE} slots, drawn as a ring and as it lies in memory. Tail is {TAIL} and head is {HEAD}. "
        f"Slots {', '.join(map(str, FULL))} are full, from the oldest to the newest. Slots 3, 4 and 5 are empty.",
        f"Grey: the full slots {', '.join(map(str, FULL))}, oldest first. Tail is the next slot to read, head the next slot to write. After slot {SIZE - 1} comes slot 0. "
        "The buffer is empty when head = tail. It counts as full with one slot still free, because otherwise full would look like empty.")
def _(f):
    cx, cy, r, R = 150, 150, 62, 112

    def at(radius, slot):      # slot 0 begins at the top, clockwise; whole numbers are borders
        a = math.radians(360 * slot / SIZE - 90)
        return cx + radius * math.cos(a), cy + radius * math.sin(a)

    for i in range(SIZE):
        (a, b), (c, d), (e, g), (h, k) = at(R, i), at(R, i + 1), at(r, i + 1), at(r, i)
        f.path(f"M {a:.1f} {b:.1f} A {R} {R} 0 0 1 {c:.1f} {d:.1f} L {e:.1f} {g:.1f} A {r} {r} 0 0 0 {h:.1f} {k:.1f} Z", "bar" if i in FULL else "wave")
        x, y = at((r + R) / 2, i + .5)
        f.text(x, y + 5, str(i), cls="num")
    for slot, name, anchor, dx in ((TAIL, "tail", "end", -4), (HEAD, "head", "start", 4)):
        p, q = at(R + 36, slot + .5), at(R, slot + .5)
        f.line(p, q, arrow="end")
        f.text(p[0] + dx, p[1] + 5, f"{name} = {slot}", anchor, "name")
    # the same slots in memory
    x0, w, y = 370, 42, 122
    f.text(x0 + SIZE * w / 2, y - 22, "The same buffer in memory")
    for i in range(SIZE):
        f.box(x0 + i * w, y, w, 40, str(i), cls="bar" if i in FULL else "wave")
    for slot, name in ((TAIL, "tail"), (HEAD, "head")):
        x = x0 + (slot + .5) * w
        f.line((x, y + 76), (x, y + 40), arrow="end")
        f.text(x, y + 92, name, cls="name")


LEAVES = [(5, 12), (20, 28), (35, 41), (50, 58), (65, 72), (80, 93)]
INNER = [(20, 35), (65, 80)]
ROOT, KEY = (50,), 72
for n_, keys in enumerate(INNER):      # a separator is the first key of the leaf on its right
    assert keys == tuple(leaf[0] for leaf in LEAVES[3 * n_ + 1:3 * n_ + 3])
assert ROOT[0] == LEAVES[3][0]


@figure("index-tree", "Search in an index tree",
        "A tree with three levels. The root holds 50. The inner nodes hold 20, 35 and 65, 80. The leaves hold 5, 12; 20, 28; 35, 41; 50, 58; 65, 72; 80, 93. "
        "Each leaf points to the next one. The search for 72 goes from the root to the node 65, 80 and to the leaf 65, 72.",
        f"Grey: the nodes read to find {KEY}. {KEY} is not below 50, so go right. It lies between 65 and 80, so take the middle. "
        "Keys equal to a separator are on its right. The dashed arrows link the leaves, so a range is read without going up again.")
def _(f):
    k, p, h, cell, gap = 40, 18, 32, 44, 30      # widths of a key and a pointer, height, leaf cell, space between leaves
    leaf = [68 + i * (2 * cell + gap) + cell for i in range(6)]
    y = (0, 92, 184)

    def node(x, top, keys, cls):
        """Pointers and keys take turns. Gives back the x of the pointers."""
        w = len(keys) * k + (len(keys) + 1) * p
        x -= w / 2
        f.rect(x, top, w, h, cls)
        out = []
        for i in range(len(keys) + 1):
            out.append(x + i * (k + p) + p / 2)
            f.dot(out[-1], top + h / 2)
            if i < len(keys):
                a = x + i * (k + p) + p
                f.line((a, top), (a, top + h), cls="axis")
                f.line((a + k, top), (a + k, top + h), cls="axis")
                f.text(a + k / 2, top + h / 2 + 5, str(keys[i]), cls="num")
        return out

    centre = [leaf[1], leaf[4]]
    for x, to in zip(node((leaf[0] + leaf[5]) / 2, y[0], ROOT, "bar"), centre):
        f.line((x, y[0] + h / 2), (x, y[0] + h + 22), (to, y[0] + h + 22), (to, y[1]), arrow="end")
    for i, keys in enumerate(INNER):
        ptr = node(centre[i], y[1], keys, "bar" if i == 1 else "wave")
        for j, x in enumerate(ptr):
            to, m = leaf[3 * i + j], y[1] + h + 30
            f.line(*([(x, y[1] + h / 2), (to, y[2])] if j == 1 else [(x, y[1] + h / 2), (x, m), (to, m), (to, y[2])]), arrow="end")
    for i, (x, keys) in enumerate(zip(leaf, LEAVES)):
        f.rect(x - cell, y[2], 2 * cell, h, "bar" if KEY in keys else "wave")
        f.line((x, y[2]), (x, y[2] + h), cls="axis")
        for d, s in zip((-cell / 2, cell / 2), keys):
            f.text(x + d, y[2] + h / 2 + 5, str(s), cls="num")
        if i < 5:
            f.line((x + cell, y[2] + h / 2), (x + cell + gap, y[2] + h / 2), cls="wave second", arrow="end")
    for top, s in zip(y, ("Root", "Inner nodes", "Leaves")):
        f.text(0, top + h / 2 + 5, s, "start", "name")


SERVICE = 10      # ms


def varying(load):
    """Mean time in the system, exponential service times: S / (1 - load)."""
    return SERVICE / (1 - load)


def fixed(load):
    """Mean time in the system, all service times equal: S + S load / (2 (1 - load))."""
    return SERVICE + SERVICE * load / (2 * (1 - load))


@figure("queueing-delay", "Response time and load",
        f"Mean response time of one server against its load. Every request needs {SERVICE} ms of work on average. "
        f"With varying work the response time is {varying(.5):.0f} ms at 50% load, {varying(.8):.0f} ms at 80% and {varying(.9):.0f} ms at 90%. "
        f"With equal work it is {fixed(.5):.0f} ms at 50%, {fixed(.8):.0f} ms at 80% and {fixed(.9):.0f} ms at 90%.",
        f"Each request needs {SERVICE} ms of work on average, the rest is waiting. From 80% to 90% load the response time doubles when the work varies (solid). "
        "Dashed: all requests need equal work. Calculated for one server with Poisson arrivals, and exponential service times for the solid curve. Illustrative values.")
def _(f):
    X, Y = lambda load: 90 + 560 * load, lambda ms: 300 - 1.25 * ms
    f.axes(X(0), X(1), Y(0), Y(200), [(X(v / 100), f"{v}") for v in range(0, 101, 20)], [(Y(v), f"{v}") for v in range(0, 201, 50)],
           "Load of the server (%)", "Mean response time (ms)")
    for curve, cls in ((varying, "wave"), (fixed, "wave second")):
        f.line(*[(X(v / 200), Y(curve(v / 200))) for v in range(0, 191)], cls=cls)
        f.dot(X(.9), Y(curve(.9)), 4)
    f.dot(X(.8), Y(varying(.8)), 4)
    f.lab(X(.8) - 10, Y(varying(.8)) - 8, f"{varying(.8):.0f} ms", "end")
    f.lab(X(.9) - 10, Y(varying(.9)) - 8, f"{varying(.9):.0f} ms", "end")
    f.lab(X(.9) + 8, Y(fixed(.9)) + 17, f"{fixed(.9):.0f} ms", "start")
    f.lab(X(1 - SERVICE / 175) - 10, Y(175) + 5, "work varies", "end")
    f.lab(X(.95) + 10, Y(fixed(.95)) + 5, "equal work", "start")
