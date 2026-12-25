"""Calculations with labelled blocks. All values are illustrative."""
from plainfig import figure

FRAME, LOGIC, PLAIN, SHADOWS = 16.7, 9.0, 6.2, 8.9     # ms


def budget(name, drawing, key):
    left = FRAME - LOGIC - drawing
    return (name, "=", (f"{FRAME} ms", "one frame"), "− (", (f"{LOGIC}", "game logic"), "+", (f"{drawing}", "drawing", key), ") =",
            (f"{left:+.1f} ms".replace("-", "−"), "", "result"))


@figure("frame-budget", "Frame time at 60 frames per second",
        f"{FRAME} ms minus {LOGIC} ms for game logic and {PLAIN} ms for drawing leaves {FRAME - LOGIC - PLAIN:.1f} ms. "
        f"With shadows, drawing takes {SHADOWS} ms and {SHADOWS + LOGIC - FRAME:.1f} ms are missing.",
        "Without shadows the frame is ready in time. With shadows it is late. The stronger blocks are the only difference. Illustrative values.")
def _(f):
    f.sums(130, 0, [budget("without shadows", PLAIN, "key"), budget("with shadows", SHADOWS, "key")])


@figure("image-size", "Size of a firmware image",
        "48 KiB of code, 12 KiB of constants and 4 KiB of start values make 64 KiB. The slot has 96 KiB, so 32 KiB are free.",
        "The start values of variables are stored in flash too. Illustrative values.")
def _(f):
    f.sums(60, 0, [("image", "=", ("48", "code"), "+", ("12", "constants"), "+", ("4", "start values", "key"), "=", ("64 KiB", "", "result")),
                   ("free", "=", ("96", "flash slot"), "−", ("64", "image"), "=", ("32 KiB", "", "result"))])
