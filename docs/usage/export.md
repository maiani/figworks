# Export & display

## Save to a file

`Figure.save` infers the format from the file extension: `.svg`, `.pdf`, or
`.png`.

```python
fig.save("figure.svg")
fig.save("figure.pdf")
fig.save("figure.png", dpi=300)
```

* SVG is written directly as text.
* PDF and PNG are rendered by CairoSVG.
* The page is transparent in every format unless the figure has a
  [background](figure.md#page-background).
* `dpi` controls raster resolution for PNG (default `300`), whatever unit the
  figure size was given in: a px is 1/96 in, so a 96 px wide figure saved at
  `dpi=600` is 600 pixels wide.

Unsupported extensions raise a clear `ValueError`:

```python
fig.save("figure.gif")  # ValueError: Unsupported export format: .gif
```

## Fonts

Text stays live `<text>` in the SVG, so labels remain editable in Inkscape. The
price is that how it looks depends on the fonts of the machine that renders it.
FigWorks keeps that under control in two ways.

**One typeface.** The theme's `font_family`, TeX Gyre Heros by default, is set
on the figure's root, so every source that names no font inherits it. Give
Matplotlib the same face, words and math alike, once at the top of a script:

```python
import matplotlib.pyplot as plt
from figworks.matplotlib import theme_rc

plt.rcParams.update(theme_rc())  # also sets the theme's base font size
```

Apply it globally, or keep `panel.add` inside the `rc_context` with the plotting
code: Matplotlib chooses math fonts when it draws the figure, which for
FigWorks is when the plot is placed. VecTeX equations are glyph outlines and need no font.
VecView's `text` defaults to DejaVu Sans; pass `font_family` to match.

TeX Gyre Heros is a free Helvetica clone. It ships with TeX Live, and on Debian
and Ubuntu as `fonts-texgyre`. To use another face, set it in a
[`style.md`](styles.md):

```markdown
---
font:
  family: Source Sans 3
---
```

**No silent substitution.** Before writing PDF or PNG, `save` checks every run
of text: that the first family of its `font-family` (the only one CairoSVG
uses), in its weight and style, resolves through fontconfig to a file of that
family, and that the file has a glyph for every character. Otherwise it raises
`FontError` naming each problem, and writes nothing:

```text
figworks.fonts.FontError: this figure would not render as written:
  TeX Gyre Heros:weight=regular:slant=roman: no glyph for 'ⱼ' U+2C7C in .../texgyreheros-regular.otf
  Nope Sans:weight=regular:slant=roman: not installed; it would render as Noto Sans (...)
```

A generic family such as `sans-serif` is reported too, since it renders as a
different font on every machine. The check needs fontconfig's `fc-match` and
`fc-query`, which come with fontconfig on Linux and with Homebrew's on macOS.
SVG output is not checked: its fonts are the viewer's concern.

If a font is installed but reported as rendering as something unrelated, the
fontconfig cache may be stale: `fc-cache -f` rebuilds it.

The CSS `font` shorthand (`style="font: italic 8px 'cmex10'"`), which
Matplotlib before 3.10 wrote for all text and other tools still write, counts
as the longhand properties it stands for, in declaration order. CairoSVG on its
own would apply a shorthand's family only where no ancestor sets
`font-family`, and every FigWorks root does, so export first rewrites
shorthands as longhands: the PDF and PNG then show what the SVG names, and the
check tests that. A shorthand FigWorks cannot read, such as a system font
(`font: caption`), is reported as a problem. A `font="..."` attribute is not an
SVG presentation attribute, browsers ignore it, and so does export.

### Math that the text face cannot cover

A text face has letters, digits, and some symbols, not ∫, ′, ⟨⟩, or ∝.
Matplotlib's mathtext draws what the face lacks from fonts bundled inside
Matplotlib (Computer Modern by default, `mathtext.fallback`), and writes those
runs as text naming them, `cmex10` or `cmsy10`, with each glyph's code in that
font. Fontconfig cannot see those fonts, so as text they cannot render.

FigWorks therefore writes a math expression as glyph outlines when any of its
runs would fail the check above on this machine, and as live text otherwise:
`$x^2$` in the theme face stays editable, `$\int K\,dx$` becomes paths drawn
from the exact fonts Matplotlib laid it out with. This needs nothing installed
beyond the text face, works the same on every machine, and keeps the
guarantee: everything left as text is checked, everything outlined is what
Matplotlib drew. Ordinary text is never outlined; a missing text face still
raises `FontError`. Without fontconfig's tools all math is outlined.
`mpl_to_svg(fig, math="text")` keeps all math live (export then raises where it
cannot render), and `math="path"` outlines all of it.

The theme takes `\mathcal` from TeX's calligraphic capitals (`cmsy10`,
bundled with Matplotlib) rather than the generic `cursive` family, which
fontconfig maps to whatever script face a machine happens to have. To typeset
all plot text with LaTeX instead, set [`math: latex`](styles.md#latex-math) in
the style; its text is glyph outlines, so only FigWorks' own labels are checked.

## Export an SVG string

```python
fig.document.to_string()
```

## Display inline (notebooks)

Render an SVG, a Matplotlib figure, or a FigWorks figure directly in a Jupyter
notebook.

```python
from figworks import display_svg

display_svg(fig)  # a figworks Figure
display_svg(mpl_fig)  # a Matplotlib figure
display_svg(svg_text)  # a raw SVG string
```

`display_svg` renders the SVG as an inline image. When IPython is not
available, it prints the SVG source to the terminal instead.
