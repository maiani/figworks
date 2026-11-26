import matplotlib
import matplotlib.pyplot as plt
import pytest
from PIL import Image

import figworks
from figworks import Figure
from figworks.matplotlib import mpl_to_svg, save_figure


def test_matplotlib_export_contains_gid_and_text():
    mpl_fig, ax = plt.subplots()
    (line,) = ax.plot([0, 1], [0, 1])
    line.set_gid("semantic-line")
    ax.set_xlabel("x axis")

    svg = mpl_to_svg(mpl_fig)

    assert "semantic-line" in svg
    assert "x axis" in svg


def test_matplotlib_export_is_byte_identical():
    """Clip-path ids are salted and the date stamped unless FigWorks pins both."""

    def export():
        mpl_fig, ax = plt.subplots()
        ax.plot([0, 1], [0, 1], marker="o")
        svg = mpl_to_svg(mpl_fig)
        plt.close(mpl_fig)
        return svg

    first = export()
    assert "clipPath" in first, "the export must contain the salted ids this guards"
    assert first == export()
    assert "<dc:date>" not in first


def test_matplotlib_export_restores_rcparams():
    before = {key: plt.rcParams[key] for key in ("svg.fonttype", "svg.hashsalt")}
    mpl_fig, _ = plt.subplots()
    mpl_to_svg(mpl_fig)
    plt.close(mpl_fig)
    assert {key: plt.rcParams[key] for key in before} == before


def test_panel_imports_matplotlib_svg():
    mpl_fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])

    fig = Figure(width="100mm", height="60mm")
    panel = fig.panel("main", x="5mm", y="5mm", w="50mm", h="30mm")
    panel.add(mpl_fig, id="mpl-panel")

    output = fig.document.to_string()
    assert 'id="mpl-panel"' in output


def test_panel_accepts_a_generic_svg_document_provider():
    class Provider:
        def to_svg_document(self):
            return (
                '<svg xmlns="http://www.w3.org/2000/svg" '
                'viewBox="0 0 100 100"><rect id="plot"/></svg>'
            )

    fig = Figure(width="200px", height="100px")
    panel = fig.panel("main", x=0, y=0, w=200, h=100)
    node = panel.add(Provider(), id="square-plot")

    assert node.get("transform") == "translate(50 0) scale(1)"


def test_matplotlib_exports_credit_figworks_and_matplotlib(tmp_path):
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])
    credit = f"FigWorks v{figworks.__version__} (Matplotlib v{matplotlib.__version__})"

    assert credit in mpl_to_svg(fig)
    save_figure(fig, tmp_path / "plot.svg")
    save_figure(fig, tmp_path / "plot.pdf")
    save_figure(fig, tmp_path / "plot.png")
    assert credit in (tmp_path / "plot.svg").read_text(encoding="utf-8")
    pdf_credit = credit.replace("(", "\\(").replace(")", "\\)")  # escaped in a PDF string
    assert pdf_credit.encode() in (tmp_path / "plot.pdf").read_bytes()
    assert Image.open(tmp_path / "plot.png").info["Software"].startswith(credit)
    plt.close(fig)


def test_matplotlib_export_rasterizes_at_print_resolution():
    """Rasterized artists embed at 300 dpi by default, not the 100 dpi figure default."""
    import base64
    import io
    import re

    import numpy as np

    mpl_fig, ax = plt.subplots(figsize=(2, 1), dpi=100)
    ax.pcolormesh(np.random.default_rng(0).random((20, 20)), rasterized=True)
    widths = {}
    for dpi in (None, 150):
        svg = mpl_to_svg(mpl_fig) if dpi is None else mpl_to_svg(mpl_fig, dpi=dpi)
        data = re.search(r'xlink:href="data:image/png;base64,([^"]+)"', svg).group(1)
        widths[dpi] = Image.open(io.BytesIO(base64.b64decode(data))).size[0]
    plt.close(mpl_fig)
    axes_inches = 2 * mpl_fig.subplotpars.right - 2 * mpl_fig.subplotpars.left
    assert widths[None] >= 0.95 * 300 * axes_inches
    assert widths[150] < widths[None]


def test_math_mathtext_cannot_typeset_is_reported_as_matplotlibs():
    mpl_fig = matplotlib.figure.Figure()
    mpl_fig.text(0.5, 0.5, r"$\bm{x}$")
    with pytest.raises(ValueError, match=r"mathtext[\s\S]*math: latex[\s\S]*\\bm"):
        mpl_to_svg(mpl_fig)
