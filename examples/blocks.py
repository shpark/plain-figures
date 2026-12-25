"""Block diagram, state machine, bit fields, cross-section and decision flow."""
from plainfig import figure

F_REF, N = 100, 20      # MHz, divider ratio


@figure("clock-loop", "Clock multiplier with feedback",
        f"A {F_REF} MHz reference goes through a phase detector, a loop filter and an oscillator. "
        f"The output is {F_REF * N / 1000:g} GHz. It also goes through a divider by {N}, and the resulting {F_REF} MHz go back to the phase detector.",
        f"The loop settles when both inputs of the phase detector have the same frequency. The output is then {N} times the reference. Illustrative values.")
def _(f):
    y, back = 48, 150
    f.box(90, y - 28, 130, 56, "Phase detector", name=True)
    f.box(280, y - 28, 120, 56, "Loop filter", name=True)
    f.box(460, y - 28, 120, 56, "Oscillator", name=True)
    f.box(280, back - 28, 120, 56, "Divider", f"÷ {N}", name=True)
    f.line((10, y), (90, y), arrow="end")
    f.line((220, y), (280, y), arrow="end")
    f.line((400, y), (460, y), arrow="end")
    f.line((580, y), (690, y), arrow="end")
    f.line((620, y), (620, back), (400, back), arrow="end")
    f.dot(620, y)
    f.line((280, back), (155, back), (155, y + 28), arrow="end")
    f.text(46, y - 10, "{f_ref}")
    f.text(46, y + 20, f"{F_REF} MHz")
    f.text(247, y - 10, "error")
    f.text(427, y - 10, "{V_ctrl}")
    f.text(655, y - 10, "{f_out}")
    f.text(655, y + 20, f"{F_REF * N / 1000:g} GHz")
    f.text(217, back - 10, "{f_out}" + f" / {N}")


@figure("sender-states", "State machine of a sender",
        "Reset leads to IDLE. start moves IDLE to SEND. sent moves SEND to WAIT. WAIT stays in WAIT until ack or a timeout comes. "
        "A timeout moves WAIT back to SEND, and ack moves WAIT to IDLE.",
        "The sender repeats the message after a timeout and returns to IDLE only after an ack.")
def _(f):
    y = 90
    f.state(100, y, "IDLE", "ready = 1")
    f.state(310, y, "SEND", "ready = 0")
    f.state(520, y, "WAIT", "ready = 0")
    f.line((10, y), (64, y), arrow="end")
    f.text(33, y - 10, "reset")
    f.line((136, y), (274, y), arrow="end")
    f.text(202, y - 10, "start")
    f.bend((341, y - 18), (385, y - 48), (445, y - 48), (489, y - 18))
    f.text(415, y - 50, "sent")
    f.bend((489, y + 18), (445, y + 48), (385, y + 48), (341, y + 18))
    f.text(415, y + 60, "timeout")
    f.bend((508, y + 34), (470, y + 135), (150, y + 135), (112, y + 34))
    f.text(310, y + 128, "ack")
    f.bend((552.6, y - 15), (610, y - 48), (610, y + 48), (552.6, y + 15))
    f.text(605, y - 4, "no ack,", "start")
    f.text(605, y + 14, "no timeout", "start")


TAG, INDEX, BYTE = 20, 6, 6      # bits of the address
assert TAG + INDEX + BYTE == 32


@figure("cache-address", "Address fields of a small cache",
        f"A 32-bit address has three fields. Bits 31 to 12 are the tag, bits 11 to 6 the index, bits 5 to 0 the byte number. "
        f"The index selects one of {2**INDEX} lines. Each line holds a valid bit V, a tag and {2**BYTE} bytes of data. "
        "The stored tag is compared with the tag of the address. The byte number selects one byte of the line.",
        f"The index selects the grey line. It is a hit when V is 1 and both tags are equal. {2**INDEX} lines of {2**BYTE} bytes make {2**(INDEX + BYTE) // 1024} KB.")
def _(f):
    px, x, top = 20, 40, 42      # pixels per bit
    f.text(x, 12, "Address, 32 bits", "start")
    hi, mid = 31, []
    for name, bits in (("Tag", TAG), ("Index", INDEX), ("Byte", BYTE)):
        w = bits * px
        f.box(x, top, w, 32, f"{name}, {bits} bits")
        f.text(x + px / 2, top - 7, str(hi), cls="num")
        f.text(x + w - px / 2, top - 7, str(hi - bits + 1), cls="num")
        mid.append(x + w / 2)
        x, hi = x + w, hi - bits
    tag, index, byte = mid
    # cache lines
    t, h, cols = 142, 26, (340, 380, 500, 690)
    last = 2**INDEX - 1
    f.rect(cols[0], t + 2 * h, cols[3] - cols[0], h, "shade")
    for a, b, s in zip(cols, cols[1:], ("V", "Tag", f"Data, {2**BYTE} bytes")):
        f.rect(a, t, b - a, 5 * h)
        f.text((a + b) / 2, t - 9, s)
    for i in range(1, 5):
        f.line((cols[0], t + i * h), (cols[3], t + i * h), cls="axis")
    f.text(328, t - 9, "Line", "end")
    for i, s in ((0, "0"), (1, "..."), (3, "..."), (4, str(last))):
        f.text(328, t + i * h + 18, s, "end", "num")
    row, end, y = t + 2.5 * h, t + 5 * h, 330
    f.line((index, top + 32), (index, 100), (275, 100), (275, row), (cols[0], row), arrow="end")
    # compare the tags
    f.box(tag - 50, y - 26, 100, 52, "Compare", name=True)
    f.line((tag, top + 32), (tag, y - 26), arrow="end")
    f.line((360, end), (360, y - 12), (tag + 50, y - 12), arrow="end")
    f.line((440, end), (440, y + 12), (tag + 50, y + 12), arrow="end")
    f.line((tag, y + 26), (tag, y + 62), arrow="end")
    f.text(tag, y + 78, "hit")
    # take one byte
    f.box(545, y - 26, 100, 52, "Select", name=True)
    f.line((595, end), (595, y - 26), arrow="end")
    f.line((byte, top + 32), (byte, 100), (720, 100), (720, y), (645, y), arrow="end")
    f.line((595, y + 26), (595, y + 62), arrow="end")
    f.text(595, y + 78, "1 byte")


@figure("package-section", "Cross-section of a chip package",
        "From top to bottom: lid, thermal paste, die, bumps in underfill, substrate, solder balls, board. The edges of the lid stand on the substrate.",
        "Signals go from the die through bumps, substrate and solder balls to the board. Most of the heat leaves through the lid. The grey layers are thermal paste and underfill. Not to scale.")
def _(f):
    f.path("M 110 78 H 470 V 196 H 446 V 108 H 134 V 196 H 110 Z")
    f.text(290, 98, "Lid")
    f.rect(200, 108, 180, 14, "changing")
    f.box(200, 122, 180, 58, "Die")
    f.path("M 200 180 L 190 196 L 390 196 L 380 180 Z", "shade")
    for i in range(8):
        f.circle(213 + 22 * i, 188, 7.2, "blank")
        f.circle(213 + 22 * i, 188, 7.2)
    f.box(90, 196, 400, 40, "Substrate")
    for i in range(10):
        f.circle(110 + 40 * i, 246, 9.2)
    f.box(40, 256, 500, 30, "Board")
    f.line((290, 78), (290, 34), arrow="end")
    f.text(290, 24, "heat")
    for x, y, s in ((366, 115, "Thermal paste"), (367, 188, "Bumps in underfill"), (470, 246, "Solder balls")):
        f.line((x, y), (560, y), cls="axis")
        f.dot(x, y, 2)
        f.text(568, y + 5, s, "start")


RETRIES = 3


@figure("read-retry", "Read with retries",
        f"The count starts at 0. Data and checksum are read. If the checksum is correct, the data is used. If not, and the count is below {RETRIES}, "
        "1 is added to the count and the data is read again. Otherwise an error is reported.",
        f"A wrong checksum causes a new read, at most {RETRIES} times. The data is therefore read at most {RETRIES + 1} times.")
def _(f):
    x = 250

    def ask(y, *lines, w=75, h=42):
        f.path(f"M {x} {y - h} L {x + w} {y} L {x} {y + h} L {x - w} {y} Z")
        for i, s in enumerate(lines):
            f.text(x, y + 5 - (len(lines) - 1) * 9 + 18 * i, s)

    f.box(x - 95, 10, 190, 40, "Set count to 0")
    f.box(x - 95, 84, 190, 40, "Read data and checksum")
    ask(200, "Checksum", "correct?")
    ask(318, "count", f"< {RETRIES}?")
    f.box(390, 180, 120, 40, "Use data")
    f.box(390, 298, 120, 40, "Report error")
    f.box(0, 298, 120, 40, "Add 1 to count")
    f.line((x, 50), (x, 84), arrow="end")
    f.line((x, 124), (x, 158), arrow="end")
    f.line((x, 242), (x, 276), arrow="end")
    f.line((x + 75, 200), (390, 200), arrow="end")
    f.line((x + 75, 318), (390, 318), arrow="end")
    f.line((x - 75, 318), (120, 318), arrow="end")
    f.line((60, 298), (60, 104), (x - 95, 104), arrow="end")
    f.text(x + 10, 262, "no", "start")
    f.text(352, 192, "yes")
    f.text(352, 310, "no")
    f.text(150, 310, "yes")
