# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

Planned version: 0.13.0 (beta).

### Added

- `Figure(cache_dir=...)` reuses SVGs from sources and builders that provide
  a versioned `svg_cache_key()`. Sources with unknown inputs render fresh.
- A Gaussian-beam gallery figure, the first drawn in perspective: the beam
  passes through three cross-sections, each mapping its intensity on one
  shared scale in colour bands lifted into the plane as scene geometry, beside
  the beam radius and the transverse profiles from the same paraxial model.
  It needs VecView's `PerspectiveCamera`.
- A scene drawn with a VecView `PerspectiveCamera` composes like any other.
  `fill_plane` refuses a plane reserved under one, before changing the
  document: no affine transform places content there, and FigWorks does not
  project content.

### Changed

- The microring gallery figure draws its circulation arrow with VecView 0.6's
  `line_arrow`, so the head sits on the end of the arc, as the script meant,
  instead of past it, and the script no longer works out the tangent itself.
  It now needs VecView 0.6 or later.
- FigWorks requires svg.py 1.9, lxml 5, and CairoSVG 2.8 or newer. With an
  older svg.py the figure root carried a stray `extra` attribute, and an older
  CairoSVG cut PNGs a pixel short of the requested size.
- Development tools are a `dev` dependency group instead of an extra:
  `python -m pip install -e . --group dev` (pip 25.1 or newer).

## [0.12.0] - 2026-11-26

### Added

- Python 3.15 is supported and tested in CI, beside 3.12 to 3.14.
- Preflight checks layout. `outside-panel` warns when a `fit="none"` source
  extends beyond the panel or box it was placed in, and by how many
  millimetres, even after its transform has been edited. `outside-page` now
  also covers such sources and text anchors, offsets and transforms included,
  so a panel letter pushed off the canvas is caught.
- An `Anchor` is a coordinate pair: `x, y = panel.nw` and `panel.nw[0]` work.
- Element attributes can be written in SVG spelling through a dictionary,
  `**{"text-anchor": "middle"}`, as well as in Python spelling. Giving one
  attribute in both is an error.
- `Figure.polyline` and `Figure.path` take their points and path data
  positionally, like the element factories.
- The README and getting-started guide show how to install with uv and pixi.
- A `Figure` is itself a source, through `to_svg_document()`: one figure can
  be placed inside another with `add`, without writing it to a file.

### Changed

- `Figure.line`, `polyline`, and `path` are stroked in the theme's ink at its
  data line weight unless `stroke` or `stroke_width` is given, as arrows
  already were, and a polyline is unfilled unless `fill` is given. A line
  without a stroke used to be invisible.
- A label Matplotlib's mathtext cannot typeset raises an error that says so,
  and that mathtext is a subset of TeX, instead of showing only the math.
- A misspelt `rcparams` key or Matplotlib style name in a `style.md` fails when
  the style loads, not when its settings are first applied.
- A `fit="none"` placement records the box it was given, for preflight, in
  `data-figworks-allocation` and `data-figworks-source-box` attributes, and
  through `Panel.add` its panel in `data-figworks-panel`.

### Fixed

- Text and strokes exactly at a preflight threshold no longer warn because a
  placement scale was written rounded; this removed several hundred false
  warnings from the gallery. A script beside such a label is a `small-script`
  note, as intended.
- Preflight reads the embedded images Matplotlib writes, whose base64 data is
  wrapped with whitespace, and `image-unreadable` now says why an image could
  not be read.
- `Figure.fill` on a FigWorks polyline fits the content to its points instead
  of placing it unscaled at the origin.
- The docs match the code again: the `Figure.polyline`/`path` examples, the
  units table for each `fit`, the preflight checks table, and install
  instructions, now from PyPI.
- The bundled authoring skill no longer names an outdated FigWorks version.

## [0.11.0] - 2026-11-09

### Added

- A tenth gallery figure, a vacuum triode drawn as a mid-century tube manual
  would: the electrode assembly cut away and inked as a technical drawing, with
  VecView's turned solids and line art, beside plate and mutual
  characteristics on graph paper. Its look is a style of its own,
  `examples/vintage_style.md`, so the script makes no design choice. It needs
  VecView 0.5 or later, for `revolve` and `Scene.line_art`, and no TeX.

- A harness-independent figure-authoring skill ships with the Python package,
  including planning/review guidance and a portable starter. Install a copy with
  `python -m figworks.skill install DESTINATION`; `--overwrite` refreshes bundled
  files, and `python -m figworks.skill path` locates the source for development.
- A style's `panel_label` sets the panel letters: `format`, with `{}` for the
  letter (`"({})"` gives (a)), CSS `weight`, and the offset `dx`, `dy` from the
  labelled corner. `Figure.label` no longer forces bold or a fixed offset;
  `paper` keeps bold letters 3 mm left of and 2 mm above the corner.
- A style's `arrow` shapes the head of `Figure.arrow`: `head_length` and
  `head_width`, in stroke widths. `paper` keeps the 8 by 8 head.
- `layout_svgs(theme=...)`: cell labels and outlines take the style, the labels
  at its `font.label` size unless `fontsize` is given.

### Changed

- Placeholders are outlined in the style's `neutral` colour at its hairline
  weight, with their label in its family and size, not a fixed grey and the
  renderer's default font.
- `ensure_arrow_marker(document, stroke, length=..., width=...)` takes the
  head's shape, and `line_arrow` the id of the head it ends in (`marker=`).
- `aps` looks like Physical Review: TeX Gyre Termes with math in its italic,
  roman letters (a), (b), and inward ticks, with minor ticks, on all four sides.
  The transmon gallery figure sets its VecTeX labels to match.
- The graphene gallery figure is styled for Physical Review too, so the gallery,
  and the top of the README, show both journal styles.
- The README leads with the graphene figure and three more, from neuroscience,
  economics, and electronics, so it shows all three styles: Physical Review,
  Nature, and the triode's vintage. It links the gallery prominently and walks
  through the graphene figure's code. Its images are the gallery previews, so
  `docs/readme_figure.py` and `docs/images/readme.svg` are gone.
- The transmon gallery figure gives each charge-dispersion plot its own panel
  letter, d and e, and draws the three lowest states on their levels in c.

### Fixed

- Every `Figure.arrow` ends in a head of its own colour; all heads used to take
  the colour of the figure's first arrow.

## [0.10.0] - 2026-11-09

### Added

- `Figure.define(element)` puts an svg.py definition -- a gradient, pattern,
  clip path, or marker -- in `<defs>` and returns its `url(#id)` reference,
  to pass as `fill`, `stroke`, or `clip_path`.
- `math: latex` in `style.md` has Matplotlib typeset all its text, words and
  math, with LaTeX (`text.usetex`) in the theme's TeX font setup, with built-in
  setups for TeX Gyre Heros, TeX Gyre Termes, Latin Modern Sans, and Latin
  Modern Roman, or a `tex.matplotlib` preamble for any other face. Usetex text
  is glyph outlines, so it renders identically everywhere.
- `mpl_to_svg(..., math=...)` and `mpl_svg_context(math=...)`: `"auto"`
  (default) outlines only math that cannot render as text, `"text"` keeps all
  math live, `"path"` outlines all of it.
- `figworks.fonts.parse_font_shorthand`, `expand_font_shorthand`, and
  `for_cairosvg`, the CSS `font` shorthand handling the check and export share.

### Fixed

- SVG imports preserve root IDs, classes, styling, and transforms; definitions
  retain their source inheritance in both figure placement and Matplotlib insertion.
- Sharing identical definitions now preserves nested IDs and keeps separate
  copies when ancestor styling or renamed dependencies change their meaning.
- Comments and processing instructions no longer crash SVG import or preflight,
  and significant whitespace between text spans survives parsing.
- Malformed SVG, duplicate or empty source IDs, nonfinite lengths, and nonpositive
  viewports fail explicitly. Failed placeholder fills keep the previous content
  and label; `Figure.define` checks nested IDs before adding a definition.

- The font check ignored the CSS `font` shorthand, so substitution was silent.
  Matplotlib before 3.10 writes every run of text as `style="font: 8px 'cmex10'"`;
  the check read only `font-family`, took each run for the root's TeX Gyre Heros,
  and passed. CairoSVG itself applies a shorthand's family only where no
  ancestor sets `font-family`, and every FigWorks root does, so it drew those
  runs in TeX Gyre Heros too: `\int` printed as "Z", the prime as "0",
  `\langle`/`\rangle` as "®". The shorthand is now read by the CSS grammar,
  in declaration order; PDF and PNG export rewrite it as longhands before
  CairoSVG renders, so the render, the check, and the SVG agree. An unreadable
  shorthand is a `FontError`. Weights follow CairoSVG: bold is `bold` or 550
  and up.
- Preflight read the shorthand only to give up: any `font:` in an inline style
  skipped the font check and every physical measurement of the figure. It now
  checks fonts and text sizes through the shorthand, and leaves only an
  unreadable one's size unchecked.
- Theme math had no renderable fallback. `theme.rc()` set the text face for
  mathtext and nothing else, so ∫, ′, ⟨⟩, ∝ came from Matplotlib's bundled
  Computer Modern, which fontconfig and CairoSVG cannot see, and `\mathcal`
  from the generic `cursive` family. FigWorks now writes a math expression as
  glyph outlines when any of its runs would fail the font check on this
  machine, and as live text otherwise; ordinary text always stays live and
  checked. Of the options, this is the one that needs no extra fonts, renders
  the same on every machine, and keeps "no silent substitution": configuring
  system math fonts depends on what each machine has installed, and exposing
  Matplotlib's bundled fonts to fontconfig would mean patching the process-wide
  font configuration. The theme also sets `mathtext.cal: cmsy10`, TeX's
  calligraphic capitals.
- With `text.usetex`, ∫, ∑, and large delimiters came out at about a quarter
  size in SVG, PDF, and PNG (not in Matplotlib's own PNG). Matplotlib typesets
  usetex text at 100 pt for paths, and amsmath caps the OMX/cmex font at
  24.88 pt. Every usetex preamble a theme generates now ends with
  `\DeclareFontShape{OMX}{cmex}{m}{n}{<->cmex10}{}`.
- `mpl_to_svg` now rasterizes Matplotlib artists at 300 dpi by default (new `dpi` argument).
  Matplotlib resolves `dpi="figure"` to the creation dpi, so rasterized panels embedded
  at 100 dpi, below the preflight threshold, and `fig.set_dpi` had no effect.

### Changed

- FigWorks requires Matplotlib 3.11 or newer and VecTeX 0.5 or newer.

## [0.9.0] - 2026-10-16

### Added

- Content a source already holds in a slot -- a VecView `Scene.slot` given
  `content=`, such as a VecTeX label's `to_svg_py()` -- keeps its own size when
  the scene is scaled into a panel, as `fill_slot` content does. Labels can be
  pinned where the scene is drawn, with no `fill_slot` pass afterwards; the
  gallery examples do so.
- `Figure(..., background="white")` paints the page: a `<rect id="background">`
  under everything else, so SVG, PDF, and PNG agree. The page stays transparent
  by default. The gallery figures use it, replacing the white canvas the
  gallery and README builders wrapped them in.
- A gallery of nine Nature-style figures from different fields: superconducting
  qubits, graphene, a photonic microring, optical tweezers, the Hodgkin-Huxley
  action potential, an exoplanet transit, a chemical energy landscape,
  Earth's energy balance with the ice-albedo feedback, and shocks in an
  economic production network. Each
  is one self-contained script pairing a VecView schematic with panels computed
  from the model. `examples/gallery.py` builds them, runs the preflight on each,
  and generates the documentation pages; CI's `tex` job builds the gallery.
- Gallery audit supports uniform physical SVG viewports and identifies findings
  by the nearest semantic group.

- Preflight notes a first-level sub- or superscript (0.7 of a label that meets
  the size threshold) as `small-script` information instead of a `small-text`
  warning: a 7 pt label's 4.9 pt scripts cannot be avoided within 5–7 pt.

- Explicit `Figure.check()` publication preflight, with structured errors,
  warnings, and coverage limits for references, fonts, physical sizes, raster
  resolution, export features, resources, and conservative page bounds.

- Theme settings for Plotly, VecTeX, VecView text, and VecWire circuits/labels,
  with explicit physical-unit conversion and custom TeX preambles in `style.md`.
- A mixed-source typography example and a README centered on reproducible,
  reviewable, editable scientific figures.

- Optional `figworks[plotly]` extra and `figworks.plotly.plotly_to_svg` converter
  for static Plotly charts, with normalized SVG ids and trace classes.

### Changed

- Exports credit FigWorks instead of only Matplotlib. Matplotlib panels and
  `save_figure` write "FigWorks vX (Matplotlib vY)" as the SVG and PDF creator
  and PNG software; a composed figure's SVG carries its own Dublin Core creator,
  added on export so the tree being edited stays plain SVG, and its PDF names
  FigWorks as creator.

### Fixed

- Repeated SVG insertions into Matplotlib now resolve colliding IDs and references.

### Removed

- The API-recipe examples (`minimal_svg`, `matplotlib_panel`, `two_panel_figure`,
  `panel_grid`, `matplotlib_bridge`, `vecview_panel`, `vecview_plane_plot`,
  `vecwire_panel`, `plotly_panel`, `shared_typography`), superseded by the
  gallery; the usage guides keep their code snippets.
- `figworks.matplotlib.SVG_METADATA`. The export metadata now also names the
  creator and varies by format, so it is built internally.

## [0.8.0] - 2026-10-08

The first release on PyPI.

### Added

- `Figure.grid` creates named panels with row and column ratios, rectangular
  spans, empty cells, and physical margins and gaps. Returned panels work with
  the existing placement, anchors, and Matplotlib API.
- `examples/transmon_figure.py`, the README figure: a transmon qubit in a
  Physical Review two-column figure, composing a VecView device with TeX labels
  pinned in 3D, a VecWire circuit, and two Matplotlib panels on one grid. It is
  the first example to place VecTeX output.
- `fit="none"` on `Figure.add` and `Panel.add` places a source at the physical
  size its document declares instead of scaling it to the panel, so a circuit
  or equation drawn with 8 pt text prints at 8 pt; larger content overhangs.
  `align` (`"center"`, `"north"`, `"northwest"`, …, the slot names) picks the
  point of the panel it sits on, and with the scaling fits places content in
  the room a kept aspect ratio leaves. The transmon example's circuit, scaled
  to 95 % before, is placed this way, and `vecwire_panel.py`'s, whose labels
  printed at 12 pt beside a plot shrunk to 6.6 pt text, now prints both at
  their drawn size: the circuit unscaled, the plot by its axes frame.
- Tests that place real VecTeX output -- ids, recolouring, a slot label's point
  size -- and a CI job that installs TeX to run them and the transmon example.
  FigWorks had no test of the one sibling it requires.

### Changed

- Use ty for type checking in development and CI instead of mypy.
- VecTeX 0.4 or newer is required; CI had been testing against 0.1.0. Since
  VecTeX 0.3 a label's glyphs use `currentColor`, so recolour a placed label
  with `color`, not `fill`, and size a VecView slot with its `width_px` and
  `height_px`.
- The README is written for the PyPI project page: install from PyPI, absolute
  links pinned to the release tag, and the transmon figure with the code that
  composes it.
- `examples/vecview_panel.py` loses its `background` argument, which only the
  README figure script used.

### Fixed

- Content stretched into a box (`preserve_aspect_ratio=False`) honours a
  viewBox that does not start at the origin. The stretching transform dropped
  the origin shift the uniform one applies, so such content -- every VecView
  scene, whose viewBox is fitted to its drawing -- landed offset by it.
- `set_style` reaches what a source styled itself. Matplotlib writes a line's
  colour on its path and VecWire a symbol's on its strokes, and those win over
  a style set on the group a selector finds, so restyling a plotted line by its
  gid changed nothing. The property is now also replaced on every descendant
  that declares it, inline or as an attribute; a declared `none` is kept.
- The sdist ships `tests/conftest.py`; without it, tests run from the sdist
  were missing the fixtures they use.

## [0.7.0] - 2026-10-05

### Added

- **`style.md`: a publication's look as one document.** Its YAML frontmatter
  holds design tokens -- `font` (face and size scale), `line` (data, frame, and
  hairline weights), `color` (named by meaning), `cycle`, `marker`, `page`
  (named lengths such as column widths) -- and its Markdown body is the style
  guide. A style names a `base` (a built-in or another `style.md`) and states
  only its differences; `matplotlib` layers existing Matplotlib styles
  underneath and `rcparams` overrides anything last. `load_theme(path)` loads
  it; `Theme.rc()` generates validated Matplotlib settings, and `Theme.px()`
  hands lengths to producers that draw in px.
- Built-in styles following published journal figure guidelines: `nature`,
  `aps` (Physical Review), and `ieee`, beside `paper` and `presentation`, which
  are now `style.md` files themselves.
- A "Styles" documentation page.

### Changed

- `Figure(theme=...)`, `theme_rc(...)`, and `FigureCollection(style=...)` accept
  a built-in name, a `style.md` path, or a `Theme`. `theme_rc` now generates the
  full settings a style implies (sizes, weights, colours), not only fonts.
- `Theme` is the loaded form of a style; it is no longer constructed directly.
- `FigureCollection` takes one `style` argument, replacing `theme` and
  `style_file`; a style can layer a `.mplstyle` with its `matplotlib` key.
- PyYAML is a runtime dependency, to read `style.md` frontmatter.
- The thesis example's look is `examples/thesis_style.md`, built on `aps`.

## [0.6.0] - 2026-10-05

### Changed

- **`FigureCollection` is reworked.** A builder may return a FigWorks `Figure`,
  which is now saved as a vector figure with `Figure.save`; the example used to
  rasterize composed figures through a PNG so the collection could save them as
  Matplotlib figures. Matplotlib figures are saved deterministically (pinned SVG
  ids, no creation dates) after a font check. Each build applies Matplotlib's
  defaults, then the optional style sheet, then the theme's typeface and size,
  and restores the previous settings afterwards. The constructor takes `outdir`,
  `theme`, `style_file` (now optional), `formats`, and `dpi`; `name` is gone
  (the program name comes from the command line) and `--style` with it. `build`
  returns the paths it wrote.

### Added

- `figworks.matplotlib.save_figure(fig, path, dpi=...)`: write a Matplotlib
  figure byte-identically, after checking its fonts.
- A "Figure collections" documentation page, and tests for the collection.

### Fixed

- `set_style` reaches what a source styled itself. Matplotlib writes a line's
  colour on its path and VecWire a symbol's on its strokes, and those win over
  a style set on the group a selector finds, so restyling a plotted line by its
  gid changed nothing. The property is now also replaced on every descendant
  that declares it, inline or as an attribute; a declared `none` is kept.
- Importing FigWorks no longer switches Matplotlib to the Agg backend, which
  silently disabled interactive plotting in notebooks. Only the collection's
  command-line entry point selects it.
- PDF output is byte-identical across runs: cairo's creation date is omitted.

## [0.5.0] - 2026-10-05

### Added

- `Panel.subplots(nrows, ncols, **kwargs)`: a Matplotlib figure exactly the
  panel's physical size, whose axes grid fills it edge to edge, so the panel is
  the axes frame and tick labels fall outside it.
- `fit="axes"` for `Panel.add` and `Figure.add`: place a Matplotlib figure by its
  axes frame (the union of its axes) rather than its drawn content, with labels
  hanging outside. With `Panel.subplots` the plot lands at exactly 1:1, so text
  keeps its nominal size and frames in a row line up whatever their tick labels.
  `fit="content"` remains the default.
- `figworks.matplotlib.axes_frame(fig)`.

### Changed

- `examples/two_panel_figure.py` shows two aligned panels with very different
  tick labels.

## [0.4.0] - 2026-10-05

### Added

- `Figure.save` checks fonts before rendering PDF or PNG, and raises
  `figworks.fonts.FontError` instead of letting fontconfig substitute silently.
  For each run of text it resolves the first family of its `font-family` (the
  only one CairoSVG honours) in the run's weight and style, verifies the chosen
  file's real family, and checks that every character has a glyph. A generic
  family is reported too. The check reads the matched file with `fc-query`, so
  a stale fontconfig cache that echoes the requested family back is caught.
- `figworks.matplotlib.theme_rc(theme)`: Matplotlib settings for the theme's
  typeface and size, math text included.

### Changed

- The default theme typeface is TeX Gyre Heros (was Arial), a free Helvetica
  clone available with TeX Live and as `fonts-texgyre`. The figure root carries
  it as `font-family`, so sources that name no font inherit it.
- The examples set their plots in the theme typeface, and the VecWire example
  labels its junction `JJ`: TeX Gyre Heros has no subscript `ⱼ`.

## [0.3.0] - 2026-10-05

### Added

- A "Units & sizes" page: how the canvas, each source's declared size, every
  placement operation, and export handle units, which operations honour a
  source's physical size (only `fill_slot`), how to place a VecView scene at
  exactly 1:1, and what a new producer should declare.

### Fixed

- `set_style` reaches what a source styled itself. Matplotlib writes a line's
  colour on its path and VecWire a symbol's on its strokes, and those win over
  a style set on the group a selector finds, so restyling a plotted line by its
  gid changed nothing. The property is now also replaced on every descendant
  that declares it, inline or as an attribute; a declared `none` is kept.
- Imported ids are unique across sources. A colliding id is prefixed with the
  placement id (or the slot, plane, or placeholder it fills) and its `url(#…)`
  and `href` references follow; an identical colliding definition is shared
  instead. Two scenes with a `glow` gradient no longer silently share the first
  one's colour, and two circuits with the same node names stay separately
  selectable. Free ids are kept, so selection by id works as before. Reusing a
  placement id now raises `ValueError`.

## [0.2.0] - 2026-10-05

### Changed

- **Renamed from FigForge to FigWorks.** The distribution and import name is
  now `figworks` (was `figforge`), because `figforge` on PyPI belongs to an
  unrelated project. The classes and ids written into the output change prefix
  from `figforge-` to `figworks-` (`figworks-arrowhead`, `figworks-label`,
  `data-figworks-placeholder`, …), and so do Matplotlib clip-path ids, which
  are salted with the package name.
- The circuit producer is now VecWire (`vecwire`, formerly cirquit):
  `examples/vecwire_panel.py` and `tests/test_vecwire.py`.
- Prose spells the suite FigWorks, VecTeX, VecView, and VecWire; code, package
  names, and commands stay lowercase.

## [0.1.0] - 2026-10-05

### Added

- Type information: the package ships `py.typed` and passes `mypy --strict`.
  Numeric attributes reach svg.py as `Decimal`s formatted like before, and
  string-built attributes (`transform`, `d`, `points`) are set on the element
  directly, so typing changed no output byte.
- `Figure.fill_slot(id, source)` fills an anchor group, such as a VecView
  `Scene.slot`, with content kept at its own physical size however the scene
  was scaled to fit its panel, aligned on the anchor by the group's
  `data-align`. Pinning a TeX label to a world point no longer needs an
  invisible reservation rectangle, a hand-computed scene-to-figure offset, or a
  panel sized to the scene at 1:1.
  Fragments from Vectex before 0.2 declare their size without a unit and come
  out at 3/4 size; use VecTeX 0.2 or later.
- VecWire circuit schematics place through `to_svg_document()` with no adapter,
  the third producer to do so. `tests/test_vecwire.py` covers placement, id and
  `data-component` survival, uniform scaling, export, and determinism, and
  skips when VecWire is absent. `examples/vecwire_panel.py` sets a shunted
  junction beside its potential.
- `fill_plane(id, source)`, which fills a group whose transform maps the unit
  square onto its target. Paired with vecview's `Scene.plane`, it puts a plot
  *in* a plane of a 3D scene rather than flat in its own panel.
- VecView scenes place through `to_svg_document()`, as an optional source.
- `FigureCollection`, and a thesis-scale example driving the Matplotlib bridge
  from a shared style sheet.
- `Figure`, `Panel`, anchors and grid layout; native text, labels, rectangles,
  lines and arrows; `#id`, `.class` and tag selectors; placeholders; the
  Matplotlib bridge; and SVG, PDF and PNG export.

### Changed

- Every example writes into `examples/out/` rather than the working directory.
- **Python 3.12 is now the floor**, raised from 3.10, matching the sibling
  projects. VecTeX already required 3.11, so the old floor could not resolve.
- Ruff checks an explicit rule set (`B, E, F, I, N, RUF, S, UP`), matching
  VecTeX and VecView, instead of whatever the installed ruff enables by
  default, which made `ruff check` fail or pass depending on the version.
- The `backends/` and `themes/` subpackages are flattened into `_export.py`,
  `matplotlib.py`, and a `Theme` dataclass in `figure.py`.

### Fixed

- `set_style` reaches what a source styled itself. Matplotlib writes a line's
  colour on its path and VecWire a symbol's on its strokes, and those win over
  a style set on the group a selector finds, so restyling a plotted line by its
  gid changed nothing. The property is now also replaced on every descendant
  that declares it, inline or as an attribute; a declared `none` is kept.
- `Figure.save(path, dpi=...)` rasterizes PNG at `dpi` whatever unit the figure
  size was given in. cairosvg applies `dpi` only to physical units, so a figure
  sized in px came out at one pixel per px regardless of the requested
  resolution.
- Matplotlib panels are byte-identical from run to run. Matplotlib salts its
  clip-path and marker ids with a fresh random value per export and stamps the
  export date, so every figure containing a plot changed on each regeneration.
  The export now pins `svg.hashsalt` and drops the `Date` metadata.
- The document root carries a px `viewBox` matching its physical size. Without
  it, every export above 96 DPI put its content in a corner at the wrong scale.
- `SVGDocument.append` no longer retargets the root when given an empty group
  as parent: an lxml element with no children is falsy.

### Known limitations

- Imported ids, including `<defs>` children, are copied verbatim. Two sources
  that share an id collide, and `url(#…)` or `#id` resolves to the first.
