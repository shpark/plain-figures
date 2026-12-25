# Design of Plain Figures

This page explains how the kit is built and why: what Python does, what JavaScript does, and what keeps them the same. The [README](../README.md) shows how to use it. All figures here are drawn with the kit itself, by [examples/design.py](../examples/design.py).

## Two languages, two jobs

![Above: your script calls plainfig.py, which writes an SVG file for a README and an HTML file for a web page. Below: a script in a web page calls plainfig.js, which draws the figure again whenever the reader moves a slider. Both use plain-figures.css.](../examples/figures/design-paths.svg)

Solid lines are figures and calls. Dashed lines are the style.

**Python draws figures that do not change.** You run a script once, and it writes files. The reader needs no JavaScript, so the figures also work on GitHub, in print and in an mdBook. This is the normal case.

**JavaScript draws figures that the reader can change**, for example with a slider. It runs in the browser and draws the whole figure again after each change. It writes no files.

If a figure never changes, use Python, also when it stands on a page that has JavaScript.

## What each file does

| File | Language | Job |
|---|---|---|
| `scripts/plainfig.py` | Python | The library: shapes, waveforms, swimlanes, plots, and writing the files |
| `scripts/plainfig.js` | JavaScript | The same methods for the browser, and `show()`, which puts a figure into a page |
| `scripts/symbols.py` | Python | More circuit symbols. There is no JavaScript version |
| `scripts/check_figures.py` | Python | Opens a page in a real browser and looks for label problems |
| `assets/plain-figures.css` | CSS | All line widths, letter sizes, greys and colours |
| `SKILL.md` | Text | Tells an AI agent which figure to choose, and the style rules |
| `examples/` | Python | The gallery. `build.py` draws it and writes `index.html` |
| `tests/same.mjs` | JavaScript | Compares the two libraries |

The first six are in `skills/plain-figures`. That folder is complete in itself, so you can copy it alone. Both libraries use only what their language brings along. Only the checker needs something extra: Playwright and a browser.

## From a function to a file

![A function under @waveform gets a Wave, and one under @figure gets a Fig. svg() joins the elements. render() adds the caption and gives the HTML file. standalone() adds the style and gives the SVG file.](../examples/figures/design-steps.svg)

A figure is a small function that calls drawing methods. Each method adds SVG elements to a list, and `svg()` joins them. There are two kinds of canvas:

- **`Wave` takes times.** It is for waveforms and swimlanes. You give the time of each change, and `Wave` finds the position. It also places the rows, one below the other.
- **`Fig` takes pixels.** It is for everything else. You choose the positions, and `Fig` cuts the picture to its contents, so that all margins are equal.

There is no automatic layout for `Fig`. A figure in a book must look the same after every build, and a person or an agent can move one box without moving the others.

The two files contain the same drawing, but differ in what they bring along:

| | `NAME.html` | `NAME.svg` |
|---|---|---|
| Use | inside a web page | as an image |
| Colours | follow the page, also a dark one | black on white |
| Style | the page loads the CSS file | copied into the file |
| Caption | included | not included: write it as text |
| Narrow screen | scrolls sideways | the page makes it smaller |

## Time becomes position

![Position over time. The knots are 0 ns at 0 px, 20 ns at 250 px, 80 ns at 370 px and 100 ns at 620 px.](../examples/figures/design-scale.svg)

`Wave` gets a list of knots, each a time and its position. Between two knots the line is straight. With two knots, the figure is to scale. With more, a long quiet time can be made short, as here from 20 to 80 ns, and the caption must then say "not to scale".

The positions come from numbers and not from the eye, so an edge at 12 ns stands at 12 ns.

## One style file

The libraries write only class names, such as `wave` for a line or `bar` for a grey area. How these look is decided in `plain-figures.css` alone. A change there changes every figure, in both languages. SVG files hold a copy, so build them again after a change.

Lines and letters take the text colour of the page, and grey is that colour made partly transparent. This is why a figure fits a light and a dark page without a second version.

### Dark pages

A few colours need a second value on a dark page: the blue, orange and red highlights are brighter there, and the light grey is a little stronger. The CSS function `light-dark()` chooses between the two by the `color-scheme` of the page. So a page that can be dark must set it:

| The page | What to write |
|---|---|
| follows the system of the reader | `:root { color-scheme: light dark; }` |
| has its own switch | `color-scheme: dark` or `light`, set by the switch |
| is an mdBook | nothing, its themes do it |

`color-scheme` is used instead of `@media (prefers-color-scheme)` because the media query knows only the system of the reader, not a switch in the page. If a dark page does not set it, the lines and letters are still right, because they take the text colour of the page. Only the greys and highlights are then the ones for a light page.

SVG files contain only the light values, and paper gets them too.

## Keeping both languages the same

![One list of drawing calls goes to plainfig.py and to plainfig.js. The test compares the two SVG texts line by line.](../examples/figures/design-test.svg)

`plainfig.js` is a port of `plainfig.py`. Two copies of the same code drift apart, so `tests/same.mjs` draws the same calls with both and compares every character. It also reports a method of `Fig` or `Wave` that exists only in Python, or that the test does not draw.

That is why `plainfig.js` contains its own rounding: Python and JavaScript round and print some numbers differently.

To change a method:

1. Change `plainfig.py` and `plainfig.js` together.
2. Add a case to `tests/same.mjs`, and run `node tests/same.mjs`.
3. Run `python3 examples/build.py`, then the checker on `index.html`.
4. Look at the figures.

## What finds which mistake

| Mistake | Found by |
|---|---|
| A figure is too wide, a time is outside the scale, or a text does not fit into its lane | The library: it stops with an error |
| The two languages draw different things | `tests/same.mjs` |
| A label is cut, crossed by a line, on top of another one, or wider than its box | `check_figures.py` |
| An arrow points the wrong way, or a statement is wrong | Only a person or an agent who looks at the figure |

The checker uses a real browser because only a browser knows how wide a text really is. The libraries only estimate it from the number of letters. The checker sees only figures inside a page (`NAME.html`), not images.
