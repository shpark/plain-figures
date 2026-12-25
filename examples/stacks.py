"""Stacked parts: slanted views and a section. Outlines only, and grey for one kind of part."""
from plainfig import figure


@figure("hbm-package", "Package with four HBM stacks",
        "A package substrate carries an interposer. On the interposer, one processor stands between four HBM stacks, two on each side. Each stack has a base die and four DRAM dies.",
        "Processor and HBM (high-bandwidth memory) stand side by side on one interposer. Grey: the HBM stacks, each with four DRAM dies on a base die. Not to scale.")
def _(f):
    f.view(290, 40)
    f.slab(0, 0, 0, 340, 300, 16)
    f.slab(30, 30, 24, 280, 240, 8)

    def stack(x, y):
        for i in range(5):
            f.slab(x, y, 36 + 9 * i, 58, 84, 9, "bar")

    stack(42, 48)       # from the back to the front
    stack(42, 162)
    f.slab(112, 48, 36, 116, 198, 45)
    stack(240, 48)
    stack(240, 162)
    x, y = f.spot(170, 147, 81)
    f.text(x, y + 5, "Processor", cls="name")
    f.leader(f.spot(269, 70, 81), 600, "HBM stack", 80)
    f.leader(f.spot(300, 38, 32), 600, "Interposer", 145)
    f.leader(f.spot(332, 12, 16), 600, "Package substrate", 185)


@figure("hbm-stack", "HBM stack drawn apart",
        "Four DRAM dies above a base die, drawn apart. Vertical connections in the middle join the dies. DRAM die 3 is grey: it reads. Its data goes down through DRAM dies 2 and 1 to the base die and from there to the processor.",
        "The dies are drawn apart to show the vertical connections (TSVs). Only the grey die reads. Its data passes through the dies below. Not to scale.")
def _(f):
    f.view(250, 420, flat=.3)
    w, d, h, gap = 230, 160, 9, 92
    for i in range(5):
        f.slab(0, 0, i * gap, w, d, h, "bar" if i == 3 else "wave")
        for k in range(9 if i < 4 else 0):      # the top die needs no connection further up
            x, y = f.spot(55 + 15 * k, d / 2, i * gap + h)
            f.dot(x, y, 2)
            f.line((x, y), (x, y - gap + h), cls="axis")
        x, y = f.spot(w, 0, i * gap + h / 2)
        f.text(x + 14, y + 1, f"DRAM die {i}" if i else "Base die", "start", "name")
        if i in (0, 3):
            f.text(x + 14, y + 19, "this die reads" if i else "interface to the processor", "start")
    x, y = f.spot(0, d, h / 2)
    f.line((x - 4, y), (x - 70, y), arrow="end")
    f.text(x - 78, y + 5, "to the processor", "end")


@figure("hbm-joint", "Joint between two stacked DRAM dies",
        "Section through two thinned dies. Vertical vias (TSVs) pass through each die. A microbump joins each via of the upper die to a via of the lower die. Underfill fills the gap.",
        "A TSV carries a signal through a die, and a microbump carries it to the next one. Grey: underfill between the dies. Not to scale.")
def _(f):
    for y in (20, 126):
        f.rect(40, y, 420, 76)
        f.line((40, y + 58), (460, y + 58), cls="axis")
    f.rect(40, 96, 420, 30, "shade")
    for x in (130, 250, 370):
        for y in (20, 126):
            for cls in ("blank", "wave"):
                f.rect(x - 8, y, 16, 76, cls)
        for cls in ("blank", "wave"):
            f.rect(x - 14, 96, 28, 30, cls, rx=9)
    f.leader((424, 46), 500, "Silicon")
    f.leader((424, 87), 500, "Circuits and wires", 80)
    f.leader((376, 111), 500, "Microbump")
    f.leader((374, 150), 500, "TSV")
