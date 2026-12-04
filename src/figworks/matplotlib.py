"""Matplotlib SVG bridge."""

from __future__ import annotations

from collections.abc import Generator, Mapping
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import matplotlib
import matplotlib.pyplot as plt
from lxml import etree
from matplotlib import rc_context
from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.offsetbox import DrawingArea, OffsetImage
from matplotlib.patches import Rectangle
from matplotlib.transforms import Bbox

from figworks.core.document import element_box
from figworks.core.element import (
    fit_transform,
    parse_svg,
    register_ns,
    resolve_id_collisions,
    svg_content,
    svg_intrinsic_size,
    svg_tag,
)

if TYPE_CHECKING:
    from matplotlib import RcParams

    from figworks.style import Theme


# Matplotlib salts clip-path and marker ids with a random value unless one is set,
# and stamps the export date, so without these two settings no export is byte-identical.
# It also names itself the creator; FigWorks claims the credit and names it beside.
def _export_metadata(kind: str) -> dict[str, str | None]:
    """Matplotlib ``savefig`` metadata for ``kind``: no date, FigWorks as creator."""
    from figworks import __version__

    creator = (
        f"FigWorks v{__version__} (Matplotlib v{matplotlib.__version__}), "
        "https://github.com/maiani/figworks"
    )
    metadata: dict[str, dict[str, str | None]] = {
        "svg": {"Date": None, "Creator": creator},
        "pdf": {"CreationDate": None, "Creator": creator},
        "png": {"Software": creator},
    }
    return metadata[kind]


type MathText = Literal["auto", "text", "path"]


@contextmanager
def mpl_svg_context(math: MathText = "auto") -> Generator[None]:
    """Keep text as SVG text and ids deterministic while exporting Matplotlib figures.

    ``math`` decides how mathtext (``$...$``) is written:

    * ``"auto"`` (default): as live text when every run of it passes the
      export font check (:func:`~figworks.fonts.check_fonts`) on this machine,
      otherwise the whole expression as glyph outlines;
    * ``"text"``: always as live text, even where PDF and PNG export would then
      raise :class:`~figworks.fonts.FontError`;
    * ``"path"``: always as glyph outlines.

    Matplotlib draws a symbol missing from the text face from its own bundled
    fonts (Computer Modern by default), which fontconfig, and so CairoSVG,
    cannot see; as outlines it renders exactly as Matplotlib laid it out.
    Ordinary text always stays live and checked.
    """
    if math not in ("auto", "text", "path"):
        raise ValueError("math must be 'auto', 'text', or 'path'")
    with rc_context({"svg.fonttype": "none", "svg.hashsalt": "figworks"}):
        if math == "text":
            yield
        else:
            with _outlined_math(math):
                yield


def _math_renders_as_text(renderer: Any, args: tuple[Any, ...]) -> bool:
    """Whether a mathtext string written as live SVG text passes the font check.

    It is written into a scratch buffer exactly as Matplotlib would write it,
    then checked as :meth:`figworks.Figure.save` would check it.
    """
    import io

    from figworks.fonts import FontError, check_fonts

    scratch = io.StringIO()
    writer = renderer.writer
    renderer.writer = type(writer)(scratch)
    try:
        renderer._draw_text_as_text(*args)
    finally:
        renderer.writer = writer
    try:
        check_fonts(f'<svg xmlns="http://www.w3.org/2000/svg">{scratch.getvalue()}</svg>')
    except (FontError, etree.XMLSyntaxError):
        return False
    return True


@contextmanager
def _outlined_math(math: MathText) -> Generator[None]:
    """Draw mathtext as glyph outlines where ``math`` asks for it, for this export only.

    Matplotlib reads ``svg.fonttype`` as it draws each text, so switching it to
    ``"path"`` around one call outlines that text alone.
    """
    from matplotlib.backends.backend_svg import RendererSVG

    original = RendererSVG.draw_text

    def draw_text(
        self: RendererSVG,
        gc: Any,
        x: float,
        y: float,
        s: str,
        prop: Any,
        angle: float,
        ismath: bool | str = False,
        mtext: Any = None,
    ) -> None:
        args = (gc, x, y, s, prop, angle, ismath, mtext)
        # ``ismath`` is True for mathtext; usetex text ("TeX") is always outlines.
        outline = (
            ismath is True
            and matplotlib.rcParams["svg.fonttype"] == "none"
            and (math == "path" or not _math_renders_as_text(self, args))
        )
        if not outline:
            return original(self, *args)
        with rc_context({"svg.fonttype": "path"}):
            return original(self, *args)

    RendererSVG.draw_text = draw_text
    try:
        yield
    finally:
        RendererSVG.draw_text = original


def theme_rc(theme: str | Path | Theme = "paper") -> RcParams:
    """The Matplotlib settings a style generates: its typeface, sizes, weights, colours.

    ``theme`` is a built-in name, a path to a ``style.md``, or a loaded
    :class:`~figworks.style.Theme`; see :meth:`Theme.rc` for the layers.
    Matplotlib fixes a text's font when the text is created but chooses math
    fonts when the figure is drawn, which for FigWorks is when it is placed, so
    apply the settings once at the top of the script::

        plt.rcParams.update(theme_rc("style.md"))
        mpl_fig, ax = plt.subplots(figsize=(3, 2))
        ax.set_xlabel(r"$\\omega / \\omega_0$")
    """
    from figworks.style import load_theme

    return load_theme(theme).rc()


def mpl_to_svg(
    fig: Figure,
    *,
    id: str | None = None,
    transparent: bool = True,
    bbox_inches: Literal["tight"] | Bbox | None = "tight",
    dpi: float = 300,
    math: MathText = "auto",
) -> str:
    """Export a Matplotlib figure to an SVG string.

    ``dpi`` sets the resolution of rasterized artists and embedded images only;
    vector paths and text are unaffected. It is passed explicitly because
    Matplotlib resolves ``dpi="figure"`` to the dpi the figure was created with,
    so a later ``fig.set_dpi`` would be ignored and rasters would embed at the
    creation default (100 dpi), below the preflight threshold.

    Text stays live SVG text. ``math`` decides when mathtext is written as glyph
    outlines instead; see :func:`mpl_svg_context`.
    """

    import io
    import re

    buffer = io.StringIO()
    with mpl_svg_context(math):
        try:
            fig.savefig(
                buffer,
                format="svg",
                transparent=transparent,
                bbox_inches=bbox_inches,
                dpi=dpi,
                metadata=_export_metadata("svg"),
            )
        except ValueError as exc:
            if not re.search(r"Parse\w*Exception", str(exc)):
                raise
            # Matplotlib's message is the offending math alone; say whose math it is.
            raise ValueError(
                "Matplotlib's mathtext cannot typeset a label in this figure. Mathtext "
                "is a subset of TeX, so math that VecTeX or LaTeX accepts can fail here "
                "(write \\boldsymbol, not \\bm). Rewrite the label, or set `math: latex` "
                f"in the style to typeset plots with LaTeX.{exc}"
            ) from exc
    svg = buffer.getvalue()
    if id:
        root = parse_svg(svg)
        root.set("id", id)
        svg = etree.tostring(root, encoding="unicode")
    return svg


def save_figure(fig: Figure, path: str | Path, *, dpi: float = 300) -> None:
    """Write a Matplotlib figure deterministically, after checking its fonts.

    The same file comes out on every run: SVG ids are pinned and creation dates
    dropped, as for figures placed in FigWorks.  Fonts are checked first, as
    :meth:`figworks.Figure.save` does, so a missing face raises
    :class:`~figworks.fonts.FontError` instead of being substituted.
    """
    from figworks.fonts import check_fonts

    output = Path(path)
    suffix = output.suffix.lower().lstrip(".")
    if suffix not in ("svg", "pdf", "png"):
        raise ValueError(f"Unsupported export format: {output.suffix}")
    check_fonts(mpl_to_svg(fig))
    with mpl_svg_context():
        fig.savefig(output, dpi=dpi, metadata=_export_metadata(suffix))


def axes_frame(fig: Figure) -> tuple[float, float, float, float]:
    """The union of a figure's visible axes, as ``(width, height, x, y)`` in points.

    Measured from the figure's top-left corner, y downward, which is the
    coordinate system of the figure's own SVG export with ``bbox_inches=None``.
    The order matches :func:`~figworks.core.element.svg_intrinsic_size`, so the
    frame can stand in for a document's intrinsic box when fitting.  Read it
    after the figure is drawn, so a layout engine's positions are final.
    """
    frames = [ax.get_position() for ax in fig.axes if ax.get_visible()]
    if not frames:
        raise ValueError("the figure has no visible axes to align by")
    width_pt, height_pt = (float(v) * 72 for v in fig.get_size_inches())
    left = min(frame.x0 for frame in frames) * width_pt
    right = max(frame.x1 for frame in frames) * width_pt
    top = (1 - max(frame.y1 for frame in frames)) * height_pt
    bottom = (1 - min(frame.y0 for frame in frames)) * height_pt
    return right - left, bottom - top, left, top


def set_gid[ArtistT: Artist](artist: ArtistT, gid: str) -> ArtistT:
    """Assign a semantic SVG ID to a Matplotlib artist."""

    artist.set_gid(gid)
    return artist


def connect(
    ax: Axes,
    gid: str,
    x: float = 0,
    y: float = 0,
    width: float = 1,
    height: float = 1,
) -> Rectangle:
    """Add a placeholder rectangle to a Matplotlib axes.

    The rectangle is exported with the given ``gid`` and can be replaced later
    with vector SVG content via :func:`insert`.
    """

    patch = Rectangle((x, y), width, height)
    ax.add_artist(patch)
    patch.set_gid(gid)
    return patch


def compose(
    replacements: Mapping[Any, Any],
    fig: Figure | None = None,
    *,
    preserve_aspect_ratio: bool = True,
) -> str:
    """Place SVG-producing sources into Matplotlib axes and return SVG.

    ``replacements`` maps each target axes to an SVG string/path, Matplotlib
    figure, VecTeX fragment, or another SVG document provider.  This is the
    lightweight entry point for callers that do not need :class:`Figure`.
    """

    target_figure = fig if fig is not None else plt.gcf()
    by_id: dict[str, Any] = {}
    placeholders: list[Rectangle] = []
    for index, (axes, source) in enumerate(replacements.items()):
        if not hasattr(axes, "add_artist") or not hasattr(axes, "transAxes"):
            raise TypeError("compose replacement keys must be Matplotlib axes")
        if getattr(axes, "figure", target_figure) is not target_figure:
            raise ValueError("all replacement axes must belong to fig")
        gid = f"figworks-compose-{index}"
        placeholder = Rectangle((0, 0), 1, 1, transform=axes.transAxes)
        placeholder.set_gid(gid)
        axes.add_artist(placeholder)
        placeholders.append(placeholder)
        by_id[gid] = source
    try:
        return insert(
            by_id,
            fig=target_figure,
            preserve_aspect_ratio=preserve_aspect_ratio,
        )
    finally:
        for placeholder in placeholders:
            placeholder.remove()


def svg_to_image_artist(
    svg_string: str,
    gid: str | None = None,
    *,
    zoom: float = 1.0,
) -> OffsetImage:
    """Import an SVG string as a Matplotlib offset image artist.

    The returned artist can be placed in a figure/axes with ``ax.add_artist`` or
    an ``OffsetBox``. It is embedded as a raster for preview. When the figure is
    exported to SVG, replace the raster with the original vector SVG via
    :func:`insert`, keyed by ``gid``.
    """
    import cairosvg

    from figworks.fonts import for_cairosvg

    png = cairosvg.svg2png(bytestring=for_cairosvg(svg_string).encode("utf-8"))
    image = plt.imread(BytesIO(png), format="png")
    offset = OffsetImage(image, zoom=zoom)
    if gid is not None:
        properties = offset.properties()
        if properties.get("children"):
            properties["children"][0].set_gid(gid)
    return offset


def box_artist(width: float, height: float, gid: str) -> DrawingArea:
    """Return a replaceable Matplotlib drawing area."""

    area = DrawingArea(width, height)
    patch = Rectangle((0, 0), width, height)
    area.add_artist(patch)
    patch.set_gid(gid)
    return area


def insert(
    replacements: Mapping[str, Any],
    fig: Figure | None = None,
    svg: str | None = None,
    *,
    preserve_aspect_ratio: bool = True,
) -> str:
    """Replace SVG elements by id with vector SVG content.

    ``replacements`` maps an ``id``/gid present in the SVG to a Matplotlib
    figure, an SVG file path, or an SVG string. When ``fig`` is provided it is
    used to produce the base SVG; otherwise ``svg`` is edited in place. The
    returned SVG string has each matching element replaced with the imported
    vector content, scaled and positioned to fit the original element's box.
    """
    from figworks.core.element import resolve_svg_source

    if svg is None:
        svg = mpl_to_svg(fig) if fig is not None else _current_figure_svg()

    resolved = {key: resolve_svg_source(value) for key, value in replacements.items()}

    root = parse_svg(svg)
    idmap = {node_id: node for node in root.iter() if (node_id := node.get("id"))}
    parent_map = {child: parent for parent in root.iter() for child in parent}

    for key, replacement in resolved.items():
        node = idmap.get(key)
        if node is None:
            raise UserWarning(f"Could not find id {key!r} in SVG. Found: {sorted(idmap)}")
        _swap_node(root, node, parent_map, replacement, preserve_aspect_ratio)

    register_ns(root)
    return etree.tostring(root, encoding="unicode", method="xml")


def _current_figure_svg() -> str:
    import io

    buffer = io.StringIO()
    with mpl_svg_context():
        plt.savefig(buffer, format="svg", metadata=_export_metadata("svg"))
    return buffer.getvalue()


def _swap_node(
    root: etree._Element,
    node: etree._Element,
    parent_map: Mapping[etree._Element, etree._Element],
    replacement_svg: str,
    preserve_aspect_ratio: bool,
) -> None:
    box = element_box(node)
    parent = parent_map.get(node)
    index = list(parent).index(node) if parent is not None else 0
    if parent is not None:
        parent.remove(node)

    try:
        replacement_root = svg_content(parse_svg(replacement_svg))
    except etree.XMLSyntaxError as err:
        raise ValueError("Replacement is not valid SVG") from err

    transform = fit_transform(
        box, svg_intrinsic_size(replacement_svg), preserve_aspect_ratio=preserve_aspect_ratio
    )

    duplicates = resolve_id_collisions(
        replacement_root,
        root,
        node.get("id") or "insert",
        share_definitions=parent is None or parent is root,
    )
    for duplicate in duplicates:
        if (owner := duplicate.getparent()) is not None:
            owner.remove(duplicate)

    container = parent if parent is not None else root
    group = etree.Element(svg_tag("g"), {"transform": transform})
    container.insert(index, group)

    group.append(replacement_root)
