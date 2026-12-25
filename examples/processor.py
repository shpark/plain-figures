"""Processors: a simple pipeline, address translation, caches and DMA, memory order, vector registers."""
from plainfig import figure, waveform


@figure("pipeline-stages", "Processor with five pipeline stages",
        "From left to right: the program counter and the instruction memory (fetch), the registers (decode), the ALU (execute), the data memory (memory) and a selector (write back). "
        "A pipeline register stands between each two stages. The selector takes the loaded data or the ALU result and sends it back to the registers. A dashed path leads the ALU result directly back to the ALU.",
        "Grey bars: pipeline registers. At a clock edge, each instruction moves on to the next stage. Dashed: forwarding, so that the next instruction can use an ALU result before it is in the registers. "
        "Simplified: control signals, branches and forwarding from later stages are not drawn.")
def _(f):
    bars = (198, 350, 502, 654)
    for x, s in ((97, "Fetch"), (281, "Decode"), (433, "Execute"), (585, "Memory"), (720, "Write back")):
        f.text(x, 24, s, cls="name")
    for x in bars:
        f.rect(x, 40, 14, 154, "bar")
    f.box(20, 75, 40, 70, "PC")
    f.box(84, 75, 90, 70, "instruction", "memory")
    f.box(236, 75, 90, 70, "registers")
    f.box(388, 75, 90, 70, "ALU")
    f.box(540, 75, 90, 70, "data", "memory")
    f.box(692, 75, 56, 112, "select")
    for a, b in ((60, 84), (174, 198), (212, 236), (478, 502), (516, 540), (630, 654), (668, 692)):
        f.line((a, 110), (b, 110), arrow="end")
    for y in (95, 125):                                          # two operands
        f.line((326, y), (350, y), arrow="end")
        f.line((364, y), (388, y), arrow="end")
    f.dot(526, 110)                                              # the ALU result goes around the data memory
    f.line((526, 110), (526, 170), (654, 170), arrow="end")
    f.line((668, 170), (692, 170), arrow="end")
    f.dot(526, 170)
    f.line((526, 170), (526, 210), (433, 210), (433, 145), cls="wave second", arrow="end")
    f.text(480, 228, "forwarding")
    f.line((720, 187), (720, 256), (281, 256), (281, 145), arrow="end")
    f.text(500, 274, "result for the registers")


# (instruction, cycle in which each stage starts); a stage lasts until the next one starts
PROGRAM = [("load r1", (1, 2, 3, 4, 5)), ("add r2 = r1 + r3", (2, 3, 5, 6, 7)), ("sub r4 = r5 - r6", (3, 5, 6, 7, 8)), ("or r7 = r8 | r9", (5, 6, 7, 8, 9))]
STAGES = ("F", "D", "E", "M", "W")


@figure("pipeline-cycles", "Four instructions in a five-stage pipeline",
        "Clock cycles 1 to 9. The load passes the stages F, D, E, M and W in cycles 1 to 5. The add needs the loaded value, so it waits in D for cycle 4 and executes in cycle 5. "
        "The sub behind it waits in F for cycle 4. The add ends in cycle 7, the sub in cycle 8 and the or in cycle 9.",
        "F fetch, D decode, E execute, M memory, W write back. Grey: waiting. The add needs r1, which leaves the memory stage at the end of cycle 4. "
        "It waits for one cycle, and so does everything behind it: 9 cycles instead of 8.")
def _(f):
    for start in zip(*(s for _, s in PROGRAM)):
        assert len(set(start)) == len(start), "two instructions enter one stage in the same cycle"
    X, Y = lambda c: 180 + 60 * (c - 1), lambda i: 44 + 54 * i
    for c in range(1, 10):
        f.text(X(c) + 30, 24, str(c), cls="num")
    f.text(168, 24, "clock cycle", "end", "num")
    for c in range(1, 11):
        f.line((X(c), 34), (X(c), Y(3) + 38), cls="grid")
    for i, (name, start) in enumerate(PROGRAM):
        f.text(168, Y(i) + 20, name, "end")
        for k, (s, c) in enumerate(zip(STAGES, start)):
            f.rect(X(c), Y(i), 60, 30, "blank")
            f.box(X(c), Y(i), 60, 30, s)
            for w in range(c + 1, start[k + 1] if k < 4 else c + 1):
                f.rect(X(w), Y(i), 60, 30, "blank")
                f.box(X(w), Y(i), 60, 30, s, cls="bar")
    f.line((X(5), Y(0) + 30), (X(5), Y(1)), arrow="end")
    f.lab(X(5) + 10, Y(0) + 47, "r1", "start")


# ---------- address translation ----------

# 48-bit virtual address: four 9-bit table indexes and a 12-bit offset. Each table entry has 8 bytes.
VA = 0x0081_4061_AABC
INDEX = [VA >> shift & 0x1FF for shift in (39, 30, 21, 12)]
BASE = [0x8000_0000, 0x8000_1000, 0x8000_2000, 0x8000_3000]
PAGE = 0x9ABC_D000


def hex8(v):
    return f"0x{v >> 16:04X}_{v & 0xFFFF:04X}"


assert INDEX == [1, 5, 3, 26], "the description names these entries"


@figure("page-walk", "Page-table walk through four levels",
        "The root register points to the L0 table at 0x8000_0000. Its entry 1 points to the L1 table at 0x8000_1000. Entry 5 there points to the L2 table at 0x8000_2000, "
        "entry 3 to the L3 table at 0x8000_3000, and entry 26 to the page at 0x9ABC_D000. With the offset 0xABC, the physical address is 0x9ABC_DABC.",
        "Root: the register that holds the address of the first table. Virtual address 0x0081_4061_AABC, with pages of 4 KB. Each entry (grey) holds the address of the next table, and the last one that of the page. "
        "Below each table: the address that is read. Illustrative addresses, not to scale.")
def _(f):
    w, step, low = 104, 138, 170
    f.text(-34, 19, "root", "end")
    f.line((-28, 14), (0, 14), arrow="end")
    columns = [(f"L{i} table", BASE[i], f"entry {INDEX[i]}", hex8(BASE[i] + 8 * INDEX[i]), y) for i, y in enumerate((30, 74, 52, 108))]
    columns.append(("4 KB page", PAGE, "+ 0xABC", hex8(PAGE + (VA & 0xFFF)), 86))
    for i, (name, base, row, below, y) in enumerate(columns):
        x = step * i
        f.text(x + w / 2, -30, name, cls="name")
        f.text(x + w / 2, -10, hex8(base), cls="num")
        f.rect(x, 0, w, low)
        f.box(x, y, w, 30, row, cls="bar")
        f.text(x + w / 2, low + 20, below, cls="num")
        if i < 4:
            middle = x + (w + step) / 2
            f.line((x + w, y + 15), (middle, y + 15), (middle, 14), (x + step, 14), arrow="end")


@waveform("tlb-shootdown", "TLB shootdown on three cores",
          "Core 0 changes a page table, executes a fence and interrupts cores 1 and 2. Then it removes its own TLB entry and waits. Cores 1 and 2 remove their entries and report back. Core 0 goes on after the last report.",
          "Each core may hold a copy of the old translation in its TLB. Core 0 may use the page again only after every core has removed its copy. Grey: running. Empty box: waiting. Order only, not to scale.",
          scale=[(0, 0), (60, 620)])
def _(w):
    w.lane("Core 1", [(25, 37, "run", "flush entry")])
    w.lane("Core 0", [(0, 11, "run", "new entry"), (11, 19, "run", "fence"), (19, 31, "run", "flush entry"), (31, 47, "wait", "waits for both"), (47, 60, "run", "goes on")])
    w.lane("Core 2", [(28, 42, "run", "flush entry")])
    w.message("Core 0", 19, "Core 1", 25, "interrupt", side="left")
    w.message("Core 0", 19, "Core 2", 28, "interrupt", side="left")
    w.message("Core 1", 37, "Core 0", 40, "done")
    w.message("Core 2", 42, "Core 0", 47, "done")


# ---------- caches and memory order ----------

@waveform("dma-cache", "Why a receive buffer is invalidated twice",
          "The CPU invalidates the buffer in its cache and starts the DMA. While the DMA engine writes the buffer, a speculative read brings old data from memory into the cache. "
          "After the DMA has finished, the CPU invalidates the buffer again and then reads the new data from memory.",
          "The CPU can read ahead by itself (speculative read), here just before the new data arrives. Without the second invalidate it would use the stale copy. The first one makes sure that no old line is written over the new data. "
          "Grey: working, or being written. For a cache that hardware does not keep coherent with DMA. Order only, not to scale.",
          scale=[(0, 0), (62, 620)])
def _(w):
    w.lane("CPU", [(0, 10, "run", "invalidate"), (37, 47, "run", "invalidate"), (52, 61, "run", "read")])
    w.bus("Cache", [(0, 8, "stable", "old"), (8, 24, "stable", "no copy"), (24, 45, "stable", "stale copy"), (45, 54, "stable", "no copy"), (54, 62, "stable", "new")])
    w.bus("Memory", [(0, 12, "stable", "old data"), (12, 30, "changing", "being written"), (30, 62, "stable", "new data")])
    w.lane("DMA engine", [(12, 30, "run", "writes the buffer")])
    w.message("Memory", 24, "Cache", 24, "speculative read")
    w.message("Memory", 54, "Cache", 54, "fill")
    w.guide(12)
    w.guide(30)
    w.text(w.x(12), w.y - 6, "DMA starts")
    w.text(w.x(30), w.y - 6, "DMA ends")
    w.strip(8)


@figure("acquire-release", "Acquire and release around a critical section",
        "Program order from top to bottom: earlier accesses, acquire, critical section, release, later accesses. Earlier accesses may move down past the acquire into the critical section, and later ones may move up past the release into it. "
        "Accesses of the critical section can move neither up past the acquire nor down past the release.",
        "Loads and stores can move into the critical section (left), but not out of it (right: the arrows end at a bar). Program order runs from top to bottom.")
def _(f):
    w = 250
    for y, h, *s in ((0, 44, "earlier loads and stores"), (120, 80, "loads and stores of", "the critical section"), (276, 44, "later loads and stores")):
        f.box(0, y, w, h, *s)
    f.box(0, 64, w, 36, "acquire", cls="bar")
    f.box(0, 220, w, 36, "release", cls="bar")
    for a, b in ((22, 140), (298, 180)):
        f.line((0, a), (-40, a), (-40, b), (0, b), arrow="end")
        f.text(-52, (a + b) / 2 + 5, "allowed", "end")
    for a, b in ((140, 82), (180, 238)):
        f.line((w, a), (w + 40, a), (w + 40, b), arrow="end")
        f.line((w + 26, b), (w + 54, b))
        f.text(w + 64, b + 5, "not allowed", "start")


# ---------- registers ----------

@figure("vector-views", "Names for parts of one 128-bit vector register",
        "Q is all 128 bits, D bits 63 to 0, S bits 31 to 0, H bits 15 to 0 and B bits 7 to 0. A write to a smaller part sets all higher bits to zero.",
        "One register of a 64-bit Arm core. Empty: the bits that belong to the name. Grey: the bits that a write to it sets to zero. Not to scale.")
def _(f):
    edge, end = {127: 0, 63: 190, 31: 340, 15: 450, 7: 530}, 610
    for b, x in edge.items():
        f.text(x + 3, -9, str(b), "start", "small")
    f.text(end - 3, -9, "0", "end", "small")
    for i, (name, (b, x)) in enumerate(zip("QDSHB", edge.items())):
        f.text(-12, 42 * i + 20, name, "end", "name")
        if x:
            f.box(0, 42 * i, x, 30, "zero", cls="bar")
        f.box(x, 42 * i, end - x, 30, f"{b + 1} bits")
