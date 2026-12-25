#!/usr/bin/env python3
"""Draw all examples into examples/figures/ and make the gallery index.html. Run: python3 examples/build.py"""
import importlib
import sys
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "skills" / "plain-figures" / "scripts")]
import plainfig

CHAPTERS = [("swimlanes", "Swimlanes over time"), ("software", "Software"), ("firmware", "Firmware"),
            ("waveforms", "Waveforms"), ("processor", "Processors, caches and address translation"), ("headers", "Headers"), ("circuits", "Circuits"), ("plots", "Plots"), ("calculations", "Calculations with labelled numbers"), ("stacks", "Stacked parts"), ("blocks", "Blocks, states and sketches"), ("design", "How Plain Figures works")]
body = []
for module, heading in CHAPTERS:
    if not (HERE / f"{module}.py").exists():
        continue
    start = len(plainfig.FIGURES)
    importlib.import_module(module)
    body.append(f'<h2 id="{module}">{heading}</h2>\n<p>Source: <a href="examples/{module}.py">examples/{module}.py</a></p>')
    for entry in plainfig.FIGURES[start:]:
        body.append(f"<h3>{escape(entry[1])}</h3>\n{plainfig.render(entry)[0]}")
plainfig.main(HERE / "figures")
(HERE.parent / "index.html").write_text(f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Plain Figures: examples</title>
<link rel="stylesheet" href="skills/plain-figures/assets/plain-figures.css">
<style>
:root {{ color-scheme: light dark; --figure-bg: #fff; --ink: #111; }}
@media (prefers-color-scheme: dark) {{ :root {{ --figure-bg: #161923; --ink: #ccd; }} }}
@media print {{ :root {{ color-scheme: light; --figure-bg: #fff; --ink: #111; }} h2, h3, h2 + p {{ break-after: avoid; }} }}
body {{ max-width: 760px; margin: 2rem auto; padding: 0 1rem; background: var(--figure-bg); color: var(--ink); font: 16px/1.5 "Open Sans", system-ui, sans-serif; }}
a {{ color: inherit; }}
</style>
<h1>Plain Figures: examples</h1>
<p>One more, redrawn in the browser: <a href="examples/interactive.html">setup slack with two sliders</a> (needs a web server).</p>
{chr(10).join(body)}
</html>
""", encoding="utf-8")
