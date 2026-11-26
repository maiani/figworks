"""Placing content in a box: scaled to fit, or at its own size, and where in the box."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pytest
from lxml import etree

from figworks import Figure
from figworks.core.element import SVG_NS

# 12 pt x 6 pt is 16 px x 8 px; the viewBox is deliberately offset and in other units.
LABEL = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="12pt" height="6pt" viewBox="5 5 24 12">'
    '<rect id="mark" x="5" y="5" width="24" height="12"/></svg>'
)


def placed(
    figure: Figure, ctm: Callable[[etree._Element], np.ndarray]
) -> tuple[float, float, float, float]:
    """Document-px (left, top, width, height) of the label's rect."""
    rect = figure.document.root.find(f".//{{{SVG_NS}}}rect[@id='mark']")
    assert rect is not None
    m = ctm(rect)
    (x0, y0, _), (x1, y1, _) = m @ [5, 5, 1], m @ [29, 17, 1]
    return x0, y0, x1 - x0, y1 - y0


@pytest.mark.parametrize(
    ("align", "corner"),
    [
        ("center", (42.0, 26.0)),
        ("northwest", (10.0, 20.0)),
        ("south", (42.0, 32.0)),
        ("east", (74.0, 26.0)),
    ],
)
def test_fit_none_keeps_the_declared_size_at_the_aligned_point(
    align: str, corner: tuple[float, float], ctm: Callable[[etree._Element], np.ndarray]
) -> None:
    figure = Figure(width=100, height=60)
    panel = figure.panel("p", x=10, y=20, w=80, h=20)
    panel.add(LABEL, id="label", fit="none", align=align)
    assert placed(figure, ctm) == pytest.approx((*corner, 16.0, 8.0))


def test_fit_none_lets_large_content_overhang(
    ctm: Callable[[etree._Element], np.ndarray],
) -> None:
    figure = Figure(width=100, height=60)
    figure.panel("p", x=40, y=30, w=4, h=4).add(LABEL, id="label", fit="none")
    assert placed(figure, ctm) == pytest.approx((34.0, 28.0, 16.0, 8.0))


def test_fit_content_places_the_scaled_content_by_align(
    ctm: Callable[[etree._Element], np.ndarray],
) -> None:
    figure = Figure(width=100, height=60)
    panel = figure.panel("p", x=10, y=20, w=80, h=20)
    panel.add(LABEL, id="label", align="west")  # scaled to 40 x 20, flush left
    assert placed(figure, ctm) == pytest.approx((10.0, 20.0, 40.0, 20.0), abs=1e-3)  # %g scale


def test_stretching_honours_a_viewbox_that_does_not_start_at_the_origin(
    ctm: Callable[[etree._Element], np.ndarray],
) -> None:
    """VecView fits a scene's viewBox to its content, so its origin is rarely 0, 0."""
    figure = Figure(width=100, height=60)
    panel = figure.panel("p", x=10, y=20, w=48, h=36)
    panel.add(LABEL, id="label", preserve_aspect_ratio=False)  # 24 x 12 stretched 2 x 3
    assert placed(figure, ctm) == pytest.approx((10.0, 20.0, 48.0, 36.0))


def test_an_unknown_alignment_is_refused() -> None:
    figure = Figure(width=100, height=60)
    panel = figure.panel("p", x=0, y=0, w=10, h=10)
    with pytest.raises(ValueError, match="align must be one of"):
        panel.add(LABEL, fit="none", align="top-left")


def test_natural_matplotlib_is_the_tight_export_unless_the_canvas_is_asked_for():
    from matplotlib.figure import Figure as MplFigure

    from figworks.core.element import svg_geometry
    from figworks.matplotlib import mpl_to_svg

    plot = MplFigure(figsize=(2, 2))
    ax = plot.add_axes((0.25, 0.25, 0.5, 0.5))
    ax.plot([0, 1], [0, 1])
    figure = Figure("50.8mm", "50.8mm")
    panel = figure.panel("p", 0, 0, "50.8mm", "50.8mm")
    tight = panel.add(plot, id="tight", fit="none")
    vw, vh, vx, vy = svg_geometry(mpl_to_svg(plot))[0]
    assert tight.get("data-figworks-source-box") == f"{vx:g} {vy:g} {vw:g} {vh:g}"
    # The whole 2 in canvas, authored margins included, fills the 50.8 mm panel.
    canvas = panel.add(mpl_to_svg(plot, bbox_inches=None), id="canvas", fit="none")
    assert canvas.get("data-figworks-source-box") == "0 0 144 144"
    assert canvas.get("transform").startswith("translate(0 0)")


def test_a_figure_is_a_source_another_figure_can_place() -> None:
    inner = Figure("40mm", "30mm")
    inner.text("inner", "5mm", "10mm", id="caption")
    outer = Figure("100mm", "60mm")
    outer.text("outer", "50mm", "10mm", id="caption")
    node = outer.panel("p", "10mm", "10mm", "40mm", "30mm").add(inner, id="nested", fit="none")
    assert node.get("transform").startswith("translate(37.7953 37.7953)")
    ids = outer.document.root.xpath("//@id")
    assert len(ids) == len(set(ids)), "the inner caption's id is made unique"
