"""Circuits. Each wire ends exactly at a connection point listed in symbols.py."""
from math import pi

from plainfig import figure
from symbols import (and_gate, capacitor, diode, flipflop, inductor, nmos, or_gate, pmos, source, supply, switch,
                     xor_gate)

# RC low-pass: corner frequency 1 / (2 pi R C)
R, C = 1.6e3, 100e-9
CORNER = f"{1 / (2 * pi * R * C):.0f} Hz"      # 995 Hz

# Divider and load switch
VS, R1, R2, RL = 12, 10e3, 10e3, 240
GATE = f"{VS * R2 / (R1 + R2):g} V"             # 6 V
COIL = f"{VS / RL * 1000:g} mA"                 # 50 mA, without the small voltage across the transistor


@figure("rc-low-pass", "RC low-pass filter",
        f"A voltage source feeds a series resistor R of 1.6 kilohm. A capacitor C of 100 nF goes from the output to ground. The corner frequency is {CORNER}.",
        f"The capacitor shorts high frequencies to ground. The output is 3 dB down at 1/(2πRC) = {CORNER}. Illustrative values.")
def _(f):
    source(f, 60, 110)
    f.line((60, 86), (60, 50), (136, 50))
    f.resistor(160, 50)
    f.line((184, 50), (327, 50))
    capacitor(f, 260, 110, upright=True)
    f.line((260, 50), (260, 86))
    f.line((60, 134), (60, 170), (260, 170), (260, 134))
    f.line((160, 170), (160, 182))
    f.ground(160, 182)
    f.dot(260, 50)
    f.dot(160, 170)
    f.circle(330, 50, 3)
    f.text(32, 115, "{V_in}", "end")
    f.text(160, 32, "R 1.6 kΩ")
    f.text(282, 115, "C 100 nF", "start")
    f.text(341, 55, "{V_out}", "start")


@figure("load-switch", "Voltage divider and load switch",
        f"A 12 V source feeds a rail. Switch S, R1 of 10 kilohm and R2 of 10 kilohm are in series from the rail to ground. The gate of an NMOS transistor is between R1 and R2. "
        f"The load is a relay coil, drawn as L of 100 mH in series with RL of 240 ohm, from the rail to the drain. Diode D1 is parallel to the coil and points to the rail. "
        f"With S closed the gate is at {GATE} and the coil current settles at about {COIL}.",
        f"Closing S puts {GATE} on the gate, and about {COIL} flows in the relay coil (L and RL). With S open, R2 holds the gate at 0 V, and D1 carries the coil current until it has decayed. Illustrative values.")
def _(f):
    top, low, gate = 24, 296, 196
    source(f, 60, 160)
    f.line((60, 136), (60, top), (520, top), (520, 68))
    f.line((60, 184), (60, low), (400, low), (400, gate + 24))
    f.text(32, 165, "12 V", "end")
    # divider
    f.line((190, top), (190, 46))
    switch(f, 190, 70, upright=True)
    f.line((190, 94), (190, 112))
    f.resistor(190, 136, upright=True)
    f.line((190, 160), (190, 224))
    f.resistor(190, 248, upright=True)
    f.line((190, 272), (190, low))
    f.text(210, 75, "S", "start")
    f.text(210, 141, "{R_1} 10 kΩ", "start")
    f.text(210, 253, "{R_2} 10 kΩ", "start")
    # transistor and coil
    f.line((190, gate), (360, gate))
    nmos(f, 400, gate)
    f.text(420, gate + 5, "NMOS", "start")
    f.line((400, top), (400, 40))
    inductor(f, 400, 64, upright=True)
    f.line((400, 88), (400, 98))
    f.resistor(400, 122, upright=True)
    f.line((400, 146), (400, 172))
    f.line((400, 160), (520, 160), (520, 116))
    diode(f, 520, 92, upright=True, flip=True)
    f.text(420, 69, "L 100 mH", "start")
    f.text(420, 127, "{R_L} 240 Ω", "start")
    f.text(540, 97, "{D_1}", "start")
    f.line((290, low), (290, low + 12))
    f.ground(290, low + 12)
    for p in ((190, top), (400, top), (190, gate), (400, 160), (190, low), (290, low)):
        f.dot(*p)


@figure("cmos-inverter", "CMOS inverter",
        "A PMOS transistor from VDD to output Y and an NMOS transistor from Y to ground. Input A drives both gates. A = 0 turns on the PMOS transistor and Y is 1. A = 1 turns on the NMOS transistor and Y is 0.",
        "A = 0 turns on the PMOS transistor, which pulls Y up to VDD. A = 1 turns on the NMOS transistor, which pulls Y down to ground.")
def _(f):
    supply(f, 200, 40, "{V_DD}")
    f.line((200, 40), (200, 56))
    pmos(f, 200, 80)
    f.line((200, 104), (200, 136))
    nmos(f, 200, 160)
    f.line((200, 184), (200, 200))
    f.ground(200, 200)
    f.line((160, 80), (140, 80), (140, 160), (160, 160))
    f.line((93, 120), (140, 120))
    f.line((200, 120), (277, 120))
    f.dot(140, 120)
    f.dot(200, 120)
    f.circle(90, 120, 3)
    f.circle(280, 120, 3)
    f.text(79, 125, "A", "end")
    f.text(291, 125, "Y", "start")
    f.text(220, 85, "PMOS", "start")
    f.text(220, 165, "NMOS", "start")


@figure("synchronizer", "Two-flip-flop synchronizer",
        "Input async goes to D of flip-flop FF1. Q of FF1, named meta, goes to D of FF2. Q of FF2 is the output sync. Both flip-flops use the rising edge of clk.",
        "FF1 can become metastable when async changes close to a clock edge. Its output, meta, has almost one clock period to settle before FF2 samples it.")
def _(f):
    y, clk = 70, 156
    f.line((90, y), (170, y))
    flipflop(f, 170, y, "FF1")
    f.line((234, y), (350, y))
    flipflop(f, 350, y, "FF2")
    f.line((414, y), (484, y))
    f.line((90, clk), (320, clk), (320, y + 36), (350, y + 36))
    f.line((140, clk), (140, y + 36), (170, y + 36))
    f.dot(140, clk)
    f.text(80, y + 5, "async", "end")
    f.text(80, clk + 5, "clk", "end")
    f.text(292, y - 10, "meta")
    f.text(494, y + 5, "sync", "start")


@figure("full-adder", "Full adder from two half adders",
        "Half adder 1 adds A and B with an XOR gate and an AND gate. Half adder 2 adds the carry input CI to the sum of the first in the same way and gives S. An OR gate joins the two carries into CO.",
        "Each shaded half adder gives a sum (XOR) and a carry (AND). The result is A + B + CI = 2·CO + S. Wires that cross without a dot are not joined.")
def _(f):
    f.rect(76, 44, 136, 240, cls="shade")
    f.rect(232, 44, 136, 164, cls="shade")
    f.text(144, 304, "Half adder 1", cls="name")
    f.text(300, 228, "Half adder 2", cls="name")
    # half adder 1
    f.line((50, 70), (150, 70))
    f.line((50, 90), (150, 90))
    xor_gate(f, 150, 80)
    f.line((120, 70), (120, 240), (150, 240))
    f.line((96, 90), (96, 260), (150, 260))
    and_gate(f, 150, 250)
    # half adder 2
    f.line((50, 24), (276, 24), (276, 160), (306, 160))
    f.line((276, 60), (306, 60))
    f.line((197, 80), (306, 80))
    xor_gate(f, 306, 70)
    f.line((252, 80), (252, 180), (306, 180))
    and_gate(f, 306, 170)
    # carry
    f.line((346, 170), (400, 170), (400, 200), (430, 200))
    f.line((190, 250), (400, 250), (400, 220), (430, 220))
    or_gate(f, 430, 210)
    f.line((353, 70), (510, 70))
    f.line((470, 210), (510, 210))
    for p in ((120, 70), (96, 90), (276, 60), (252, 80)):
        f.dot(*p)
    for y, s in ((24, "CI"), (70, "A"), (90, "B")):
        f.text(40, y + 5, s, "end")
    f.text(520, 75, "S", "start")
    f.text(520, 215, "CO", "start")
