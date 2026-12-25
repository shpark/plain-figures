---
name: plain-figures
description: Draw technical figures for software, firmware, hardware and systems as inline SVG in one plain datasheet style, black and grey first. Covers swimlanes over time (tasks, threads, CPUs, interrupts), state machines, architecture and data flow, memory maps, registers, packet formats, stacked parts, boot timelines, plots, waveforms, circuits and calculations with labelled numbers. Use when a manual, book, README or web page needs an engineering figure, when ASCII art should become a drawing, or when existing figures should look alike.
---

# Plain figures

Figures look like the ones in a datasheet or a baseline textbook: thin black lines, one letter size, grey only where it means something. Colour is a rare exception. No decoration, icons or gradients, and no shaded or rendered 3D. A slanted line drawing is fine when the stacking or the position of parts is the point.

Everything needed is in this folder:
- `scripts/plainfig.py`: the drawing library (Python standard library only). Read the comments of its methods before drawing.
- `scripts/symbols.py`: circuit symbols for `Fig`: capacitor, inductor, diode, switch, source, supply, transistors, gates, flip-flop. The connection points are listed at its top. End every wire exactly there.
- `scripts/plainfig.js`: the same library for a figure that changes in the browser. Python keyword arguments go into an object at the end: `f.text(150, 50, "start", {cls: "small"})`. The page must come from a web server. Under node, `render(waveform(...))` returns `[html, svg]`. Use the Python one for all other figures.
- `assets/plain-figures.css`: the style. Load it once per page.
- `scripts/check_figures.py`: finds label problems in a browser.

## Choose the kind of figure

| The reader asks | Draw | With |
|---|---|---|
| Who runs or waits when? How long does it take? | Swimlanes on a real time axis | `@waveform`: `lane`, `message`, `event`, `span` |
| Which modes exist, and what changes them? | State machine | `@figure`: `state`, `line`, `bend`, `rim` |
| What are the parts, and what flows between them? | Block or layer diagram | `@figure`: `box`, `line` |
| Where is it in memory? What do the bits mean? | Memory map, stack, register, packet | `@figure`: `memory`, `fields` |
| How does one quantity depend on another? | Plot | `@figure`: `axes`, `line`, `smooth`, `lab` |
| When do signals change? | Waveforms | `@waveform`: `bit`, `bus`, `guide`, `band`, `span` |
| How are parts stacked or placed? | Section, or slanted view | `@figure`: `rect`, `leader`; `view`, `slab`, `spot`, `leader` |
| Which number is what in this sum? | Calculation with labelled blocks | `@figure`: `sums` |
| How is it wired? | Circuit | `@figure`: `resistor`, `ground`, `buffer` and `symbols.py` |

Use Mermaid instead when only the order or the links matter and no exact position, size or time does: sequence diagrams (who calls whom) and simple flowcharts. It arranges them by itself, and GitHub shows them directly. Do not imitate it here.

Swimlanes need real or illustrative times. Rows of all `@waveform` kinds can share one figure, for example an interrupt signal above the tasks it wakes.

## Work order
1. Decide what one thing the reader should see. If a sentence or a table says it better, do not draw. Program output, logs and code stay text.
2. Write a script that draws the figure from real numbers. Never edit the SVG by hand.
3. Put the figures into a page and run `python3 scripts/check_figures.py PAGE.html --shots shots` (needs `pip install playwright` and `playwright install chromium`, or CHROMIUM set to an installed browser). It finds cut, crossed, overlapping and too wide labels.
4. Open the three pictures (light, dark, phone) and look. The checker does not see arrows that point the wrong way, lines that start nowhere, uneven spacing or a wrong statement.

```python
import sys
sys.path.insert(0, "PATH/TO/plain-figures/scripts")
from plainfig import figure, main, waveform

@waveform("wake-up", "An interrupt wakes a task", "The handler runs from 5 to 9 µs. The task waits until 12 µs and runs until 30 µs.",
          "The task starts 7 µs after the interrupt. Grey: running. Empty box: ready. Illustrative values, to scale.",
          scale=[(0, 0), (40, 620)], unit="µs", ticks=[0, 5, 12, 30, 40])
def _(w):
    w.lane("Handler", [(5, 9, "run", "ISR")])
    w.lane("Task", [(9, 12, "wait", ""), (12, 30, "run", "read data")])
    w.message("Handler", 9, "Task", 9, "wake")
    w.span(5, 12, "7 µs")

@figure("ready-states", "Ready states", "Two states. start moves IDLE to BUSY, and done moves BUSY to IDLE.", "The block is busy from start until done.")
def _(f):
    f.state(60, 60, "IDLE")
    f.state(240, 60, "BUSY")
    f.bend(f.rim(60, 60, -30), (120, 22), (180, 22), f.rim(240, 60, -150))
    f.bend(f.rim(240, 60, 150), (180, 98), (120, 98), f.rim(60, 60, 30))
    f.text(150, 20, "start")
    f.text(150, 110, "done")

main("figures")
```

This writes `figures/NAME.html` (a `<figure>` to put into a page) and `figures/NAME.svg` (a file for an image link, black on white).
- Any HTML page: load the CSS, paste the fragment, and set `--figure-bg` to the page background. A page that can be dark must set `color-scheme`, also when it has its own dark switch: the figures choose their dark greys and highlight colours by it. Smallest page, also good for the checker:

  ```sh
  { echo '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><link rel="stylesheet" href="PATH/TO/plain-figures/assets/plain-figures.css"><style>:root{color-scheme:light dark;--figure-bg:light-dark(#fff,#181818)}body{font-family:system-ui,sans-serif;max-width:760px;margin:20px auto;padding:0 12px;background:var(--figure-bg);color:light-dark(#111,#ddd)}</style>'; cat figures/*.html; } > page.html
  ```
- mdBook: list the CSS in `additional-css`, and write `{{#include figures/NAME.html}}` on its own line with an empty line before and after. Its dark themes work without further settings.
- GitHub README: `![what it shows](figures/NAME.svg)`, with the caption as text below it, because the file does not contain it. An image cannot scroll on a phone: keep it below about 500 px wide if you can.

## Style rules
- Units are pixels, at most 760 wide. Text is 14 px, about 7.4 px per letter: make boxes wide enough. `{V_DD}` gives a subscript in labels inside the picture only.
- Lines are 1.6 px; axes, dimension lines and guides 1 px. One kind of arrowhead.
- Black and grey first; see "Colour" below. The second curve is dashed (`cls="wave second"`), the third dotted (`cls="wave third"`). A label or the caption explains every grey area and every dashed line.
- Bold only for names of blocks and states.
- One direction of reading: left to right or top to bottom. Lines run straight or with right angles, and cross as little as possible. Curves are for state machines.
- An arrow means one thing in one figure (a call, data, or control). If there are two, make one dashed and explain it.
- Lanes: grey is running, an empty box is waiting, only the line is idle. Sort lanes so that messages go to a neighbour lane. To mark a phase of all lanes, such as a stop of all threads, put a `guide` at both ends after the last lane and a named `span` below. A `guide` also helps where a change in one lane causes a change in another; `start="Handler"` lets it begin below that lane, so that it misses a label.
- Bars start at zero: `f.rect(x, y, w, h, "bar")` after `f.axes(...)`, with the value written beside them.
- Resistors are zigzags. Rectangles are blocks or physical parts, never resistors. A dot joins wires; crossing wires without a dot are not joined. A small open circle is a terminal: end the wire at its edge.
- Signal edges are sloped, never vertical. The labelled time is the middle of the edge. Two edges need at least 8 px between them, so at most about 38 clock periods fit into one figure. Draw a shorter example instead of a longer clock.
- `bus` draws an X wherever one part follows another, also before and after grey: that is where the value changes. The row stays open at both ends of the picture, because the signal goes on. Use it for signal values only. Tasks and other activities are lanes, with straight ends.
- Grey in a bus means "may be changing". The stronger grey means "undecided"; write that word inside.
- Stacked parts: a flat section shows layers and connections best, a slanted view shows how parts stand side by side or line up. In a slanted view draw outlines only, from the back to the front and from the bottom to the top. Grey marks one kind of part, never light or shadow. To show what is between layers, draw them apart and say so.
- Plots use calculated points or measured data. Keep the formula or the data in the script. Axis titles look like "Clock frequency (GHz)".
- Write numbers as 1,000 and 63.2%. Say "not to scale" when it is not, and "illustrative" when values are invented.

## Calculations
- Labelled blocks are for sums whose numbers need names: budgets, delays, margins, sizes. If the units already say what each number is, or there is only one step, write a simple formula. For the same sum in several cases, use a table with one row for each case.
- `"key"` marks at most one term in each line, the one that the text is about. The result is bold and has its unit.
- A calculation ends with its number. "Passes", "too late" or "OK" is a conclusion: write it in the caption or the text, never behind the result.
- Names have one to three short words. Split a line that is wider than the page.

```python
f.sums(110, 0, [("time left", "=", ("16.7 ms", "one frame"), "− (", ("9.0", "game logic"), "+", ("6.2", "drawing", "key"), ") =", ("1.5 ms", "", "result"))])
```

## Colour
Always draw the figure in black and grey first, and look at it. Consider colour only in two cases:
- One thing in the figure deserves a real highlight: the reader should see it before anything else.
- Black and grey starts to hurt readability, for example four curves that cross, or several kinds of area that dashes, greys and labels no longer keep apart.

Before you add colour, try the plain repairs: a label on the thing itself, fewer things, or two figures. If they are enough, stay in black and grey.

When colour is justified:
- Use as little as possible. A highlight is one colour in one place. If everything is coloured, nothing is highlighted.
- Add `blue`, `orange` or `red` to the class of an area, a curve or a point: `cls="bar red"`, `cls="wave second blue"`, or `"wait red"` as the kind of a lane part. Red is for a problem. Use no other colours. All other lines, all arrows and all text stay black.
- One colour has one meaning in the whole document.
- Colour never carries the meaning alone. A label, a dash or the caption says the same, so the figure still works in black-and-white print and for colour-blind readers.

## Words
- The title names the figure. The description gives a blind reader all values. The caption tells everybody what to see.
- Captions must be true in a dark theme too: write "grey", "shaded", "stronger" or "thick", not "black", "white", "dark", "darker" or "light".
- Every figure name is unique on its page, and in an mdBook in the whole book, because the ids come from it. Use only letters, digits, - and _.
