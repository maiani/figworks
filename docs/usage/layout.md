# Grid layout

## Named panels

`Figure.grid` creates ordinary `Panel` objects from a rectangular matrix of
names. Repeat a name to span adjacent cells; use `None` for an empty cell.
Rows run from top to bottom and columns from left to right.

```python
from figworks import Figure

fig = Figure(width="180mm", height="110mm")
panels = fig.grid(
    [["device", "device"], ["spectrum", "response"]],
    width_ratios=(3, 2),
    height_ratios=(1, 2),
    margins=("8mm", "6mm", "12mm", "16mm"),
    gap=("16mm", "22mm"),
)

panels["device"].add(scene, id="device-scene")
mpl_fig, ax = panels["spectrum"].subplots()
ax.plot(x, y)
panels["spectrum"].add(mpl_fig, id="spectrum-plot", fit="axes")
fig.label("b", panels["spectrum"].nw)
```

The dictionary is ordered by each name's first appearance, scanning rows from
left to right. Its panels are also registered in `fig.panels`. Placement,
anchors, local text, and `Panel.subplots` work exactly as for manually placed
panels. Building the grid adds no SVG content; add sources and annotations
through the existing API, giving placed content explicit IDs as usual.

| Parameter | Meaning |
|-----------|---------|
| `layout` | Non-empty rectangular matrix of non-empty string IDs or `None`. |
| `width_ratios` | One positive, finite weight per column; defaults to equal widths. |
| `height_ratios` | One positive, finite weight per row; defaults to equal heights. |
| `margins` | One length for every edge, or `(top, right, bottom, left)`; default `0`. |
| `gap` | One length for both directions, or `(row_gap, column_gap)`; default `0`. |

Lengths accept the [usual units](units.md); bare numbers are **px**. Ratios
apply only to track space: margins and gaps are subtracted first. A spanning
panel covers its tracks and the gaps between them. For example, a panel
spanning all columns fills the full width between left and right margins.

Repeated names must fill a rectangle. L-shaped or disconnected spans, ragged
rows, invalid sizes, and IDs already in `fig.panels` raise before any new
panels are created. Empty cells still reserve their track space. Each call
uses the whole canvas; separate grids or manually placed panels may overlap.

With `fit="axes"`, plot labels extend into margins and gaps. Choose enough
room for them; the grid does not measure text or prevent label collisions.
Panels are resolved once to fixed coordinates. To change a figure's width,
create a new figure and apply the same grid specification: margins and gaps
keep their physical sizes while track widths change.

Every figure in the [gallery](../gallery/index.md) is laid out this way;
`examples/transmon_figure.py` spans a device sketch over two columns above
three Matplotlib panels.

## Caching expensive sources

Set `cache_dir` once on the figure. Placement automatically reuses the SVG of
a source that supplies a render key. For example, with a VecView version that
exposes `Scene.svg_cache_key()`:

```python
from figworks import Figure
from vecview import OrthographicCamera, Scene

fig = Figure("90mm", "65mm", cache_dir=".cache/figworks")
panel = fig.panel("device", "14mm", "5mm", "70mm", "48mm")
scene = Scene(OrthographicCamera(30, 25, 16))
scene.sphere(1, (0, 0, 0), 1, fill="#4682b4")
panel.add(scene, id="device-scene")
fig.label("a", panel.nw)
fig.save("device.svg")
```

Moving the panel or editing its letter reuses the scene. Changing its camera,
geometry, or style produces a different key. Sources with only
`to_svg_document()` remain fully supported and render on each placement.
This includes older producer versions. SVG files and strings are placed directly.

### Producer keys

A producer can implement `svg_cache_key() -> str | bytes | None`. Equal keys
from the same producer must identify identical SVG output. Include the
renderer revision and every input that can change the result, including the
contents or revision of any external data. Return `None` whenever an input is
unknown. VecView supplies a key for static geometry with its built-in cameras
and engine. Scenes with tracks, custom engines, or foreign SVG elements render
fresh.

A zero-argument builder passed to `add` runs each time unless it supplies its
own key. Its returned source may still qualify for reuse. An ordinary
Matplotlib figure renders fresh. A keyed plot producer can skip both
construction and rendering by implementing `__call__` to return the plot.
Its key must cover plot dimensions, data, and any external font or TeX
inputs used at drawing time. FigWorks also includes its export settings and
Matplotlib version. For `fit="axes"`, the cached SVG contains the measured
axes bounds so labels and ticks keep their placement.

Each source version occupies one standalone SVG in the cache directory.
`Figure.add`, `Panel.add`, `fill`, `fill_plane`, and `fill_slot` share the
cache. Every placement resolves SVG IDs in the current document. Omit
`cache_dir` for a clean build or delete the cache directory to reclaim space.
PDF and PNG exports render the assembled figure each time.

## Equal cells from SVG sources

Assemble many SVG panels into a single labelled figure with
`figworks.layout_svgs`.

### Basic usage

```python
from figworks import layout_svgs

fig = layout_svgs(
    [svg_a, svg_b, svg_c, svg_d],
    labels=["a", "b", "c", "d"],
    outline=True,
    shape=(2, 2),  # optional; inferred otherwise
)
```

The returned object is a fully populated `figworks.Figure`, ready to be
saved or further annotated.

```python
fig.save("grid.svg")
fig.save("grid.pdf")
```

Each SVG cell is given equal space in a grid. By default the grid shape is
inferred to be as square as possible.

### Parameters

| Parameter | Meaning |
|-----------|---------|
| `svgs` | A list of SVG strings. |
| `labels` | Optional per-cell labels drawn above each cell. |
| `outline` | `True` for all cells, `False` for none, or a per-cell list of booleans. |
| `shape` | Optional `(nrows, ncols)`; must match the number of SVGs. |
| `cell` | `(width, height)` of each cell in points (default `(200.0, 140.0)`). |
| `gap` | Spacing between cells in points (default `20.0`). |
| `fontsize` | Label font size (default: the theme's `font.label`). |
| `theme` | The style the labels and outlines take (default `"paper"`). |

### Example

```python
import matplotlib.pyplot as plt
from figworks import layout_svgs
from figworks.matplotlib import mpl_to_svg

panels = []
for i in range(6):
    f, ax = plt.subplots(figsize=(3, 2))
    ax.plot(range(5), [v**i for v in range(5)])
    panels.append(mpl_to_svg(f))

fig = layout_svgs(panels, labels=[chr(97 + i) for i in range(6)], outline=True)
fig.save("power_grid.svg")
```
