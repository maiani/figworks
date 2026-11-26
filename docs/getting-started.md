# Getting started

## Install

Install the package into a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install figworks
```

With uv, `uv add figworks`; with pixi, `pixi add "python>=3.12"` and then
`pixi add --pypi figworks`, since FigWorks is on PyPI but not conda-forge.

To work on FigWorks itself, see [Development](development.md).

## Quick start

```python
import numpy as np
import matplotlib.pyplot as plt

from figworks import Figure

x = np.linspace(0, 2 * np.pi, 200)
y = np.sin(x)

mpl_fig, ax = plt.subplots(figsize=(3, 2))
(line,) = ax.plot(x, y)
line.set_gid("sine-line")
ax.set_xlabel("x")
ax.set_ylabel("sin(x)")

fig = Figure(width="120mm", height="70mm", theme="paper")
panel = fig.panel("main", x="10mm", y="10mm", w="90mm", h="45mm")
panel.add(mpl_fig, id="sine-panel")

fig.label("a", anchor=panel.nw)
fig.text("A Matplotlib SVG panel", x="10mm", y="62mm", id="caption")
fig.arrow(id="caption-arrow", start=("45mm", "58mm"), end=("70mm", "40mm"))

fig.save("example.svg")
fig.save("example.pdf")
fig.save("example.png")
```

This writes `example.svg`, `example.pdf`, and `example.png` to the current
directory.

## Run the examples

The [gallery](gallery/index.md) holds complete figures from several sciences.
Each is one script; these need VecView and a TeX installation:

```bash
python examples/graphene_bands.py
python examples/gallery.py   # every figure, with a preflight report
```

Each example writes its figures to `examples/out/`.

## Units

FigWorks understands physical units everywhere coordinates and sizes are
accepted: `px`, `pt`, `mm`, `cm`, and `in`. Bare numbers are treated as pixels,
at 96 per inch. [Units & sizes](usage/units.md) covers how each source's size is
used when it is placed and exported.

```python
from figworks.core.units import to_px

to_px("25.4mm")  # 96.0
to_px("1in")  # 96.0
```
