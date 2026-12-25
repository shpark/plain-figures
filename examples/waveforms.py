"""Timing diagrams with exact edge times."""
from plainfig import waveform


@waveform("handshake", "Request and acknowledge", "REQ rises at 5 ns. ACK rises at 14 ns, 9 ns later. REQ falls at 22 ns and ACK falls at 30 ns.",
          "The receiver answers 9 ns after the request. Illustrative values, to scale.",
          scale=[(0, 0), (40, 620)], unit="ns", ticks=[0, 5, 14, 22, 30, 40])
def _(w):
    w.bit("REQ", 0, [5, 22])
    w.bit("ACK", 0, [14, 30])
    w.guide(5)
    w.guide(14)
    w.span(5, 14, "9 ns")


@waveform("setup-hold", "Setup and hold time", "CLK rises at 6 ns and falls at 11 ns. D must be stable from 4 ns (setup 2 ns) to 7 ns (hold 1 ns). D is stable from 3 to 13 ns.",
          "D must not change inside the dotted window around the rising clock edge. Here D is stable 1 ns before the window starts and stays stable for 6 ns after it ends. "
          "Grey: D may be changing. Illustrative values, to scale.",
          scale=[(0, 0), (15, 620)], unit="ns", ticks=[0, 3, 4, 6, 7, 13])
def _(w):
    w.bit("CLK", 0, [6, 11])
    w.bus("D", [(0, 3, "changing", ""), (3, 13, "stable", "valid"), (13, 15, "changing", "")])
    w.band("D", 4, 7, "window")
    w.guide(6)
    w.span(4, 6, "setup 2 ns", side="left")
    w.span(6, 7, "hold 1 ns", side="right")


@waveform("bus-read", "Bus read with a latency of two clock cycles",
          "CLK has a period of 10 ns and rises at 5, 15, 25, 35, 45 and 55 ns. ADDR is A0 from 7 to 17 ns, A1 from 17 to 27 ns and A2 from 27 to 37 ns. "
          "DATA is D0 from 29 to 37 ns, D1 from 39 to 47 ns and D2 from 49 to 57 ns.",
          "The memory takes address A0 at 15 ns, and the reader takes data D0 two clock cycles later, at 35 ns. "
          "Grey: the lines may be changing. Illustrative values, to scale.",
          scale=[(0, 0), (60, 620)], unit="ns", ticks=[0, 5, 15, 25, 35, 45, 55])
def _(w):
    w.bit("CLK", 0, range(5, 60, 5))
    w.bus("ADDR", [(0, 7, "changing", ""), (7, 17, "stable", "A0"), (17, 27, "stable", "A1"), (27, 37, "stable", "A2"), (37, 60, "changing", "")])
    w.bus("DATA", [(0, 29, "changing", ""), (29, 37, "stable", "D0"), (37, 39, "changing", ""), (39, 47, "stable", "D1"),
                   (47, 49, "changing", ""), (49, 57, "stable", "D2"), (57, 60, "changing", "")])
    w.guide(15)
    w.guide(35)
    w.span(15, 35, "2 cycles = 20 ns")


@waveform("undecided-output", "Undecided flip-flop output",
          "CLK rises at 6 ns and falls at 11 ns. D must be stable from 4 to 7 ns, but it rises at 5 ns. Q keeps its old value until 7 ns, is undecided from 7 to 12 ns, and then settles to 0 or 1.",
          "D changes inside the dotted setup and hold window, so Q can become undecided (grey), here for 5 ns. Then it settles, but nobody can predict to which value. "
          "Illustrative values, to scale.",
          scale=[(0, 0), (15, 620)], unit="ns", ticks=[0, 4, 5, 6, 7, 12])
def _(w):
    w.bit("CLK", 0, [6, 11])
    w.bit("D", 0, [5])
    w.bus("Q", [(0, 7, "stable", "old value"), (7, 12, "unknown", "undecided"), (12, 15, "stable", "0 or 1")])
    w.band("D", 4, 7, "window")
    w.guide(6)
    w.span(7, 12, "5 ns")


# The knots draw 0 to 80 and 1,000 to 1,080 at 3.125 px per µs, and the 920 µs between them in 120 px.
@waveform("quiet-interval", "Periodic measurement with a long quiet interval",
          "START rises at 20 µs and again at 1,020 µs, for 10 µs each time. BUSY is high from 20 to 60 µs and from 1,020 to 1,060 µs. "
          "RESULT changes from sample S0 to S1 at 60 µs, and to S2 at 1,060 µs.",
          "The converter is busy for 40 µs in every 1,000 µs, which is 4% of the time. The quiet interval from 80 to 1,000 µs is shortened at the two strokes on the time axis: not to scale. Illustrative values.",
          scale=[(0, 0), (80, 250), (1000, 370), (1080, 620)], unit="µs", ticks=[0, 20, 60, 80, 1000, 1020, 1060])
def _(w):
    w.shorten(540)
    w.bit("START", 0, [20, 30, 1020, 1030])
    w.bit("BUSY", 0, [20, 60, 1020, 1060])
    w.bus("RESULT", [(0, 60, "stable", "S0"), (60, 1060, "stable", "S1"), (1060, 1080, "stable", "S2")])
    w.guide(20)
    w.guide(1020)
    w.span(20, 1020, "1,000 µs")
