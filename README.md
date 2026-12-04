# FigWorks

[![CI](https://github.com/maiani/figworks/actions/workflows/ci.yml/badge.svg)](https://github.com/maiani/figworks/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/figworks.svg)](https://pypi.org/project/figworks/)
[![Python](https://img.shields.io/pypi/pyversions/figworks.svg)](https://pypi.org/project/figworks/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/maiani/figworks/blob/v0.12.0/LICENSE)

**A Python suite for reproducible, reviewable, and editable scientific figures.**

FigWorks brings together Matplotlib and Plotly plots, VecTeX equations, VecView
3D scenes, VecWire circuit schematics, and native SVG annotations on a physical
page. Each producer is independently useful; FigWorks composes their output
into a publication figure.

- **Reproducible:** regenerate figures from source, with deterministic SVG for
  identical inputs in the same toolchain and font environment.
- **Reviewable:** inspect the Python, styling, and semantic SVG in version
  control. Named panels and elements make changes traceable.
- **Editable:** keep vector paths, text, equations, and groups available for
  final adjustments in Inkscape. VecTeX retains TeX source for TexText editing.

**Figures you own, even when AI helped make them.** An assistant can draft the
script, but what you keep is plain Python in your repository and SVG with named
parts: every number traces back to code you can check, every label can be
changed by hand, and the figure rebuilds from source whenever you need it.

[Documentation](https://github.com/maiani/figworks/blob/v0.12.0/docs/index.md) ·
[Gallery](https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/index.md) · [Quick start](#quick-start) ·
[Examples](#examples) · [Agent skill](#agent-skill) · [The suite](#the-suite) · [Report an issue](https://github.com/maiani/figworks/issues)

<p align="center">
  <a href="https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/graphene_bands.md"><img src="https://raw.githubusercontent.com/maiani/figworks/v0.12.0/docs/images/gallery-graphene_bands.svg" alt="A four-panel graphene figure: the honeycomb lattice with its unit cell, both bands as 3D surfaces touching at the Dirac points, the band structure along high-symmetry lines, and the density of states" width="760"></a>
</p>

<p align="center">
  <a href="https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/hodgkin_huxley.md"><img src="https://raw.githubusercontent.com/maiani/figworks/v0.12.0/docs/images/gallery-hodgkin_huxley.svg" alt="The action potential: sodium and potassium channels in a membrane, the Hodgkin-Huxley equations, a spike train, the conductances, and the firing threshold" width="248"></a>
  <a href="https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/production_network.md"><img src="https://raw.githubusercontent.com/maiani/figworks/v0.12.0/docs/images/gallery-production_network.svg" alt="Shocks in a production network: the network map under a chip shock, the bullwhip effect, and aggregate volatility" width="248"></a>
  <a href="https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/vacuum_triode.md"><img src="https://raw.githubusercontent.com/maiani/figworks/v0.12.0/docs/images/gallery-vacuum_triode.svg" alt="A vacuum triode as a mid-century tube manual drew it: the electrode assembly cut away in ink, and its plate and mutual characteristics on graph paper" width="248"></a>
</p>

<p align="center"><sub>Dirac electrons in graphene, styled for Physical Review; the action potential and shocks in a production network, styled for Nature; and a vacuum triode in a style of its own, a mid-century engineering handbook's. Figures from physics, neuroscience, economics, and electronics, each built by one self-contained script.</sub></p>

<p align="center"><b><a href="https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/index.md">See all eleven figures and their code in the gallery →</a></b></p>

The graphene figure is two VecView scenes and two Matplotlib plots, labelled
with VecTeX. The sources share nothing but a method, and FigWorks composes
them in a few lines:

```python
theme = load_theme("aps")
fig = Figure(width=theme.page["double"], height="121mm", theme=theme)
panels = fig.grid(  # a and b
    [["lattice", "zone"]],
    width_ratios=(1, 1.15),
    margins=("7mm", "3mm", "60mm", "6mm"),  # top, right, bottom, left
    gap="8mm",
)
panels |= fig.grid(  # c and d: a row of their own, with a closer gap
    [["bands", "dos"]],
    width_ratios=(3, 1),
    margins=("71mm", "6mm", "10mm", "14mm"),
    gap="4mm",
)

labels = {name: vectex.render(source, **theme.vectex()) for name, source in tex.items()}
panels["lattice"].add(lattice_scene(labels), id="lattice-scene")  # labels pinned in 3D, still 8 pt
panels["zone"].add(band_scene(labels), id="band-scene")

for name, plot in (("bands", plot_bands), ("dos", plot_dos)):
    mpl_fig, ax = panels[name].subplots()  # its axes frame is the panel
    plot(ax)
    panels[name].add(mpl_fig, id=f"{name}-plot", fit="axes")

fig.label("a", panels["lattice"].nw)
fig.label("b", panels["zone"].nw)
fig.label("c", (panels["lattice"].x, panels["bands"].y))  # in line with a
fig.label("d", panels["dos"].nw)
fig.save("graphene_bands.pdf")
```

`lattice_scene` and `band_scene` return `vecview.Scene` objects and the plot
functions are plain Matplotlib, all in the
[example](https://github.com/maiani/figworks/blob/v0.12.0/examples/graphene_bands.py).
The grid fixes the panels in millimetres, the plots' frames land exactly on
them, the labels pinned into the 3D scenes keep their size however a scene is
scaled, so every label prints at the style's 8 pt, and the export refuses to
substitute a missing font. The
[transmon](https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/transmon_figure.md)
adds a VecWire circuit to the same recipe.

SVG is the canonical output; PDF and PNG are exported through CairoSVG.
FigWorks is an assembly layer between plotting code and the final graphic. It
does not replace Matplotlib, TeX, Inkscape, or Illustrator.

FigWorks is alpha: the core figure model works and is tested, but the API is
still settling and a minor release may change it.

## Install

FigWorks is on PyPI and needs Python 3.12 or newer:

```bash
python -m pip install figworks
```

With [uv](https://docs.astral.sh/uv/), add it to a project, or install it into
the active environment:

```bash
uv add figworks
uv pip install figworks
```

With [pixi](https://pixi.sh), take Python from conda-forge and FigWorks from
PyPI, since it is not on conda-forge:

```bash
pixi add "python>=3.12"
pixi add --pypi figworks
```

This pulls in Matplotlib, lxml, svg.py, CairoSVG, and VecTeX. Rendering
equations with VecTeX also needs a TeX installation with `pdflatex` and
`dvisvgm` on `PATH`, and MuPDF's `mutool` with a current Ghostscript
(`mupdf-tools` on Debian and Ubuntu). [VecView](https://github.com/maiani/vecview)
and [VecWire](https://github.com/maiani/vecwire) are optional, both on PyPI:

```bash
python -m pip install "vecview>=0.6" "vecwire>=0.3"  # or: uv add …, pixi add --pypi …
```

Figures are set in TeX Gyre Heros by default, a free Helvetica clone that comes
with TeX Live and as `fonts-texgyre` on Debian and Ubuntu. PDF and PNG export
check, through fontconfig, that every font a figure uses is installed and has
every glyph it needs, and raise `FontError` rather than substitute silently.

## Agent skill

FigWorks 0.10 and newer bundle a harness-agnostic
[figure-authoring skill](https://github.com/maiani/figworks/blob/v0.12.0/src/figworks/_skills/figworks/SKILL.md)
with panel planning, scientific provenance, composition, rendering, and visual
review guidance, plus a runnable starter. Installing the Python package makes
it available; the explicit command below registers a copy where your agent
looks for skills. No checkout or symlink is needed for normal use.

### Install for an agent

```bash
python -m pip install --upgrade "figworks>=0.10"

# Codex: available across research projects
python -m figworks.skill install ~/.agents/skills/figworks

# Claude Code: available across research projects
python -m figworks.skill install ~/.claude/skills/figworks
```

Use either destination or both. For another harness, pass its skill directory
with `figworks` as the final folder name. For project-only installation, use a
path such as `.agents/skills/figworks` or `.claude/skills/figworks` inside the
research project. These commands copy the complete bundle and create parents
as needed; they do not alter other agent settings.

After upgrading the Python package, rerun each installation with `--overwrite`:

```bash
python -m figworks.skill install ~/.agents/skills/figworks --overwrite
```

Without this flag, an existing destination is left unchanged. With it, bundled
files are replaced, including any local edits to those files; extra files are
kept. Symlink destinations are refused even with `--overwrite`, so updating a
normal installation cannot overwrite a development link's source.

Invoke the skill as `$figworks` in Codex or `/figworks` in Claude Code. Start a
new session if discovery or loaded instructions are stale; Claude Code also
supports `/reload-skills` for discovery. See the official
[Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
and [Claude Code skill documentation](https://code.claude.com/docs/en/skills).
A harness without skill discovery can read `SKILL.md` directly from the copied
folder. `python -m figworks.skill path` prints the bundled source directory if
only direct access is needed.

### Editable installation for development

For contributors, link to the skill in an editable Python checkout. Run from
the FigWorks repository root, using your development environment (Linux/macOS):

```bash
python -m pip install -e .
figworks_skill="$(python -m figworks.skill path)"

# Choose either or both
mkdir -p "$HOME/.agents/skills"
ln -s "$figworks_skill" "$HOME/.agents/skills/"
mkdir -p "$HOME/.claude/skills"
ln -s "$figworks_skill" "$HOME/.claude/skills/"
```

Both agents then read the same source files, so edits need no copy or reinstall.
Keep the checkout at that path or update the links when moving it. If `figworks`
already exists in a destination, inspect and move the old copy/link aside before
switching installation modes; the commands above do not force replacement.

## Quick start

Two plots in one Physical Review column, needing only Matplotlib:

```python
import matplotlib.pyplot as plt
import numpy as np

from figworks import Figure
from figworks.matplotlib import theme_rc

plt.rcParams.update(theme_rc("aps"))  # Matplotlib in the figure's face and sizes

fig = Figure(width="86mm", height="42mm", theme="aps")  # one Physical Review column
panels = fig.grid([["power", "phase"]], margins=("5mm", "2mm", "10mm", "13mm"), gap="15mm")

detuning = np.linspace(-4, 4, 200)
response = 1 / (1 + 2j * detuning)
for name, curve, ylabel in (
    ("power", abs(response) ** 2, r"$|S_{21}|^2$"),
    ("phase", np.angle(response), r"$\arg S_{21}$ (rad)"),
):
    mpl_fig, ax = panels[name].subplots()  # its axes frame is exactly the panel
    (line,) = ax.plot(detuning, curve)
    line.set_gid(f"{name}-curve")  # survives into the SVG, for selectors and Inkscape
    ax.set_xlabel(r"$\Delta/\kappa$")
    ax.set_ylabel(ylabel)
    panels[name].add(mpl_fig, id=f"{name}-plot", fit="axes")

fig.label("a", panels["power"].nw)
fig.label("b", panels["phase"].nw)
fig.select("#phase-curve").set_style(stroke="#c2185b")  # edit by id after composing
fig.save("resonance.svg")
fig.save("resonance.pdf")
fig.save("resonance.png", dpi=600)
```

The two frames are the same size and sit level, however wide their tick labels.
Coordinates and sizes accept `px`, `pt`, `mm`, `cm`, or `in`; bare numbers are
px. The curve ids survive composition, so a selector reaches the phase curve
inside its placed plot, and Inkscape finds it by the same id.

For the common case of dropping SVG into existing Matplotlib axes, `compose`
needs no `Figure` at all:

```python
import figworks
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
svg = figworks.compose({ax: "logo.svg"}, fig=fig)
with open("figure.svg", "w", encoding="utf-8") as output:
    output.write(svg)
```

## What it does

The root package exports `Figure`, `Panel`, `Anchor`, `Theme`, `load_theme`,
`compose`, `layout_svgs`, `display_svg`, `FigureCollection`, and the preflight
report types `CheckReport` and `CheckIssue`. With them you can:

- create an SVG canvas with physical dimensions and a style: `"paper"`,
  `"presentation"`, the journal styles `"nature"`, `"aps"`, and `"ieee"`, or
  your own `style.md`;
- divide it into named panels with `Figure.grid`, or place panels by hand;
- add rectangular panels with named anchors (`panel.nw`, `panel.center`, …);
- place Matplotlib figures, VecTeX fragments, VecView scenes, VecWire circuits,
  SVG files, and SVG strings through one call, `Panel.add`;
- add native text, panel labels, rectangles, lines, circles, ellipses,
  polylines, paths, and arrows;
- reserve placeholders and fill them by id later;
- lay out many SVGs into a labelled grid;
- select elements by `#id`, `.class`, or tag name, then delete them or set
  attributes and inline style, which reaches the leaves a source styled itself;
- save to `.svg`, `.pdf`, and `.png`, byte-identically from run to run, and
  display figures inline in notebooks;
- regenerate a whole set of figures from one command with `FigureCollection`.

`Panel.add` reads each source's intrinsic size from its `viewBox`, scales it
uniformly, and centres it in the panel; `fit="none"` keeps the size the source
declares instead, so an 8 pt label prints at 8 pt, and `align` picks the point
of the panel it sits on. Placement wraps the source in a group
and keeps its ids, prefixing only those that collide with ids already in the
figure, so selectors reach inside placed content.

## Sources

SVG-producing objects integrate through one method: FigWorks places any
object exposing `to_svg_document()`. VecTeX, VecView, and VecWire implement it
without importing FigWorks, and FigWorks has no adapter for any of them.

### Plotly plots

Install `pip install "figworks[plotly]"` and Chrome/Chromium, then pass
`plotly_to_svg(plot)` from `figworks.plotly` to `Panel.add` or `Figure.add`.
This produces static SVG; WebGL traces may include raster images. See the
[Plotly guide](https://github.com/maiani/figworks/blob/v0.12.0/docs/usage/plotly.md) for dimensions,
fonts, reproducibility, and an example.

### VecTeX equations

```python
import vectex

equation = vectex.render(r"\[E = mc^2\]", id_prefix="equation")
panel.add(equation, id="equation-panel")
fig.select("#equation-root").set_attr("color", "navy")  # VecTeX glyphs use currentColor
```

### VecView scenes

```python
import vecview

cam = vecview.OrthographicCamera(azim_deg=35, elev_deg=24, scale=62)
scene = vecview.Scene(cam, pad=6)
slab = vecview.box_faces(center=(0, 0, -0.45), size=(11, 9, 0.9))
scene.faces(10, slab, cull=True, fill="#cfd6e0")

panel.add(scene, id="slab-scene")
```

Leave the scene's `background` unset and keep `pad` small: the scene is scaled
to fit its panel, so padding shrinks the drawing.

A scene can also hold content of its own. `Scene.plane` reserves a rectangle of
a world plane and `Figure.fill_plane` puts a plot *in* it, foreshortened with
the geometry. `Scene.slot` pins upright content to a world point, and FigWorks
keeps that content at its own size, so an 8 pt TeX label stays 8 pt however the
scene was scaled:

```python
scene.plane(15, origin=(-4.2, -2.9, 0.01), u_edge=(0, 8.4, 0), v_edge=(5.8, 0, 0), id="plot-plane")

label = vectex.render(r"$\hat{z}$", size_pt=8)
w, h = label.width_px, label.height_px
scene.slot(45, (5.5, 4.5, 0), w, h, content=label.to_svg_py(), align="west", dx=1.6, id="label-z")

panel.add(scene, id="device")
fig.fill_plane("plot-plane", mpl_fig)
```

`fill_plane` normalizes content onto the unit square, so shape the plane to the
plot's aspect ratio. [3D scenes](https://github.com/maiani/figworks/blob/v0.12.0/docs/usage/scenes-3d.md) covers orientation,
line weights, and export caveats.

### VecWire circuits

A `vecwire.Circuit` places like any other source, and its component ids and
`data-component` attributes survive placement:

```python
right = fig.panel("schematic", x="120mm", y="8mm", w="40mm", h="56mm")
right.add(circuit, id="transmon-circuit")
fig.select("#JJ")  # a junction drawn with id="JJ"
```

### One style document per publication

```markdown
---
base: aps            # or nature, ieee, paper, presentation, another style.md
color:
  spin_up: "#d62828"
cycle: [spin_up]
---

# Style guide: what each colour means, which weight is for what ...
```

A `style.md` holds the publication's design tokens in its YAML frontmatter and
its style guide in prose. FigWorks generates Matplotlib settings from it
(`theme_rc("style.md")`), styles its own elements with it
(`Figure(..., theme="style.md")`), and builds figure sets under it
(`FigureCollection(style=...)`). Built-in bases follow the figure guidelines of
Nature, Physical Review, and IEEE. See [Styles](https://github.com/maiani/figworks/blob/v0.12.0/docs/usage/styles.md).

### One typography across the suite

A loaded theme supplies ordinary keyword arguments for each producer, with the
correct physical units:

```python
theme = load_theme("aps")
plt.rcParams.update(theme.rc())
plotly_figure.update_layout(template=theme.plotly())
equation = vectex.render(r"$E = mc^2$", **theme.vectex())
scene.text(20, (0, 0, 1), "Device", **theme.vecview_text())
circuit = Circuit(100, 60, **theme.vecwire())
circuit.label("C", (40, 20), **theme.vecwire_label())
```

Use `fit="none"` to retain the source's physical type size; fitting a whole
source to a smaller panel also shrinks its labels and strokes. The VecWire
label helper needs VecWire 0.3 or newer.
See the [style guide](https://github.com/maiani/figworks/blob/v0.12.0/docs/usage/styles.md) and
`examples/transmon_figure.py` for a complete mixed-source figure.

### Aligned Matplotlib panels

```python
panel = fig.panel("a", x="18mm", y="8mm", w="62mm", h="48mm")
mpl_fig, ax = panel.subplots()  # axes frame exactly the panel, at 1:1
ax.plot(x, y)
panel.add(mpl_fig, id="plot-a", fit="axes")
```

Plots made this way keep their nominal text size, and their axes frames sit
exactly on their panels, so frames in a row line up whatever their tick labels.

### Matplotlib, both directions

```python
from figworks.matplotlib import connect, insert, mpl_to_svg

svg = mpl_to_svg(mpl_fig)  # Matplotlib -> SVG
connect(ax, "slot", 0.2, 0.2, 0.6, 0.6)  # reserve a placeholder in the axes
result = insert({"slot": panel_fig}, fig=mpl_fig)  # swap in vector SVG by id
```

Matplotlib exports are made deterministic: FigWorks pins the id salt and drops
the export date, which otherwise change on every run.

Set `Figure(..., cache_dir=".cache/figworks")` to reuse SVGs across runs
when a producer supplies a versioned key for its render inputs. Existing
`panel.add(scene)` calls participate automatically. Ordinary Matplotlib
figures and sources without a key render fresh.
See [caching expensive sources](https://figworks.readthedocs.io/en/latest/usage/layout/#caching-expensive-sources).

## Placeholders and grids

Create named panels without calculating their coordinates:

```python
fig = Figure(width="180mm", height="110mm")
panels = fig.grid(
    [["device", "device"], ["spectrum", "response"]],
    width_ratios=(3, 2),
    height_ratios=(1, 2),
    margins=("8mm", "6mm", "12mm", "16mm"),  # top, right, bottom, left
    gap=("16mm", "22mm"),  # between rows, between columns
)
panels["device"].add(scene, id="device-scene")
mpl_fig, ax = panels["spectrum"].subplots()
ax.plot(x, y)
panels["spectrum"].add(mpl_fig, id="spectrum-plot", fit="axes")
fig.label("b", panels["spectrum"].nw)
```

Repeating a name spans a rectangle; `None` reserves an empty cell. Ratios
divide the space remaining after margins and gaps, which keep their physical
size when you build a figure at another width. The returned dictionary holds
ordinary `Panel` objects in first-occurrence order. See [Grid layout](https://github.com/maiani/figworks/blob/v0.12.0/docs/usage/layout.md)
and [the complete example](https://github.com/maiani/figworks/blob/v0.12.0/examples/panel_grid.py).

```python
fig.placeholder("main-slot", x="10mm", y="10mm", w="80mm", h="60mm", label="x")
fig.fill("main-slot", mpl_fig)  # a figure, an SVG file path, or an SVG string
```

```python
from figworks import layout_svgs

grid = layout_svgs([svg_a, svg_b, svg_c], labels=["a", "b", "c"], outline=True)
grid.save("grid.svg")
```

## Publication preflight

Inspect the assembled figure before exporting:

```python
report = figure.check(target="pdf")
for issue in report.issues:
    print(issue.severity, issue.code, issue.message)
report.raise_for_errors()
```

The checker reports broken IDs/references, font problems, small placed text and
strokes, raster resolution, external resources, and conservative page overflow.
`report.unchecked` lists coverage limits for CSS, complex bounds, and other
features that need visual inspection. A clean report is not a certification of
arbitrary SVG. See the [preflight guide](https://github.com/maiani/figworks/blob/v0.12.0/docs/usage/preflight.md).

## Known limitations

A gradient-filled `<mask>` does not survive CairoSVG and vanishes from PDF and
PNG exports without a warning.

## Examples

The [gallery](https://github.com/maiani/figworks/blob/v0.12.0/docs/gallery/index.md) holds journal figures
from across the sciences, each one self-contained script. They need VecView and
TeX; the transmon also needs VecWire, the microring VecView 0.6 or later, the
triode VecView 0.5 or later and no TeX, and the Gaussian beam a VecView with
`PerspectiveCamera` and no TeX. Run from the repository root:

```bash
python examples/transmon_figure.py      # superconducting qubits
python examples/graphene_bands.py       # condensed matter
python examples/microring_resonator.py  # photonics
python examples/gaussian_beam.py        # optics
python examples/optical_tweezers.py     # biophysics
python examples/hodgkin_huxley.py       # neuroscience
python examples/exoplanet_transit.py    # astrophysics
python examples/energy_landscape.py     # chemistry
python examples/climate_energy_balance.py # climate science
python examples/production_network.py    # economics
python examples/vacuum_triode.py         # electronics, in a vintage style
python examples/gallery.py              # all of them, with a preflight report
```

Two scripts show workflows rather than figures, with core dependencies only:

```bash
python examples/publication_preflight.py # a deliberately flawed figure and its report
python examples/thesis_plots.py --all    # a figure collection with a shared style
```

Each example writes its figures into `examples/out/`.

## The suite

FigWorks is the composition layer of four projects developed together, each
independently useful:

| Project | Produces | Maturity |
| --- | --- | --- |
| **FigWorks** | composed, exported multi-panel figures | alpha: core API still settling |
| [VecTeX](https://github.com/maiani/vectex) | editable TeX equations as SVG fragments | beta: on PyPI, API settled enough to build on |
| [VecView](https://github.com/maiani/vecview) | layered 3D schematics as SVG documents | alpha: on PyPI, API may change before 1.0 |
| [VecWire](https://github.com/maiani/vecwire) | editable circuit schematics as SVG documents | alpha: on PyPI, API may change before 1.0 |

All four emit vector SVG with stable ids and byte-identical output for
identical input, so a figure can be regenerated from code, diffed in version
control, and still hand-tuned in Inkscape. All four are pre-1.0 and make no
backward-compatibility promise; deterministic output is a shared design contract
within a fixed rendering environment. Pin the producer, TeX/converter,
browser, and font versions when archiving a build. Manual SVG edits remain
editable artifacts; they are not automatically merged into regenerated output.

The dependency edges are uneven by design: VecTeX is a runtime requirement,
VecView and VecWire are optional, and none of the three depends on FigWorks.

## Development

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip  # --group needs pip 25.1
python -m pip install -e . --group dev
ruff format --check .
ruff check .
ty check
pytest
```

Tests for VecView and VecWire skip when those packages are not installed, and
tests that render VecTeX skip without `pdflatex` and `dvisvgm`.
Rendering tests need TeX Gyre Heros, DejaVu Sans, and fontconfig's command-line
tools (Debian/Ubuntu: `fonts-texgyre fonts-dejavu-core fontconfig`).

## Documentation

The docs in `docs/` are built with [Zensical](https://zensical.org):

```bash
zensical serve    # preview at http://localhost:8000
zensical build    # static build into site/
```

## License

MIT
