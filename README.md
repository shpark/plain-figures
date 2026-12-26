# Plain Figures

A small kit, and a skill for AI agents, to draw technical figures for software, firmware, hardware and systems in one plain style: that of a datasheet or a textbook. Thin black lines, one letter size, and grey only where it means something. Black and grey come first; colour is only for a real highlight, or when a figure is hard to read without it.

Figures are short scripts with real numbers. The result is inline SVG that follows the text colour of the page, or an `.svg` file. The Python and JavaScript libraries have no dependencies.

## What it looks like

**Stacked parts:** a package with HBM (high-bandwidth memory), as a slanted line drawing.

![Slanted view of a package. A processor stands between four HBM stacks on an interposer, which lies on a package substrate.](examples/figures/hbm-package.svg)

One HBM stack, drawn apart to show the vertical connections (TSVs) between the dies. DRAM die 3 reads, and its data goes down to the base die.

![HBM stack drawn apart: four DRAM dies above a base die, joined by TSVs in the middle. DRAM die 3 is grey.](examples/figures/hbm-stack.svg)

**Swimlanes over time:** who runs, who waits, and why.

![Swimlanes. A device raises an interrupt at 10 µs. The handler runs from 12 to 16 µs and wakes the driver task, which runs from 20 to 34 µs. The logger task waits meanwhile.](examples/figures/interrupt-latency.svg)

**Processors:** the datapath of a pipelined CPU, with register file, ALU, multiplexers, forwarding unit and hazard unit. Solid lines carry data, dashed lines carry control signals, and grey bars are the pipeline registers.

![Datapath of a CPU with five stages: PC and instruction memory, control unit and register file, forwarding multiplexers and ALU, data memory, and the multiplexer for write back. A forwarding unit and a hazard unit stand below.](examples/figures/cpu-datapath.svg)

Instructions in such a pipeline: fetch (F), decode (D), execute (E), memory (M) and write back (W). The add needs the loaded value, so it waits for one cycle (grey).

![Four instructions in clock cycles 1 to 9. The add needs the value of the load before it, so it waits for one cycle, and so does the instruction behind it.](examples/figures/pipeline-cycles.svg)

A page-table walk. Each entry holds the address of the next table:

![Page-table walk. Entry 1 of the L0 table points to the L1 table, entry 5 there to the L2 table, entry 3 to the L3 table, and entry 26 to a 4 KB page.](examples/figures/page-walk.svg)

A cache and a DMA engine. A read that comes too early leaves a stale copy in the cache:

![The CPU invalidates a buffer and starts a DMA. A speculative read brings old data into the cache, so the CPU must invalidate again before it reads the new data.](examples/figures/dma-cache.svg)

**Headers and registers, 32 bits to a row:** the PCI configuration space of a device. The width of each field follows from its number of bits.

![The first 64 bytes of the PCI configuration space in 16 rows of 32 bits, from Device ID and Vendor ID at 0x00 to the interrupt fields at 0x3C.](examples/figures/pci-config.svg)

**Software and firmware:** layers, queues, trees, memory maps, registers, boot chains.

![Ring buffer with eight slots, drawn as a ring and as it lies in memory. Slots 6, 7, 0, 1 and 2 are full. Tail is 6 and head is 3.](examples/figures/ring-buffer.svg)

**Calculations with labelled numbers:** every number has its name, and the stronger block is the one to look at.

![Frame time at 60 frames per second. 16.7 ms minus 9.0 ms for game logic and 6.2 ms for drawing leaves 1.5 ms. With shadows, drawing takes 8.9 ms and 1.2 ms are missing.](examples/figures/frame-budget.svg)

**State machines, plots, waveforms and circuits:**

![State machine. IDLE goes to SEND on start, SEND goes to WAIT on sent. A timeout leads back to SEND, and an ack leads back to IDLE.](examples/figures/sender-states.svg)

![Timing diagram. REQ rises at 5 ns, ACK rises 9 ns later at 14 ns. REQ falls at 22 ns and ACK falls at 30 ns.](examples/figures/handshake.svg)

![Circuit of a CMOS inverter. A PMOS transistor from VDD to output Y, and an NMOS transistor from Y to ground. Input A drives both gates.](examples/figures/cmos-inverter.svg)

All values are illustrative. To see all 53 examples, clone the repository and open `index.html`:

```sh
git clone https://github.com/shpark/plain-figures
cd plain-figures
```

## Quick start in Python

You need Python 3 (tested with 3.11 and 3.13). Save this as `quick.py` in the main folder of the repository:

```python
import sys
sys.path.insert(0, "skills/plain-figures/scripts")
from plainfig import figure, main, waveform

@waveform("pulse", "Enable pulse", "EN is high from 10 to 30 ns.", "EN is high for 20 ns. Illustrative values, to scale.",
          scale=[(0, 0), (40, 620)], unit="ns", ticks=[0, 10, 30, 40])
def _(w):
    w.bit("EN", 0, [10, 30])
    w.span(10, 30, "20 ns")

@figure("path", "Data path", "A sensor sends data to a filter.", "The filter reads the sensor.")
def _(f):
    f.box(0, 0, 120, 50, "Sensor", name=True)
    f.box(200, 0, 120, 50, "Filter", name=True)
    f.line((120, 25), (200, 25), arrow="end")

main("out")
```

```sh
python3 quick.py
```

For each figure this writes two files:

- `out/pulse.svg`, black on white, for an image link as in this README. The caption is not in it.
- `out/pulse.html`, a `<figure>` with its caption. Paste it into a page that loads `skills/plain-figures/assets/plain-figures.css`. If the page has its own background colour, set the CSS variable `--figure-bg` to it. If the page can be dark, it must also say so with `color-scheme`: see [Dark pages](docs/DESIGN.md#dark-pages).

`symbols.py` in the same folder adds circuit symbols: capacitor, diode, transistors, gates and more.

## Quick start in JavaScript

Use `plainfig.js` only for figures that change in the browser. It has the same methods as the Python library. Named arguments go into an object at the end. Save this as `quick.html` in the main folder:

```html
<!doctype html>
<meta charset="utf-8">
<title>Pulse</title>
<link rel="stylesheet" href="skills/plain-figures/assets/plain-figures.css">
<label>Pulse end <input type="range" id="end" min="15" max="35" value="30"></label>
<div id="place"></div>
<script type="module">
import { show, waveform } from "./skills/plain-figures/scripts/plainfig.js";

const end = document.querySelector("#end");
const draw = () => {
  const t = end.valueAsNumber;
  show(document.querySelector("#place"), waveform("pulse", "Enable pulse",
    `EN is high from 10 to ${t} ns.`, `EN is high for ${t - 10} ns. Illustrative values, to scale.`,
    { scale: [[0, 0], [40, 620]], unit: "ns", ticks: [0, 10, 20, 30, 40] },
    w => { w.bit("EN", 0, [10, t]); w.span(10, t, `${t - 10} ns`); }));
};
end.addEventListener("input", draw);
draw();
</script>
```

Browsers load modules only from a web server. Start one, then open <http://127.0.0.1:8000/quick.html>:

```sh
python3 -m http.server --bind 127.0.0.1
```

`examples/interactive.html` is a larger example.

## Install the skill

The folder `skills/plain-figures` is complete in itself. Copy it into the skills folder of your agent. For Claude Code:

```sh
mkdir -p ~/.claude/skills
cp -r skills/plain-figures ~/.claude/skills/
```

Then ask for a figure, for example "draw how the interrupt wakes the task as a plain figure". The agent finds a table for choosing the kind of figure, the working order and the style rules in [SKILL.md](skills/plain-figures/SKILL.md). They are useful for people too.

## Use in mdBook

1. Copy `plain-figures.css` beside `book.toml` and add it there:

   ```toml
   [output.html]
   additional-css = ["plain-figures.css"]
   ```

2. Write the figures into a folder `figures` beside the chapter.
3. Put this on its own line in the chapter, with an empty line before and after:

   ```text
   {{#include figures/pulse.html}}
   ```

Use each figure name once in the whole book. The print page joins all chapters, and the ids come from the names.

## Examples, checker and test

Draw all examples again and build `index.html`:

```sh
python3 examples/build.py
```

Find cut, crossed, overlapping or too wide labels. The checker needs a browser:

```sh
pip install playwright
playwright install chromium
python3 skills/plain-figures/scripts/check_figures.py index.html --shots shots
```

It also saves three pictures in `shots`: light, dark and phone. Look at them: the checker sees only labels, not wrong lines. For a page that loads `plainfig.js`, start a web server and give the checker the `http://` address.

Compare the Python and the JavaScript library. This needs Node.js 18 or newer:

```sh
node tests/same.mjs
```

[docs/DESIGN.md](docs/DESIGN.md) explains how the kit is built: what Python does, what JavaScript does, and how they stay the same.

## What it does not do

- No automatic layout. You give the positions or the times. Only waveforms and swimlanes place their rows themselves.
- No sequence diagrams or simple flowcharts. [Mermaid](https://mermaid.js.org) does them better, and GitHub shows them directly.
- No colour themes, icons or animation, and no shaded or rotating 3D. Slanted line drawings of stacked parts are possible.
- No circuit simulation, and no check that a figure is correct.
- No import of netlists, waveform files or Mermaid, and no PNG or PDF files.
- No figures wider than 760 px. Split them.

## Licence

[MIT](LICENSE)
