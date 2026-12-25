"""Processors: a pipelined datapath, address translation, caches and DMA, memory order, vector registers."""
from plainfig import figure, waveform


# ---------- pipeline ----------

def alu(f, x, y, w, h, s):
    """ALU or adder: two inputs at the left, the result at the right."""
    f.path(f"M {x} {y} L {x + w} {y + .28 * h:g} V {y + .72 * h:g} L {x} {y + h} V {y + .6 * h:g} L {x + .25 * w:g} {y + h / 2:g} L {x} {y + .4 * h:g} Z")
    f.text(x + .63 * w, y + h / 2 + 5, s)


def mux(f, x, y, h):
    """Multiplexer: passes one of the inputs at its long left side on to the right."""
    f.path(f"M {x} {y} L {x + 14} {y + 6} V {y + h - 6} L {x} {y + h} Z")


@figure("cpu-datapath", "Datapath of a pipelined CPU",
        "Five stages with the pipeline registers IF/ID, ID/EX, EX/MEM and MEM/WB between them. Fetch: a multiplexer chooses the next PC, either PC + 4 or a branch target. The PC addresses the instruction memory. "
        "Decode: the register file reads rs1 and rs2, the immediate is taken from the instruction, and the control unit makes the control signals. The hazard unit can stop the PC and IF/ID. "
        "Execute: two multiplexers choose between register values and forwarded results, a third one chooses the immediate, and the ALU calculates. An adder calculates the branch target. "
        "Memory: the ALU result is the address of the data memory. Write back: a multiplexer chooses the loaded data or the ALU result for the register file. "
        "The forwarding unit compares rs1 and rs2 with the rd of the two instructions ahead.",
        "Solid: data and register numbers. Dashed: control signals. Trapezoids: multiplexers. Grey: pipeline registers. rs1 and rs2 are the registers that an instruction reads, rd is the one it writes. "
        "The forwarding unit takes a result from a later stage when the register file does not have it yet. The hazard unit makes an instruction wait for a load. "
        "Not drawn: the branch decision, the removal of wrongly fetched instructions, and some select signals.")
def _(f):
    go = lambda *p: f.line(*p, arrow="end")
    ctl = lambda *p: f.line(*p, cls="wave second", arrow="end")
    for x, s in ((93, "Fetch"), (276, "Decode"), (459, "Execute"), (628, "Memory"), (724, "Write back")):
        f.text(x, 0, s, cls="name")
    for x, s in ((186, "IF/ID"), (352, "ID/EX"), (552, "EX/MEM"), (690, "MEM/WB")):
        f.rect(x, 60, 14, 376, "bar")
        f.text(x + 7, 53, s, cls="small")

    # fetch
    mux(f, 18, 214, 52)
    f.box(42, 214, 24, 52, "PC")
    go((32, 240), (42, 240))
    f.box(88, 205, 86, 78, "instruction", "memory")
    go((66, 240), (88, 240))
    f.dot(74, 240)
    f.dot(74, 176)
    alu(f, 108, 100, 32, 50, "+")
    go((74, 240), (74, 113), (108, 113))
    f.text(93, 143, "4")
    go((99, 138), (108, 138))
    go((140, 125), (154, 125), (154, 80), (8, 80), (8, 226), (18, 226))
    go((74, 176), (186, 176))
    go((174, 244), (186, 244))

    # decode
    f.line((200, 244), (210, 244))
    f.line((210, 84), (210, 463))
    for y in (232, 244, 256, 378, 420):
        f.dot(210, y)
    f.box(240, 66, 90, 36, "control")
    go((210, 84), (240, 84))
    ctl((330, 84), (352, 84))
    go((200, 176), (352, 176))
    f.rect(240, 216, 90, 112)
    f.text(285, 208, "register file")
    for y, s in ((232, "rs1"), (256, "rs2"), (278, "rd"), (306, "data")):
        f.text(247, y + 4, s, "start", "small")
    for y, s in ((224, "value 1"), (302, "value 2")):
        f.text(324, y + 4, s, "end", "small")
        go((330, y), (352, y))
    go((210, 232), (240, 232))
    go((210, 256), (240, 256))
    f.box(240, 360, 90, 36, "immediate")
    go((210, 378), (240, 378))
    go((330, 378), (352, 378))
    go((210, 420), (352, 420))
    f.text(285, 414, "rs1, rs2, rd", cls="small")
    f.box(240, 446, 90, 34, "hazard unit")
    go((210, 463), (240, 463))
    ctl((285, 480), (285, 500), (54, 500), (54, 266))
    f.dot(193, 500)
    ctl((193, 500), (193, 436))
    f.text(126, 494, "wait")

    # execute
    ctl((366, 84), (552, 84))
    f.dot(516, 84)
    ctl((516, 84), (516, 240))
    mux(f, 406, 212, 54)
    mux(f, 406, 290, 54)
    mux(f, 464, 305, 44)
    go((366, 224), (406, 224))
    go((366, 302), (406, 302))
    alu(f, 492, 222, 46, 124, "ALU")
    go((420, 239), (492, 239))
    go((420, 317), (464, 317))
    go((478, 327), (492, 327))
    go((538, 284), (552, 284))
    f.dot(438, 317)                                              # the value that a store writes
    go((438, 317), (438, 358), (552, 358))
    f.dot(448, 337)
    go((366, 378), (448, 378), (448, 337), (464, 337))
    go((448, 337), (448, 200), (464, 200))
    alu(f, 464, 162, 30, 52, "+")
    go((366, 176), (464, 176))
    go((494, 188), (503, 188), (503, 22), (-2, 22), (-2, 254), (18, 254))
    f.text(250, 38, "branch target", cls="small")
    go((366, 420), (552, 420))
    f.text(511, 414, "rd", cls="small")
    f.box(400, 450, 126, 38, "forwarding unit")
    f.dot(470, 420)
    go((470, 420), (470, 450))
    f.dot(372, 420)
    go((372, 420), (372, 463), (330, 463))
    ctl((413, 450), (413, 341))
    f.dot(413, 366)
    ctl((413, 366), (428, 366), (428, 280), (413, 280), (413, 263))

    # memory
    ctl((566, 84), (690, 84))
    f.dot(635, 84)
    f.box(598, 262, 74, 110, "data", "memory")
    ctl((635, 84), (635, 262))
    go((566, 284), (598, 284))
    go((566, 358), (598, 358))
    go((672, 300), (690, 300))
    f.dot(584, 284)
    f.dot(584, 392)
    go((584, 392), (690, 392))
    go((566, 420), (690, 420))
    f.text(640, 414, "rd", cls="small")
    f.dot(594, 420)
    go((594, 420), (594, 462), (526, 462))
    go((584, 284), (584, 504), (378, 504), (378, 239), (406, 239))          # result forwarded from Memory
    f.dot(378, 317)
    go((378, 317), (406, 317))

    # write back
    mux(f, 722, 284, 124)
    go((704, 300), (722, 300))
    go((704, 392), (722, 392))
    ctl((704, 84), (729, 84), (729, 287))
    go((736, 346), (748, 346), (748, 522), (228, 522), (228, 306), (240, 306))
    f.dot(390, 522)                                              # result forwarded from Write back
    go((390, 522), (390, 254), (406, 254))
    f.dot(390, 332)
    go((390, 332), (406, 332))
    go((704, 420), (714, 420), (714, 540), (219, 540), (219, 278), (240, 278))
    f.dot(714, 476)
    go((714, 476), (526, 476))
    f.text(650, 516, "data", cls="small")
    f.text(650, 534, "rd", cls="small")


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
