"""How Plain Figures itself works. These figures belong to docs/DESIGN.md."""
from plainfig import figure


@figure("design-paths", "Python draws once, JavaScript draws again",
        "Above: your script calls plainfig.py, which writes NAME.svg for a README and NAME.html for a web page. Below: a script in the page calls plainfig.js, which puts a figure into the page. "
        "The reader moves a slider, and the script in the page draws the figure again. The style file plain-figures.css is copied into NAME.svg by plainfig.py, and both web pages load it.",
        "Solid: figures and calls. Dashed: the style, one file for both languages. Python copies it into every SVG file; web pages load it.")
def _(f):
    go = lambda *p, cls="wave": f.line(*p, cls=cls, arrow="end")
    f.text(0, 0, "Python: on your computer, once", "start", "name")
    f.box(0, 65, 130, 50, "your script")
    f.box(190, 65, 140, 50, "plainfig.py", name=True)
    f.box(410, 20, 120, 50, "NAME.svg")
    f.box(410, 110, 120, 50, "NAME.html")
    f.box(600, 20, 144, 50, "README", "or image link")
    f.box(600, 110, 144, 50, "web page", "or mdBook")
    go((130, 90), (190, 90))
    f.line((330, 90), (370, 90))
    f.dot(370, 90)
    for y in (45, 135):
        go((370, 90), (370, y), (410, y))
        go((530, y), (600, y))

    f.box(175, 185, 170, 50, "plain-figures.css", name=True)
    go((260, 185), (260, 115), cls="wave second")
    f.line((345, 210), (672, 210), cls="wave second")
    f.dot(672, 210)
    go((672, 210), (672, 160), cls="wave second")
    go((672, 210), (672, 300), cls="wave second")

    f.text(0, 275, "JavaScript: in the browser, after every change", "start", "name")
    f.box(0, 300, 130, 50, "script", "in the page")
    f.box(190, 300, 140, 50, "plainfig.js", name=True)
    f.box(410, 300, 120, 50, "figure")
    f.box(600, 300, 144, 50, "web page")
    for a, b in ((130, 190), (330, 410), (530, 600)):
        go((a, 325), (b, 325))
    go((672, 350), (672, 390), (65, 390), (65, 350))
    f.text(368, 382, "the reader moves a slider")


@figure("design-steps", "From a drawing function to the files",
        "A function under @waveform gets a Wave, which takes times and places its rows itself. A function under @figure gets a Fig, which takes pixels. "
        "Both collect SVG elements, and svg() joins them. render() adds the caption and gives NAME.html. standalone() adds the style and gives NAME.svg.",
        "JavaScript has the same steps as far as render(). There, show() puts the HTML into the page, and no files are written.")
def _(f):
    go = lambda *p: f.line(*p, arrow="end")
    for y, a, b, c in ((0, "@waveform", "Wave", "takes times"), (90, "@figure", "Fig", "takes pixels")):
        f.box(0, y, 104, 50, a)
        f.box(144, y, 120, 50, b, c, name=True)
        go((104, y + 25), (144, y + 25))
        f.line((264, y + 25), (290, y + 25), (290, 70))
    f.dot(290, 70)
    go((290, 70), (316, 70))
    f.box(316, 45, 90, 50, "svg()", "joins")
    f.line((406, 70), (432, 70))
    f.dot(432, 70)
    for y, a, b, c in ((0, "render()", "adds the caption", "NAME.html"), (90, "standalone()", "adds the style", "NAME.svg")):
        go((432, 70), (432, y + 25), (458, y + 25))
        f.box(458, y, 142, 50, a, b)
        go((600, y + 25), (640, y + 25))
        f.box(640, y, 104, 50, c)


@figure("design-scale", "From time to position in a Wave",
        "The horizontal position over time, with the knots 0 ns at 0 px, 20 ns at 250 px, 80 ns at 370 px and 100 ns at 620 px. Between two knots the line is straight.",
        "The dots are the knots of scale=[(0, 0), (20, 250), (80, 370), (100, 620)]. The quiet time from 20 to 80 ns gets only 120 of the 620 px. A scale with two knots is one straight line: such a figure is to scale.")
def _(f):
    knots = [(0, 0), (20, 250), (80, 370), (100, 620)]
    X, Y = lambda t: 4.6 * t, lambda x: 230 - .35 * x
    f.axes(X(0), X(100), Y(0), Y(620), [(X(t), str(t)) for t, _ in knots], [(Y(x), str(x)) for _, x in knots], "Time (ns)", "Position (px)")
    f.line(*[(X(t), Y(x)) for t, x in knots])
    for t, x in knots:
        f.dot(X(t), Y(x), 4)
    f.lab(X(50), Y(310) - 14, "quiet time")


@figure("design-test", "How the test compares both languages",
        "tests/same.mjs holds one list of drawing calls. plainfig.py and plainfig.js both draw it, and the test compares the two texts line by line.",
        "Both libraries draw the same calls, and every character of the result must be the same.")
def _(f):
    go = lambda *p: f.line(*p, arrow="end")
    f.box(0, 45, 130, 50, "list of calls", "in same.mjs")
    f.line((130, 70), (160, 70))
    f.dot(160, 70)
    for y, s in ((0, "plainfig.py"), (90, "plainfig.js")):
        go((160, 70), (160, y + 25), (190, y + 25))
        f.box(190, y, 120, 50, s, name=True)
        go((310, y + 25), (350, y + 25))
        f.box(350, y, 90, 50, "SVG text")
    go((440, 25), (535, 25), (535, 45))
    go((440, 115), (535, 115), (535, 95))
    f.box(480, 45, 110, 50, "compare", "each line")
