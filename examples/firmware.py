"""Firmware: boot chain, memory map, control register, watchdog and power-up."""
from plainfig import figure, waveform


@figure("boot-chain", "Boot chain with checks",
        "Four stages from top to bottom. The boot ROM runs in ROM. It checks the first loader and starts it. "
        "The first loader runs in SRAM and sets up the DRAM. It checks the second loader and starts it. "
        "The second loader runs in DRAM. It checks the kernel and starts it. The kernel runs in DRAM and starts the tasks. "
        "If one of the three checks fails, that stage starts recovery mode instead.",
        "Each stage checks the signature of the next one before it starts it. If the signature is wrong, recovery mode starts instead. Only the boot ROM is trusted without a check, because it cannot be changed.")
def _(f):
    w, h, step = 220, 74, 124
    stages = (("Boot ROM", "runs in ROM", "checks the first loader"), ("First loader", "runs in SRAM, sets up DRAM", "checks the second loader"),
              ("Second loader", "runs in DRAM", "checks the kernel"), ("Kernel", "runs in DRAM", "starts the tasks"))
    for i, stage in enumerate(stages):
        y = i * step
        f.box(0, y, w, h, *stage, name=True)
        if i < 3:
            f.line((w / 2, y + h), (w / 2, y + step), arrow="end")
            f.text(w / 2 + 14, y + h + 29, "correct: start it", "start")
            f.line((w, y + h / 2), (330, y + h / 2), arrow="end")
            f.text(272, y + h / 2 - 9, "wrong")
    f.box(330, 0, 130, 2 * step + h, "Recovery mode", "waits for", "a new image", name=True)


KB = 1024
FLASH, SRAM = 0x0000_0000, 0x2000_0000


def address(v):
    return f"0x{v >> 16:04X}_{v & 0xFFFF:04X}"


@figure("memory-map", "Memory map of a small firmware",
        "Flash, from address 0x0000_0000 up: vector table, code from 0x0000_0400, constants from 0x0003_0000, initial values from 0x0003_8000, "
        "unused from 0x0003_9000 to the end at 0x0008_0000. SRAM, from address 0x2000_0000 up: .data, .bss from 0x2000_1000, heap from 0x2000_3000 to 0x2000_6000, "
        "free memory up to 0x2001_F000, stack up to the end at 0x2002_0000. The startup code copies the initial values from flash to .data. "
        "The stack grows down and the heap grows up.",
        "Stack and heap grow toward each other. If they meet, they overwrite each other. The dashed arrow is the copy that the startup code makes. Grey: free or unused. The top address of each memory is the first one after its end. "
        "Illustrative sizes, not to scale.")
def _(f):
    w, a, b = 150, 0, 310
    sram = [(44, "Stack", 128 * KB), (132, "", 124 * KB), (44, "Heap", 24 * KB), (44, ".bss (zeros)", 12 * KB), (44, ".data", 4 * KB)]
    flash = [(264, "Unused", 512 * KB), (44, "Initial values", 228 * KB), (44, "Constants", 224 * KB), (66, "Code", 192 * KB), (44, "Vector table", KB)]
    f.text(a + w / 2, -14, "Flash, 512 KB", cls="name")
    f.text(b + w / 2, -14, "SRAM, 128 KB", cls="name")
    f.memory(a, 0, w, [(h, s, address(FLASH + v), "bar" if s == "Unused" else "wave") for h, s, v in flash], address(FLASH))
    f.memory(b, 0, w, [(h, s, address(SRAM + v), "wave" if s else "bar") for h, s, v in sram], address(SRAM))
    x = b + w / 2
    f.line((x, 44), (x, 84), arrow="end")
    f.text(x, 115, "Free")
    f.line((x, 176), (x, 136), arrow="end")
    y = 264 + 22
    f.line((a + w, y), (b, y), cls="wave second", arrow="end")
    f.text(a + w + 28, y - 8, "copy")
    for y, s in ((0, "stack start"), (44, "stack pointer"), (176, "heap end")):
        f.line((b + w + 40, y), (b + w + 4, y), cls="axis", arrow="end")
        f.text(b + w + 48, y + 5, s, "start")


# bits, name, access, value after reset, meaning
CONTROL = ((8, "DIV", "RW", 3, ("Bit clock = module clock / (2 × (DIV + 1))",)),
           (2, "MODE", "RW", 0, ("Bit 7: clock level when idle", "Bit 6: 0 = sample on the first edge, 1 = second")),
           (2, "SIZE", "RW", 0, ("Word length: 0 = 8, 1 = 16, 2 = 32 bits", "3 = not allowed")),
           (1, "", "R", 0, ("Reserved, write 0",)),
           (1, "DMA", "RW", 0, ("1 = request a DMA transfer for each word",)),
           (1, "IE", "RW", 0, ("1 = interrupt when a word is complete",)),
           (1, "EN", "RW", 0, ("1 = module on",)))
RESET = 0
for bits, _name, _access, value, _meaning in CONTROL:
    RESET = RESET << bits | value
assert sum(c[0] for c in CONTROL) == 16 and RESET == 0x0300


@figure("control-register", "Control register of a serial port",
        "A 16-bit register. " + " ".join(f"{c[1] or 'Reserved'}: {c[0]} bit{'s' if c[0] > 1 else ''}, {c[2]}, {c[3]} after reset. {'. '.join(c[4])}." for c in CONTROL),
        f"After reset the register holds 0x{RESET:04X}: the port is off, and the bit clock is the module clock divided by {2 * (CONTROL[0][3] + 1)}. RW: read and write. R: read only. "
        "The grey bit is reserved. Invented example.")
def _(f):
    w = 704
    f.text(0, 0, f"CTRL, offset 0x00, reset value 0x{RESET:04X}", "start", "name")
    f.rect(w * 12 / 16, 40, w / 16, 36, "shade")
    f.fields(0, 40, w, [c[:2] for c in CONTROL], h=36)
    cols = (0, 64, 150, 222, 288)
    y = 116
    for x, s in zip(cols, ("Bits", "Field", "Access", "Reset", "Meaning")):
        f.text(x, y, s, "start", "name")
    y += 10
    f.line((0, y), (w, y))
    high = 15
    for bits, name, access, value, meaning in CONTROL:
        row = (str(high) if bits == 1 else f"{high}:{high - bits + 1}", name or "reserved", access, str(value))
        for x, s in zip(cols, row):
            f.text(x, y + 20, s, "start", "num")
        for i, s in enumerate(meaning):
            f.text(cols[-1], y + 20 + 18 * i, s, "start")
        y += 30 + 18 * (len(meaning) - 1)
        f.line((0, y), (w, y), cls="axis" if high - bits >= 0 else "wave")
        high -= bits


LIMIT, HANG, PULSE = 100, 150, 30      # ms: watchdog time, moment of the error, length of the reset
KICKS = (40, 80, 120)
EXPIRE = KICKS[-1] + LIMIT
AGAIN = EXPIRE + PULSE
KICKS2, STOP = (AGAIN + 40, AGAIN + 80), 340


@figure("watchdog", "Watchdog resets a program that hangs",
        f"The watchdog counts down from {LIMIT} ms. The program restarts it at {KICKS[0]}, {KICKS[1]} and {KICKS[2]} ms, each time with 60 ms left. "
        f"The program hangs at {HANG} ms. The watchdog reaches 0 at {EXPIRE} ms and resets the chip for {PULSE} ms. "
        f"The program starts again at {AGAIN} ms and restarts the watchdog at {KICKS2[0]} and {KICKS2[1]} ms.",
        f"A running program restarts the watchdog every 40 ms, so it never reaches 0. After the program hangs, nothing restarts it, and it resets the chip {LIMIT} ms after the last restart. Illustrative values, to scale.")
def _(f):
    X = lambda t: 1.8 * t
    Y = lambda v: 210 - 1.3 * v
    for a, b, s, cls in ((0, HANG, "program runs", "bar"), (HANG, EXPIRE, "program hangs", "wave"), (EXPIRE, AGAIN, "reset", "wave"), (AGAIN, STOP, "program runs", "bar")):
        f.box(X(a), 0, X(b) - X(a), 28, s, cls=cls)
    f.axes(0, X(STOP), Y(0), Y(110), [(X(t), str(t)) for t in (0, 40, 80, 120, HANG, EXPIRE, AGAIN, *KICKS2)],
           [(Y(v), str(v)) for v in (0, 50, 100)], "Time (ms)", "Time left (ms)", grid="y")
    for t in (HANG, EXPIRE, AGAIN):
        f.line((X(t), 28), (X(t), Y(0)), cls="guide")
    p, last = [(0, LIMIT)], 0
    for t in KICKS:
        p += [(t, LIMIT - (t - last)), (t, LIMIT)]
        last = t
    p += [(EXPIRE, 0), (EXPIRE, LIMIT), (AGAIN, LIMIT)]
    last = AGAIN
    for t in KICKS2:
        p += [(t, LIMIT - (t - last)), (t, LIMIT)]
        last = t
    p.append((STOP, LIMIT - (STOP - last)))
    f.line(*[(X(t), Y(v)) for t, v in p])


@waveform("power-up", "From power to firmware",
          "The 3.3 V supply is on at 1 ms and the 1.1 V supply at 3 ms. Power good rises at 5 ms, and the reset is released at 8 ms. "
          "The boot ROM runs from 8 to 14 ms, the loader from 14 to 24 ms, and the firmware from 24 ms on. It sets the ready pin at 32 ms.",
          "Signals above, programs below, on one time axis. RESET_N is active low: the first program starts when it rises. Grey: running. Illustrative values, to scale.",
          scale=[(0, 0), (42, 630)], unit="ms", ticks=[1, 3, 5, 8, 14, 24, 32, 42])
def _(w):
    w.bit("3.3 V supply", 0, [1])
    w.bit("1.1 V supply", 0, [3])
    w.bit("Power good", 0, [5])
    w.bit("RESET_N", 0, [8])
    w.bit("READY pin", 0, [32])
    w.lane("Boot ROM", [(8, 14, "run", "check")])
    w.lane("Loader", [(14, 24, "run", "copy firmware")])
    w.lane("Firmware", [(24, 32, "run", "set up"), (32, 42, "run", "main loop")])
    for t in (8, 14, 24, 32):
        w.guide(t)
    w.strip(8)
    w.span(8, 32, "24 ms from reset to ready")
