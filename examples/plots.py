"""Plots of calculated data. Every curve comes from the formula in its function; all part values are illustrative."""
import math
import random

from plainfig import figure


def scale(a, b, p, q):
    """Function from a value in a..b to a pixel in p..q."""
    return lambda v: p + (v - a) * (q - p) / (b - a)


def span(a, b, count):
    """count + 1 equally spaced values from a to b."""
    return [a + (b - a) * i / count for i in range(count + 1)]


def patch(f, x, y, s, width, anchor="start"):
    """Label on a dense grid: a blank area hides the grid between the letters too. width: of the text, in px."""
    w = width + 8
    f.rect(x - 4 if anchor == "start" else x - w + 4, y - 14, w, 19, "blank")
    f.text(x, y, s, anchor)


@figure("rc-step", "RC step response",
        "Capacitor voltage from 0 to 5 ms for a 5 V step, with R = 10 kΩ and C = 100 nF. It is 0 V at 0 ms, 3.16 V at 1 ms, 4.32 V at 2 ms, 4.75 V at 3 ms, 4.91 V at 4 ms and 4.97 V at 5 ms.",
        "After one time constant τ the capacitor has reached 63.2% of the final value (thick dashed line). After 5τ it is within 1%. R\xa0=\xa010\xa0kΩ, C\xa0=\xa0100\xa0nF. Illustrative values.")
def _(f):
    volts, tau = 5, 10e3 * 100e-9 * 1e3      # V, ms
    v = lambda t: volts * (1 - math.exp(-t / tau))
    x, y = scale(0, 5, 0, 600), scale(0, 6, 260, 0)
    f.axes(0, 600, 260, 0, [(x(t), str(t)) for t in range(6)], [(y(u), str(u)) for u in range(7)],
           "Time after the step (ms)", "Capacitor voltage (V)")
    f.line((x(0), y(volts)), (x(5), y(volts)), cls="wave second")
    f.line(*[(x(t), y(v(t))) for t in span(0, 5, 150)])
    f.line((x(0), y(v(tau))), (x(tau), y(v(tau))), (x(tau), y(0)), cls="guide")
    f.dot(x(tau), y(v(tau)), 4)
    patch(f, x(tau) + 14, y(v(tau)) + 27, f"{v(tau):.2f} V at τ = RC = {tau:g} ms", 147)
    f.lab(x(0.12), y(volts) - 9, "final value, 5 V", "start")


@figure("damping", "Step response for three damping ratios",
        "Step response of a second-order system with final value 1, against ω0 times t from 0 to 15. Damping ratio 0.2 rises to 1.53 at 3.2 and rings. Damping ratio 0.7 peaks at 1.05 at 4.4. Damping ratio 2 does not overshoot and reaches 0.98 at 15.",
        "Low damping is fast but rings. High damping does not overshoot but is slow. All three curves settle at 1.")
def _(f):
    def step(z, t):
        """Unit step response of 1 / (s² + 2 z s + 1)."""
        if z < 1:
            w = math.sqrt(1 - z * z)
            return 1 - math.exp(-z * t) * (math.cos(w * t) + z / w * math.sin(w * t))
        r = math.sqrt(z * z - 1)
        a, b = z - r, z + r
        return 1 - (b * math.exp(-a * t) - a * math.exp(-b * t)) / (b - a)

    x, y = scale(0, 15, 0, 600), scale(0, 1.6, 280, 0)
    f.axes(0, 600, 280, 0, [(x(t), str(t)) for t in range(0, 16, 3)], [(y(k / 5), f"{k / 5:.1f}") for k in range(0, 9)],
           "Normalized time {ω_0}t", "Output / final value")
    for z, cls in ((0.2, "wave"), (0.7, "wave second"), (2, "wave third")):
        f.line(*[(x(t), y(step(z, t))) for t in span(0, 15, 300)], cls=cls)
    left, top = x(9), y(0.6)
    f.rect(left, top, x(15) - left, y(0.1) - top, "blank")
    f.rect(left, top, x(15) - left, y(0.1) - top, "axis")
    for i, (s, cls) in enumerate((("damping ratio 0.2", "wave"), ("damping ratio 0.7", "wave second"), ("damping ratio 2", "wave third"))):
        row = top + 20 + 24 * i
        f.line((left + 16, row), (left + 72, row), cls=cls)
        f.text(left + 84, row + 5, s, "start")


# 1000 parts: mean 1000 Ω, standard deviation 25 Ω. The sum of 12 uniform numbers is close to a normal distribution.
_rng = random.Random(1)
OHMS = [1000 + 25 * (sum(_rng.random() for _ in range(12)) - 6) for _ in range(1000)]
BINS = [sum(a <= r < a + 10 for r in OHMS) for a in range(900, 1100, 10)]
OUTSIDE = sum(BINS[:5]) + sum(BINS[15:])
assert sum(BINS) == len(OHMS)


@figure("histogram", "Histogram of resistor values",
        "1,000 simulated resistors in bins of 10 Ω from 900 to 1,100 Ω. Parts in each bin, from the lowest: " + ", ".join(map(str, BINS)) + f". {OUTSIDE} parts are below 950 or above 1,050 Ω.",
        f"{OUTSIDE} of 1,000 simulated parts are outside the ±5% limits (shaded bars). They are drawn from a distribution with mean 1,000 Ω and standard deviation 25 Ω. Illustrative values.")
def _(f):
    x, y = scale(900, 1100, 0, 600), scale(0, 200, 260, 0)
    f.axes(0, 600, 260, 0, [(x(r), f"{r:,}") for r in range(900, 1101, 25)], [(y(c), str(c)) for c in range(0, 201, 50)],
           "Resistance (Ω)", "Parts per 10 Ω bin", grid="y")
    for i, count in enumerate(BINS):
        a = 900 + 10 * i
        if count:
            box = x(a), y(count), 30, y(0) - y(count)
            f.rect(*box, "blank")
            f.rect(*box, "wave" if 950 <= a < 1050 else "bar")
    for limit, count, s, side, anchor in ((950, BINS[5], "−5% limit", -8, "end"), (1050, BINS[14], "+5% limit", 8, "start")):
        f.line((x(limit), y(200)), (x(limit), y(count)), cls="guide")
        f.lab(x(limit) + side, y(175) + 5, s, anchor)


@figure("shmoo", "Shmoo plot: supply voltage and clock frequency",
        "Pass/fail map for supply voltages from 0.80 to 1.20 V and clock frequencies from 160 to 320 MHz. The highest passing frequency is 180 MHz at 0.80 V, 220 MHz at 0.90 V, 250 MHz at 1.00 V, 280 MHz at 1.10 V and 300 MHz at 1.20 V. The nominal setting is 1.00 V and 200 MHz.",
        "Each cell is one test. The part fails when the clock is too fast for the supply voltage. At 1.00 V it passes up to 250 MHz, 50 MHz above the nominal setting. Illustrative model.")
def _(f):
    limit = lambda v: 255 * ((v - 0.4) / 0.6) ** 1.3 / v      # MHz: a gate gets faster with more supply voltage
    volts, mhz = [0.8 + 0.02 * i for i in range(21)], list(range(160, 321, 10))
    w, h = 28, 18
    right, bottom = w * len(volts), h * len(mhz)
    cx, cy = lambda i: w * (i + .5), lambda j: bottom - h * (j + .5)
    f.axes(0, right, bottom, 0, [(cx(i), f"{volts[i]:.2f}") for i in range(0, 21, 5)],
           [(cy(j), str(mhz[j])) for j in range(0, 17, 4)], "Supply voltage (V)", "Clock frequency (MHz)", grid="")
    for i in range(1, len(volts) + 1):
        f.line((w * i, 0), (w * i, bottom), cls="grid")
    for j in range(len(mhz)):
        f.line((0, h * j), (right, h * j), cls="grid")
    cross = lambda x, y: f"M {x - 4:g} {y - 4:g} L {x + 4:g} {y + 4:g} M {x - 4:g} {y + 4:g} L {x + 4:g} {y - 4:g}"
    f.path(" ".join(cross(cx(i), cy(j)) for i, v in enumerate(volts) for j, m in enumerate(mhz) if m > limit(v)))
    f.circle(cx(10), cy(4), 5)
    f.path(cross(8, -22))
    f.text(20, -17, "fail", "start")
    f.rect(66, -31, w, h, "grid")
    f.text(102, -17, "pass", "start")
    f.circle(164, -22, 5)
    f.text(177, -17, "nominal setting (pass)", "start")


@figure("low-pass", "Gain of an RC low-pass filter on a logarithmic axis",
        "Gain in dB against frequency from 1 Hz to 100 kHz on a logarithmic axis, for R = 10 kΩ and C = 100 nF. The gain is 0 dB at low frequency, −3 dB at 159 Hz, −16 dB at 1 kHz, −36 dB at 10 kHz and −56 dB at 100 kHz.",
        "Above the corner frequency the gain falls by 20 dB per decade. The dashed lines are the straight-line approximation. R\xa0=\xa010\xa0kΩ, C\xa0=\xa0100\xa0nF. Illustrative values.")
def _(f):
    corner = 1 / (2 * math.pi * 10e3 * 100e-9)      # Hz
    gain = lambda hz: -10 * math.log10(1 + (hz / corner) ** 2)
    pos, y = scale(0, 5, 0, 600), scale(-60, 10, 280, 0)
    x = lambda hz: pos(math.log10(hz))
    for d in range(5):
        for k in range(2, 10):
            f.line((x(k * 10 ** d), 280), (x(k * 10 ** d), 0), cls="grid")
    f.axes(0, 600, 280, 0, [(pos(d), s) for d, s in enumerate(("1", "10", "100", "1 k", "10 k", "100 k"))],
           [(y(g), str(g).replace("-", "−")) for g in range(-60, 11, 10)], "Frequency (Hz)", "Gain (dB)")
    f.line((x(1), y(0)), (x(corner), y(0)), (x(1e5), y(-20 * math.log10(1e5 / corner))), cls="guide")
    f.line(*[(x(10 ** e), y(gain(10 ** e))) for e in span(0, 5, 150)])
    f.dot(x(corner), y(gain(corner)), 4)
    patch(f, x(corner) - 12, y(gain(corner)) + 27, f"−3 dB at {corner:.0f} Hz", 103, "end")
    patch(f, x(5e3), y(-25) + 5, "−20 dB per decade", 124)
