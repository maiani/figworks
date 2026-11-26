# Styles

A publication's look belongs in one document. A `style.md` holds the design
tokens in its YAML frontmatter and the style guide in its Markdown body: the
numbers for the code, the reasons for the people and agents making figures.

```markdown
---
base: aps
page:
  column: 86mm
color:
  spin_up: "#d62828"
  spin_down: "#1f6fd1"
cycle: [spin_up, spin_down]
rcparams:
  axes.grid: false
---

# Altermagnetic dot figures

Red is always s = +1 and blue s = -1, in every figure ...
```

Use it wherever FigWorks takes a theme:

```python
from figworks import Figure, FigureCollection, load_theme
from figworks.matplotlib import theme_rc

theme = load_theme("style.md")
plt.rcParams.update(theme_rc(theme))  # Matplotlib, words and math alike
fig = Figure(width=theme.page["column"], height="60mm", theme=theme)
FigureCollection(outdir=HERE / "figures", style=HERE / "style.md")
```

## Bases

A style states only what differs from its `base`, which is a built-in name or
the path of another `style.md`, relative to the file naming it. Chains are fine:
a journal style, a thesis built on it, a chapter built on the thesis. Every
chain ends at `paper`, which sets every token.

| Built-in | For | Column | Body / ticks | Face |
| --- | --- | --- | --- | --- |
| `paper` | the default: any journal column | (none) | 8 / 7 pt | TeX Gyre Heros |
| `presentation` | slides | (none) | 11 / 10 pt | TeX Gyre Heros |
| `nature` | Nature and its research journals | 89 mm, 183 mm | 7 / 6 pt | TeX Gyre Heros |
| `aps` | Physical Review, PRL, PRX | 86 mm, 178 mm | 8 / 7 pt | TeX Gyre Termes |
| `ieee` | IEEE transactions and proceedings | 88.9 mm, 182 mm | 8 / 8 pt | TeX Gyre Termes |

The journal styles follow each journal's published figure guidelines, cited in
their own prose (`src/figworks/styles/*.md`). Where a guideline leaves the look
open, each takes the one its journal's figures share: `nature` sets bold sans
letters a, b on clean axes; `aps` sets serif type matching the text, roman
letters (a), (b), and inward ticks on all four sides. Check the current guidelines
before submission; journals revise them.

## Tokens

| Key | Holds | Example |
| --- | --- | --- |
| `font` | `family`, and sizes `size`, `label`, `tick`, `title`, `legend`, `panel_label` | `size: 8pt` |
| `line` | weights: `data` curves, axes `frame` and ticks, `hairline` grids | `frame: 0.5pt` |
| `color` | colours named by meaning; `ink` is required | `spin_up: "#d62828"` |
| `cycle` | the plot colour cycle, by colour name or literal colour | `[spin_up, spin_down]` |
| `marker` | marker size | `3pt` |
| `arrow` | `head_length` and `head_width` of `Figure.arrow`, in stroke widths | `head_width: 6` |
| `panel_label` | panel letters: `format` with `{}` for the letter, CSS `weight`, offset `dx`, `dy` from the labelled corner | `format: "({})"` |
| `page` | named lengths, kept as written | `column: 86mm` |
| `matplotlib` | Matplotlib styles or `.mplstyle` files layered underneath | `./cosmetics.mplstyle` |
| `rcparams` | raw Matplotlib settings, applied last | `axes.grid: true` |
| `math` | `mathtext` (default) or `latex`: how Matplotlib sets math | `math: latex` |
| `tex` | `engine` and `preamble` for VecTeX; `matplotlib` for `math: latex` | see below |

Lengths take `pt`, `mm`, `cm`, `in`, or `px`; a bare number is points. Nested
keys merge with the base key by key; lists and values replace it.

## Matplotlib settings

`theme.rc()`, which `theme_rc` returns, layers three things over Matplotlib's
defaults:

1. the `matplotlib` styles of the whole chain, base first;
2. the settings the tokens imply: font family and math fonts, the size scale,
   line weights, marker size, ink for text, frames, and ticks, and the cycle;
3. `rcparams`, the escape hatch for anything the tokens do not cover.

A misspelt setting, `rcparams` key, or Matplotlib style name is reported when
the style is loaded, not halfway through a build.

### Mathtext

By default (`math: mathtext`) Matplotlib sets math itself: letters in the text
face (`mathtext.fontset: custom`, with `rm`, `it`, `bf`, and `sf` in the theme
family), `\mathcal` in TeX's calligraphic capitals (`mathtext.cal: cmsy10`),
and every symbol the face lacks (∫, ′, ⟨⟩, ∝, ...) from Matplotlib's bundled
Computer Modern (`mathtext.fallback: cm`). Nothing beyond the text face needs
installing: FigWorks writes math that fontconfig cannot render as glyph
outlines, so PDF and PNG show it exactly as Matplotlib drew it; see
[Export](export.md#math-that-the-text-face-cannot-cover). Override any of these
in `rcparams`, for example `mathtext.fallback: stixsans`.

Mathtext is a subset of TeX, not TeX, so math that VecTeX renders can fail in
a plot: `\boldsymbol` works, `\bm` from the `bm` package does not. FigWorks
reports such a label as Matplotlib's mathtext failing; rewrite it, or switch
the style to `math: latex`.

### LaTeX math

`math: latex` has Matplotlib typeset all its text, words and math, with LaTeX
(`text.usetex`), in the theme's TeX font setup:

```yaml
font:
  family: Latin Modern Sans
math: latex
```

Built-in setups exist for TeX Gyre Heros (`tgheros` and `sansmath`), TeX Gyre
Termes (`mathptmx` and `tgtermes`), Latin Modern Sans (`lmodern` and
`sansmath`), and Latin Modern Roman (`lmodern`), each after
`\usepackage[T1]{fontenc}\usepackage{amsmath}`. For another face, give the
preamble as `tex.matplotlib`: packages only, no `\documentclass`. Matplotlib
wraps every string in `\sffamily` when the preamble makes sans-serif the
default family (`\renewcommand{\familydefault}{\sfdefault}`), and in
`\rmfamily` otherwise. Prefer `sansmath` to `sfmath` for sans-serif math:
`sfmath` detaches the bar of `\hbar`.

Usetex text reaches the SVG as glyph outlines, so it renders the same
everywhere and needs no font check; FigWorks' own text, such as panel labels,
stays live in `font.family`, which fontconfig must resolve (Latin Modern ships
with TeX Live, and on Debian and Ubuntu as `fonts-lmodern`). Building needs
`latex` and the packages the preamble loads, plus `type1cm` and `cm-super`,
which Matplotlib itself requires (`texlive-latex-extra` and
`cm-super-minimal` on Debian and Ubuntu).

Whenever `text.usetex` is on, from `math: latex` or from `rcparams`, the
preamble FigWorks generates ends with

```latex
\DeclareFontShape{OMX}{cmex}{m}{n}{<->cmex10}{}
```

Matplotlib typesets each string at 100 pt for SVG and PDF and scales it down.
amsmath, which `sansmath` and most math setups load, declares the OMX/cmex
font of ∫, ∑, and large delimiters only up to 24.88 pt, overriding the
scalable declaration Matplotlib's `type1cm` makes, so those symbols would come
out at a quarter of their size (Matplotlib's own PNG, through dvipng, is not
affected). The declaration makes `cmex10` scale freely again. Keep it last if
you enable usetex outside a theme.

## Shared typography and physical sizing

The theme returns plain dictionaries for the producers' own APIs. No sibling
imports FigWorks, and loading these settings does not import optional packages.
Each call returns fresh settings; editing them does not change the theme.

```python
theme = load_theme("aps")
plt.rcParams.update(theme.rc())
plot.update_layout(template=theme.plotly())
equation = vectex.render(r"$E = mc^2$", **theme.vectex())
scene.text(20, (0, 0, 1), "Device", **theme.vecview_text())
circuit = Circuit(100, 60, **theme.vecwire())
circuit.label("Capacitance", (50, 20), **theme.vecwire_label())
```

| Method | Destination | Size units |
| --- | --- | --- |
| `theme.rc()` | Matplotlib rc settings | points |
| `theme.plotly()` | Plotly `template` dictionary | CSS pixels |
| `theme.vectex(role="size")` | VecTeX `render` / `render_many` options | points |
| `theme.vecview_text(role="size")` | VecView `text` / `text2d` keywords | screen pixels |
| `theme.vecwire(unit="pt")` | VecWire `Circuit` keywords | selected circuit unit |
| `theme.vecwire_label(role="size", unit="pt")` | VecWire plain-text `label` keywords | selected circuit unit |

Roles are `size`, `label`, `tick`, `title`, `legend`, and `panel_label`. Use
`theme.length("line.frame", unit="mm")` for a token in `pt`, `px`, or `mm`, or
`theme.px("line.frame")` for pixels. For VecWire, use the **same unit** for the
circuit and its label settings; the label font needs VecWire 0.3 or newer.
Fragment labels retain their own rendered typography.

Plotly templates set fonts, Cartesian axes, legend, color cycle (when specified),
and scatter line/marker sizes. Explicit plot settings override template values.
They do not restyle existing figures forcibly or cover every Plotly trace type.
Matplotlib `rcparams` overrides apply only to Matplotlib.

### TeX fonts

The built-in Heros setup uses `tgheros` and `sansmath` with pdfLaTeX. Termes uses
`tgtermes` and `mathptmx`; Latin Modern Sans and Roman use `lmodern`, the sans
with `sansmath`. These pair text with a compatible TeX math setup;
math glyphs are not promised to match Matplotlib mathtext glyphs exactly.
The TeX packages must be installed (`tex-gyre`, `texlive-fonts-recommended`,
and `texlive-latex-recommended` on Debian/Ubuntu; rendering also needs the
standalone class from `texlive-latex-extra`). For other families, specify a complete preamble
and, if needed, an engine in the same `style.md`:

```yaml
font:
  family: TeX Gyre Termes
tex:
  engine: lualatex
  preamble: |
    \documentclass[10pt,border=0pt]{standalone}
    \usepackage{fontspec}
    \usepackage{unicode-math}
    \setmainfont{TeX Gyre Termes}
    \setmathfont{TeX Gyre Termes Math}
```

Custom preambles are trusted TeX source. They take precedence over the built-in
font setup, so keeping their font choices consistent with `font.family` is the
author's responsibility. An unrecognized family without a preamble raises an
error. Theme settings are opt-in: a `vectex.render(...)` call without them
keeps VecTeX's own defaults.

### Preserve the final type size

A theme selects sizes **before placement**. `fit="content"` scales an entire
source, including its typography and strokes. Use `fit="none"` to retain its
physical dimensions. For Matplotlib, `panel.subplots()` with `fit="axes"`
also preserves the intended size; keep its theme active during creation and
export, because mathtext selects fonts at draw time. For Plotly, choose the
export canvas dimensions in pixels (96 px = 1 inch), then place it unscaled.
For VecView, choose camera scale to size geometry and place the document with
`fit="none"`; its text sizes and stroke widths are screen pixels.

`examples/transmon_figure.py` combines a VecView device, a VecWire circuit,
VecTeX labels, and Matplotlib panels under one theme, with every label at 8 pt.
The graphene figure does the same; the other [gallery](../gallery/index.md)
figures use `nature`, except the vacuum triode, whose look is a style of its own
beside the script: `examples/vintage_style.md` builds an engineering handbook
on `paper` -- template lettering, `FIG. 1` panel labels through `panel_label`,
slender drafting heads through `arrow`, and graph-paper rules through
`rcparams` -- with no design choice left in the script.

## What belongs in the prose

The body is the half code cannot read and people need most: what each colour
means, which weight is for what, the conventions that make figures in one paper
read as a set ("a curve's colour is its spin sector, never its data series").
Write it for a co-author or an agent opening the repository cold.
