"""Who runs when: swimlanes on a real time axis."""
from plainfig import waveform


@waveform("interrupt-latency", "An interrupt wakes a task", "The device raises its interrupt at 10 µs. The handler runs from 12 to 16 µs and wakes the driver task. The scheduler needs until 20 µs to start it, and the driver task runs from 20 to 34 µs. "
          "The logger task runs from 0 to 12 µs, waits, and runs again from 34 to 50 µs.",
          "The driver task starts 10 µs after the interrupt. From 16 to 20 µs the scheduler switches tasks. Grey: running. Empty box: ready, but not running. Illustrative values, to scale.",
          scale=[(0, 0), (50, 620)], unit="µs", ticks=[0, 10, 12, 16, 20, 34, 50])
def _(w):
    w.lane("Device", [])
    w.event("Device", 10, "data ready")
    w.lane("Handler", [(12, 16, "run", "ISR")])
    w.lane("Driver task", [(16, 20, "wait", ""), (20, 34, "run", "read data")])
    w.lane("Logger task", [(0, 12, "run", "write log"), (12, 34, "wait", "ready"), (34, 50, "run", "write log")])
    w.message("Device", 10, "Handler", 12, "interrupt")
    w.message("Handler", 16, "Driver task", 16, "wake")
    w.guide(10, start="Device")
    w.guide(12, start="Handler")
    w.guide(20)
    w.guide(34)
    w.span(10, 20, "10 µs")


# ---------- three tasks and one lock ----------

# name: (priority, start time, [(ms of work, needs the lock), ...])
TASKS = {"High": (3, 5, [(2, False), (3, True), (2, False)]),
         "Medium": (2, 8, [(12, False)]),
         "Low": (1, 0, [(2, False), (6, True), (2, False)])}


def schedule(inherit):
    """One CPU, steps of 1 ms: the ready task with the highest priority runs. Returns {task: parts} and the parts of the lock.

    inherit: the owner of the lock gets the priority of the highest task that waits for the lock.
    """
    todo = {k: [lock for ms, lock in work for _ in range(ms)] for k, (_, _, work) in TASKS.items()}
    rows, owner, t = {k: [] for k in ("Lock", *TASKS)}, None, 0

    def add(row, kind, text):
        if rows[row] and rows[row][-1][1:] == (t, kind, text):
            rows[row][-1] = (rows[row][-1][0], t + 1, kind, text)
        else:
            rows[row].append((t, t + 1, kind, text))

    while any(todo.values()):
        active = [k for k in TASKS if todo[k] and TASKS[k][1] <= t]
        blocked = [k for k in active if todo[k][0] and owner not in (None, k)]
        rank = {k: TASKS[k][0] for k in active}
        raised = inherit and blocked and max(rank[k] for k in blocked) > rank[owner]
        if raised:
            rank[owner] = max(rank[k] for k in blocked)
        now = max((k for k in active if k not in blocked), key=rank.get)
        if todo[now][0]:
            owner = now
        for k in active:
            if k == now:
                add(k, "run", "as High" if raised else "")
            else:
                add(k, "wait red" if k in blocked else "wait", "waits for the lock" if k in blocked else "ready")
        add("Lock", "stable", owner or "free")
        todo[now].pop(0)
        if owner == now and not (todo[now] and todo[now][0]):
            owner = None
        t += 1
    return rows


def draw_tasks(w, rows):
    for k in TASKS:
        w.lane(k, [(a, b, kind, s if len(s) * 7.4 < w.x(b) - w.x(a) - 8 else "") for a, b, kind, s in rows[k]])
    w.bus("Lock owner", rows["Lock"])
    a, b = next(p[:2] for p in rows["High"] if p[3] == "waits for the lock")
    w.span(a, b, f"{b - a} ms")


PLAIN, INHERIT = schedule(False), schedule(True)
assert PLAIN["High"] == [(5, 7, "run", ""), (7, 22, "wait red", "waits for the lock"), (22, 27, "run", "")]
assert INHERIT["High"] == [(5, 7, "run", ""), (7, 10, "wait red", "waits for the lock"), (10, 15, "run", "")]


@waveform("priority-inversion", "Priority inversion",
          "Three tasks share one CPU. Low runs from 0 ms and takes the lock at 2 ms. High starts at 5 ms, takes the CPU, and asks for the lock at 7 ms. Low has the lock, so High waits and Low runs again. "
          "Medium starts at 8 ms, takes the CPU and runs until 20 ms, because its priority is above Low. Low then runs until 22 ms and releases the lock. High runs from 22 to 27 ms, and has the lock until 25 ms. Low runs from 27 to 29 ms.",
          "High needs a lock that Low owns. Medium does not use the lock, but it keeps Low from running, so High waits for 15 ms. Grey: running. Empty box: ready, waiting for the CPU. Red: High waits for the lock. Illustrative values, to scale.",
          scale=[(0, 0), (29, 620)], unit="ms", ticks=[0, 2, 5, 7, 8, 20, 22, 25, 27, 29])
def _(w):
    draw_tasks(w, PLAIN)


@waveform("priority-inheritance", "Priority inheritance",
          "The same three tasks. High asks for the lock at 7 ms. Low has the lock, so Low now runs with the priority of High. Medium starts at 8 ms but must wait. Low releases the lock at 10 ms. "
          "High runs from 10 to 15 ms, and has the lock until 13 ms. Medium runs from 15 to 27 ms, and Low from 27 to 29 ms.",
          "The same work, but while High waits, Low runs with the priority of High (as High). Medium cannot take the CPU from it, so High waits for only 3 ms. Grey: running. Empty box: ready, waiting for the CPU. Red: High waits for the lock. Illustrative values, to scale.",
          scale=[(0, 0), (29, 620)], unit="ms", ticks=[0, 2, 5, 7, 8, 10, 13, 15, 27, 29])
def _(w):
    draw_tasks(w, INHERIT)


# ---------- three cores ----------

BEGIN, COMPUTE, ADD, PRINT = (5, 4, 2), (14, 18, 32), 6, 6      # µs, for cores 0, 1 and 2
ready = [a + b for a, b in zip(BEGIN, COMPUTE)]                 # the part is computed: ask for the lock
took, free = [], 0
for q in ready:                                                 # already in the order of the requests
    took.append(max(q, free))
    free = took[-1] + ADD
assert ready == [19, 22, 34] and took == [19, 25, 34] and free == 40


@waveform("parallel-sum", "Work on three cores with one lock",
          "Core 0 splits the work from 0 to 5 µs. It starts core 2 at 2 µs and core 1 at 4 µs. Core 0 computes its part from 5 to 19 µs, core 1 from 4 to 22 µs, core 2 from 2 to 34 µs. "
          "Each core then adds its result to the shared total for 6 µs, with the lock. Core 0 has the lock from 19 to 25 µs. Core 1 asks at 22 µs and waits until 25 µs, then has it until 31 µs. "
          "Core 2 has it from 34 to 40 µs. Core 0 waits for all parts from 25 to 40 µs and prints the total from 40 to 46 µs.",
          "Core 1 waits 3 µs, because core 0 has the lock for the shared total. Core 2 comes later and does not wait for the lock. Grey: running. Empty box: waiting. Illustrative values, to scale.",
          scale=[(0, 0), (46, 620)], unit="µs", ticks=[0, 5, 19, 22, 25, 31, 34, 40, 46])
def _(w):
    w.lane("Core 0", [(0, 5, "run", "split"), (5, 19, "run", "compute part 0"), (19, 25, "run", "add"), (25, free, "wait", "waits for all parts"), (free, free + PRINT, "run", "print")])
    w.lane("Core 1", [(4, 22, "run", "compute part 1"), (22, 25, "wait", ""), (25, 31, "run", "add")])
    w.lane("Core 2", [(2, 34, "run", "compute part 2"), (34, 40, "run", "add")])
    w.bus("Lock owner", [(0, 19, "stable", "free"), (19, 25, "stable", "Core 0"), (25, 31, "stable", "Core 1"), (31, 34, "stable", "free"), (34, 40, "stable", "Core 2"), (40, 46, "stable", "free")])
    w.message("Core 0", 2, "Core 2", 2)
    w.message("Core 0", 4, "Core 1", 4, "start")
    w.message("Core 0", 25, "Core 1", 25, "unlock")
    w.message("Core 2", free, "Core 0", free, "done")
    w.span(22, 25, "3 µs")


# ---------- two buffers ----------

RATE, SAMPLES, LATE, USE = 48, 480, 1, 7      # kHz, samples in one buffer, ms until the CPU starts, ms of work
FULL = SAMPLES // RATE
assert FULL == 10 and LATE + USE < FULL


@waveform("double-buffer", "Double buffering between DMA and CPU",
          "The DMA engine fills buffer A from 0 to 10 ms, B from 10 to 20 ms, A from 20 to 30 ms and B from 30 to 40 ms. After each full buffer it interrupts the CPU. "
          "The CPU processes A from 11 to 18 ms, B from 21 to 28 ms and A from 31 to 38 ms. Each time it is ready 2 ms before the DMA engine needs the buffer again.",
          f"The DMA engine fills one buffer while the CPU processes the other. The buffer rows name who may use the buffer. The CPU has {FULL} ms for each buffer, and {FULL - LATE - USE} ms are left. Grey: working. {SAMPLES} samples per buffer at {RATE} kHz. Illustrative processing times, to scale.",
          scale=[(0, 0), (40, 620)], unit="ms", ticks=[0, 10, 20, 30, 40])
def _(w):
    turns = [(i * FULL, "AB"[i % 2]) for i in range(4)]
    w.lane("DMA engine", [(t, t + FULL, "run", f"fill {b}") for t, b in turns])
    w.lane("CPU", [(t + FULL + LATE, t + FULL + LATE + USE, "run", f"process {b}") for t, b in turns[:3]])
    for t, b in turns[:3]:
        w.message("DMA engine", t + FULL, "CPU", t + FULL + LATE, f"{b} full")
    w.bus("Buffer A", [(t, t + FULL, "stable", "DMA" if b == "A" else "CPU") for t, b in turns])
    w.bus("Buffer B", [(t, t + FULL, "stable", "DMA" if b == "B" else "CPU" if t else "empty") for t, b in turns])
    w.span(FULL, 2 * FULL, f"{FULL} ms")
    w.span(2 * FULL + LATE + USE, 3 * FULL, f"{FULL - LATE - USE} ms")


# ---------- one request, several services ----------

CALLS = {"Stock": 60, "Prices": 30, "Reviews": 45}      # ms, all three start at the same time
login = 10, 10 + 20
page = login[1] + 10
fan = page + 10
join = fan + max(CALLS.values())
sent = join + 15
end = sent + 15
assert (page, fan, join, sent, end) == (40, 50, 110, 125, 140)


@waveform("request-trace", "Trace of one request",
          "The gateway works from 0 to 10 ms, calls the login service, which works from 10 to 30 ms, works again from 30 to 40 ms and calls the product service. That works from 40 to 50 ms and then calls three services at the same time. "
          "Stock works from 50 to 110 ms, prices from 50 to 80 ms, reviews from 50 to 95 ms. The product service continues when all three have answered, from 110 to 125 ms. The gateway answers the request at 140 ms. "
          "The longest path is gateway 10, login 20, gateway 10, product 10, stock 60, product 15 and gateway 15 ms.",
          f"The arrows follow the longest path. Its grey parts add up to the {end} ms of the request, and the call to Stock is {CALLS['Stock']} ms of them. Faster calls to Prices or Reviews would not help. Grey: working, with the time in ms. Empty box: waiting for an answer. Illustrative values, to scale.",
          scale=[(0, 0), (end, 620)], unit="ms", ticks=[0, 10, 30, 40, 50, 80, 95, 110, 125, 140])
def _(w):
    ms = lambda a, b: (a, b, "run", f"{b - a}")
    w.lane("Gateway", [ms(0, login[0]), (*login, "wait", "waits"), ms(login[1], page), (page, sent, "wait", "waits for Product"), ms(sent, end)])
    w.lane("Login", [ms(*login)])
    w.lane("Product", [ms(page, fan), (fan, join, "wait", "waits for all three"), ms(join, sent)])
    for k, d in CALLS.items():
        w.lane(k, [ms(fan, fan + d)])
    w.message("Gateway", login[0], "Login", login[0])
    w.message("Login", login[1], "Gateway", login[1])
    w.message("Gateway", page, "Product", page)
    w.message("Product", fan, "Stock", fan)
    w.message("Stock", join, "Product", join)
    w.message("Product", sent, "Gateway", sent)
    w.span(0, end, f"{end} ms")
