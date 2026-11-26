# Native SVG elements

FigWorks constructs SVG elements through lightweight factories and appends
them to the document as editable `lxml` nodes. All factories accept `id=`,
`class_=`, and additional SVG attributes; underscores in keyword arguments are
converted to hyphens.

## Shapes

```python
from figworks.elements import circle, ellipse, line, path, polyline, rect

line(x1=0, y1=0, x2=10, y2=10)
rect(x=0, y=0, width=20, height=10)
circle(cx=5, cy=5, r=2)
ellipse(cx=5, cy=5, rx=3, ry=2)
polyline([(0, 0), (5, 5), (10, 0)])
path("M 0 0 L 10 10")
```

## Text

Multi-line strings are split into `<tspan>` runs automatically.

```python
from figworks.elements.text import text_element

text_element("Line one\nLine two", x=10, y=20, font_size="8pt")
```

## Arrows

```python
from figworks.elements.arrows import line_arrow, ensure_arrow_marker

head = ensure_arrow_marker(document, "#c2185b", length=8, width=8)
line_arrow(0, 0, 10, 10, marker=head.get("id"), stroke="#c2185b")
```

A head is defined once in the document's `<defs>` for each colour and shape,
in stroke widths so it grows with its line, and shared by the arrows that use
it. `fig.arrow` does this for you, shaping the head by the style's `arrow`
tokens.

## Adding through the figure

The same elements can be added through `Figure` methods, which take the same
arguments and append the element to the document:

```python
fig.rect(x=5, y=5, width=20, height=10, id="box")
fig.circle(cx=5, cy=5, r=2, fill="red")
fig.line(x1=0, y1=0, x2=10, y2=10)  # the theme's ink and data line weight
fig.polyline([(0, 0), (5, 5), (10, 0)], stroke_width="1pt")
```

Lines, polylines, paths, and arrows are stroked in the theme's ink at its data
line weight unless you pass `stroke` or `stroke_width`, and a polyline is left
unfilled unless you pass `fill`. Rectangles, circles, and ellipses take exactly
the attributes you pass. Text and panel labels take their font, size, and
weight from the theme.

Attributes can be written in Python spelling (`text_anchor`, `font_size`) or,
through a dictionary, in SVG spelling:

```python
fig.text("title", "20mm", "10mm", **{"text-anchor": "middle", "font-size": "8pt"})
```

Giving one attribute in both spellings is an error. `None` omits an
attribute, a theme default included: `fig.text("x", 0, 0, font_family=None)`
inherits its family from the enclosing SVG.
