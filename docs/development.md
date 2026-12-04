# Development

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip  # --group needs pip 25.1
python -m pip install -e . --group dev
```

With uv, `uv sync --all-extras` installs the same, plus the Plotly extra.

## Validation

The two real Plotly export tests are skipped unless `BROWSER_PATH` names a
working Chrome (see [browser setup](usage/plotly.md)); they also need the
`plotly` extra. CI installs Kaleido's Chrome and sets `BROWSER_PATH`, so they
always run there.

```bash
ruff format --check .
ruff check .
ty check
pytest
```

## Releases

Pushing a `v*` tag runs `.github/workflows/publish.yml`: it checks that the tag
matches `figworks.__version__`, runs the whole CI workflow (including the TeX
job) on the tagged commit, builds and `twine check`s the distributions, and
publishes them to PyPI by trusted publishing from the `pypi` environment.

1. Check that the last CI run on `main` is green.
2. Bump `__version__` in `src/figworks/__init__.py`, move the changelog's
   Unreleased section under the new version, repoint the README, and run
   `uv lock`.
3. Push `main`, then only the new tag: `git push origin v0.12.0`. Never
   `git push --tags`: any pushed `v*` tag publishes.

The README is also the PyPI project page, where relative links do not resolve,
so its links and images are absolute and pinned to a release tag. Its images
are gallery previews. When bumping the version, point the links at the new tag,
refresh the previews with `python examples/gallery.py --docs`, and refresh
`uv.lock`, which records the project's own version: `uv lock`.

## Document layout

The FigWorks source is split into focused modules under `src/figworks/`:

| Module | Responsibility |
|--------|----------------|
| `core/document.py` | The canonical `lxml` SVG document, import, placeholders, fill. |
| `core/element.py` | Low-level SVG helpers: parsing, sizing, fitting, ids. |
| `core/selectors.py` | Minimal `#id`, `.class`, and tag selection. |
| `core/units.py` | Physical unit parsing. |
| `core/display.py` | Notebook and terminal display. |
| `figure/figure.py` | The public `Figure` API. |
| `figure/panel.py` | `Panel` regions and anchors. |
| `figure/anchors.py` | `Anchor` points. |
| `figure/grid.py` | Rectangles for `Figure.grid`. |
| `figure/layout.py` | `layout_svgs` grid assembly. |
| `elements/` | Native shape, text, and arrow factories. |
| `style.py` | `style.md` themes and their settings for each producer. |
| `preflight.py` | `Figure.check()` publication preflight. |
| `fonts.py` | The font check that export and preflight run. |
| `collection.py` | `FigureCollection`, a figure set under one style. |
| `matplotlib.py` | Matplotlib ⇄ SVG bridge (export, import, insert). |
| `plotly.py` | Optional Plotly static SVG export. |
| `skill.py` | Installs the bundled authoring skill. |
| `_export.py` | Internal PDF and PNG export helpers. |

## Documentation

This site is built with [Zensical](https://zensical.org). To preview it:

```bash
python -m pip install zensical
zensical serve
```

Then open <http://localhost:8000>. To produce a static build:

```bash
zensical build
```
