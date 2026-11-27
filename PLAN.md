# FigWorks direction

FigWorks is a thin, SVG-first composition layer for scientific figures. It
coordinates maintained tools instead of reproducing them:

- `svg.py` constructs native annotations and shapes.
- Matplotlib produces scientific plots as vector SVG.
- Plotly optionally exports static SVG through `plotly_to_svg`, using Kaleido
  and an installed Chrome/Chromium. Neither is a core dependency.
- VecTeX produces editable TeX equations as vector SVG.
- VecView produces layered 3D schematics as vector SVG.
- VecWire produces editable circuit schematics as vector SVG.
- `lxml` handles selection and document assembly.
- CairoSVG exports the assembled SVG to PDF and PNG.
- PyYAML reads the frontmatter of a `style.md`, the one document holding a
  publication's visual vocabulary (tokens) and its style guide (prose). Added
  as a runtime dependency because YAML frontmatter is what Markdown tools and
  GitHub render, which a stdlib-readable TOML block would not be.

The canonical public operation is placement: `Figure.add(...)` and
`Panel.add(...)` accept an SVG string/path, a Matplotlib figure, or any object
whose `to_svg_document()` method returns a complete SVG document. VecTeX,
VecView, and VecWire all integrate through that protocol alone, with no adapter in FigWorks
and no import in either direction -- the evidence that the contract is
sufficient, and the reason not to generalize it further. Placeholder
replacement remains available for post-processing an existing SVG by semantic
ID; it is not a second composition model.

For a Matplotlib figure with one or more SVG replacements, package-level
`compose(...)` is the primary interface. It maps axes directly to SVG sources
and does not require the higher-level `Figure` composition model or manual
placeholders.

## Scope

Keep the core limited to:

1. physical canvas and panel geometry;
2. generic SVG placement and fitting;
3. stable IDs and minimal selection/editing;
4. native labels, shapes, and arrows;
5. Matplotlib SVG export and gid replacement;
6. SVG, PDF, and PNG output.

Do not add backend base classes, registries, plugin systems, schemas, or wrapper
objects until two concrete implementations need the same behavior. A future
Blender integration should first be a converter that produces a full
SVG document accepted by `add`. Only introduce a new abstraction when that
contract is insufficient in a demonstrated workflow.

## Near-term release work

- Exercise Matplotlib and VecTeX together in publication-scale examples.
- Keep generated SVG IDs deterministic and collision-free. Imported ids are kept
  unless they collide, prefixed with the placement id when they do, and shared
  when the colliding definition is identical; see `tests/test_ids.py`.
- Test fitting for non-zero viewBox origins and nested definitions. VecView
  scenes exercise the non-zero-origin path, since a fitted viewBox is centred
  on its content.
- Document the difference between direct placement and gid replacement.
- Avoid expanding selector syntax until real editing workflows require it.

## Recently added

- `Figure.grid` calculates ordinary named panel rectangles from a name matrix,
  relative row/column sizes, physical margins and gaps, and rectangular spans.
  The grid is resolved once; it does not introduce a constraint solver or a
  separate composition model.

- `fill_plane(id, source)` places content in a group whose transform maps the unit
  square onto its target, which is how a VecView scene plane receives a plot. The
  normalization is non-uniform by construction, so the target rectangle must match
  the content's aspect ratio.

## Non-goals

FigWorks is not a plotting library, TeX compiler, SVG path editor, GUI, scene
renderer, 3D projection layer, or declarative workflow engine. Those responsibilities belong to its
inputs and backends.

In particular, FigWorks does not project content into a plane a VecView scene
reserves under a perspective camera. No affine transform maps content there, and
projecting arbitrary SVG means re-rendering it: outlining strokes and text, which
stops being editable, and reimplementing CSS. `fill_plane` refuses such a plane.
A converter that did this was written and held back on 2026-11-27; revisit it only
when a real figure needs a plot in a perspective plane that scene geometry cannot
draw.
