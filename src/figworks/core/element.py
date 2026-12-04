"""Shared low-level SVG/XML helpers and element primitives.

This module is the canonical home for helpers that construct, parse, size, and
place SVG content. Higher-level modules (:mod:`figworks.core.document`,
:mod:`figworks.matplotlib`) build on these primitives.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping
from copy import deepcopy
from dataclasses import fields
from pathlib import Path
from typing import Any

import svg
from lxml import etree

SVG_NS = "http://www.w3.org/2000/svg"


def svg_tag(name: str) -> str:
    """Return a fully-namespaced tag name for an SVG element."""
    return f"{{{SVG_NS}}}{name}"


def local_name(node: etree._Element) -> str:
    """Return the local (unprefixed) element name."""
    return etree.QName(node).localname if isinstance(node.tag, str) else ""


def parse_svg(svg_string: str, *, recover: bool = False) -> etree._Element:
    """Parse an SVG string into an lxml element tree."""
    parser = etree.XMLParser(recover=recover, resolve_entities=False)
    root = etree.fromstring(svg_string.encode("utf-8"), parser=parser)
    if root is None or any(isinstance(node, etree._Entity) for node in root.iter()):
        raise ValueError("SVG must contain an element tree without entity references")
    return root


def validate_ids(root: etree._Element) -> None:
    """Reject ambiguous reference targets before editing a document."""
    seen: set[str] = set()
    for node in root.iter():
        name = node.get("id")
        if name is None:
            continue
        if not name or any(character.isspace() for character in name):
            raise ValueError("SVG ids must be nonempty and contain no whitespace")
        if name in seen:
            raise ValueError(f"Duplicate SVG id {name!r}")
        seen.add(name)


def svg_content(root: etree._Element) -> etree._Element:
    """Keep an imported root's identity and styling inside the placement transform."""
    if local_name(root) != "svg":
        raise ValueError("Expected an SVG document with an <svg> root")
    root.tag = svg_tag("g")
    # The caller has already mapped the source viewport into the placement box.
    for name in ("width", "height", "x", "y", "viewBox", "preserveAspectRatio", "version"):
        root.attrib.pop(name, None)
    return root


def _attr_name(field: str) -> str:
    """Map an svg.py field name to its attribute name, as svg.py does."""
    return field.rstrip("_").replace("__", ":").replace("_", "-")


def svg_to_lxml(
    element: svg.Element,
    *,
    raw: Mapping[str, str | None] | None = None,
) -> etree._Element:
    """Render an svg.py element and parse it into an lxml node.

    ``raw`` sets pre-formatted strings for fields svg.py types structurally
    (``transform``, path ``d``, polyline ``points``), keyed by svg.py field name.
    They land where svg.py would have written them, so attribute order matches.
    """
    node = parse_svg(str(element), recover=False)
    for descendant in node.iter():
        if not isinstance(descendant.tag, str):
            continue
        name = etree.QName(descendant)
        if name.namespace is None:
            descendant.tag = svg_tag(name.localname)

    values = {_attr_name(key): value for key, value in (raw or {}).items() if value is not None}
    if values:
        rank = {_attr_name(field.name): index for index, field in enumerate(fields(element))}
        existing = list(node.attrib.items())
        # svg.py writes typed fields first, in field order, then data/extra attributes.
        field_count = len(element.as_dict())
        head = [(str(key), str(value)) for key, value in existing[:field_count]]
        head = sorted([*head, *values.items()], key=lambda item: rank.get(item[0], len(rank)))
        tail = [(str(key), str(value)) for key, value in existing[field_count:]]
        node.attrib.clear()
        for key, value in [*head, *tail]:
            node.set(key, value)
    return node


def svg_kwargs(attrs: dict[str, Any], *, drop_none: bool = True) -> dict[str, Any]:
    """Normalize SVG attribute spelling and drop empty values for svg.py."""
    result: dict[str, Any] = {}
    for key, value in attrs.items():
        name = key.replace("-", "_")
        if name in result:
            raise ValueError(f"Duplicate SVG attribute spelling: {key!r}")
        result[name] = value
    return {key: value for key, value in result.items() if value is not None or not drop_none}


def register_ns(root: etree._Element | None = None) -> None:
    """Register the SVG namespace under the default prefix when unbound.

    Calling this is safe even when a default namespace is already declared;
    lxml rejects re-registering a prefix that any element already uses.
    """
    if root is None or root.nsmap.get(None) != SVG_NS:
        etree.register_namespace("", SVG_NS)


def ensure_defs(root: etree._Element) -> etree._Element:
    """Return the root's ``<defs>`` element, creating it if needed."""
    existing = root.find(svg_tag("defs"))
    if existing is not None:
        return existing
    defs = svg_to_lxml(svg.Defs())
    root.insert(0, defs)
    return defs


def copy_element(child: etree._Element) -> etree._Element:
    """Deep-copy a single lxml element into a detached tree."""
    return deepcopy(child)


_XLINK_HREF = "{http://www.w3.org/1999/xlink}href"


def _unique(candidate: str, taken: set[str]) -> str:
    """``candidate``, or ``candidate-2``, ``candidate-3``... if already taken."""
    name, n = candidate, 1
    while name in taken:
        n += 1
        name = f"{candidate}-{n}"
    return name


_URL = re.compile(r"url\(\s*(['\"]?)#([^)'\"\s]+)\1\s*\)")
# The values an animation of href steps through are references too.
_ANIMATED_HREF = ("values", "from", "to", "by")


def _animates_href(node: etree._Element) -> bool:
    return local_name(node) in ("animate", "set") and node.get("attributeName") in (
        "href",
        "xlink:href",
    )


def _references(root: etree._Element) -> set[str]:
    """The ids ``root`` and its descendants point at."""
    found: set[str] = set()
    for node in root.iter():
        if not isinstance(node.tag, str):
            continue
        for key, value in node.attrib.items():
            if key in ("href", _XLINK_HREF) and value.startswith("#"):
                found.add(value[1:])
            elif key in _ANIMATED_HREF and _animates_href(node):
                found.update(v.strip()[1:] for v in value.split(";") if v.strip().startswith("#"))
            found.update(match[2] for match in _URL.finditer(value))
        if local_name(node) == "style" and node.text:
            found.update(match[2] for match in _URL.finditer(node.text))
    return found


def _rewrite_references(root: etree._Element, renamed: dict[str, str]) -> None:
    """Point every ``url(#id)``, ``href="#id"``, and animated ``href`` at the renamed ids."""
    if not renamed:
        return

    def swap(match: re.Match[str]) -> str:
        quote, old = match.group(1), match.group(2)
        return f"url({quote}#{renamed.get(old, old)}{quote})"

    def target(value: str) -> str:
        name = value.strip()
        return "#" + renamed[name[1:]] if name.startswith("#") and name[1:] in renamed else value

    for node in root.iter():
        if not isinstance(node.tag, str):
            continue
        for key, value in node.attrib.items():
            if not isinstance(value, str):
                continue
            if key in ("href", _XLINK_HREF):
                node.set(key, target(value))
            elif key in _ANIMATED_HREF and _animates_href(node):
                node.set(key, ";".join(target(v) for v in value.split(";")))
            elif "url(" in value:
                node.set(key, _URL.sub(swap, value))
        if local_name(node) == "style" and node.text and "url(" in node.text:
            node.text = _URL.sub(swap, node.text)


def _canonical(node: etree._Element) -> bytes:
    """Serialization that ignores inherited namespace declarations and tail text."""
    # C14N of an element never includes its tail.
    return etree.tostring(node, method="c14n", exclusive=True)


def resolve_id_collisions(
    fragment: etree._Element,
    document: etree._Element,
    namespace: str,
    *,
    reserved_ids: Iterable[str] = (),
    share_definitions: bool = True,
) -> set[etree._Element]:
    """Rename ids in ``fragment`` that already exist in ``document``, in place.

    An id that does not collide is kept, so ids survive placement in the common
    case.  A colliding id becomes ``{namespace}-{id}`` (suffixed further if that
    is taken too), and every reference to it inside the fragment follows.  A
    colliding definition identical to the document's own is not renamed but
    returned, so the caller can drop it and let both share one definition --
    unless it points at an id that is renamed, since the document's copy points
    at the document's own.
    """
    validate_ids(fragment)
    existing = {key: node for node in document.iter() if (key := node.get("id"))}
    collisions = set(existing) | set(reserved_ids)
    # A new name must avoid the fragment's own ids as well as the document's.
    taken = collisions | {key for node in fragment.iter() if (key := node.get("id"))}
    duplicates: dict[etree._Element, set[str]] = {}
    renamed: dict[str, str] = {}

    def rename(node: etree._Element, old: str) -> None:
        new = _unique(f"{namespace}-{old}", taken)
        taken.add(new)
        renamed[old] = new
        node.set("id", new)

    for node in fragment.iter():
        old = node.get("id")
        if not old or old not in existing:
            continue
        if any(ancestor in duplicates for ancestor in node.iterancestors()):
            continue
        parent = node.getparent()
        if (
            share_definitions
            and parent is not None
            and local_name(parent) == "defs"
            and _canonical(node) == _canonical(existing[old])
            and not _definition_has_context(node, fragment, include_root=True)
            and not _definition_has_context(existing[old], document, include_root=False)
        ):
            duplicates[node] = {key for child in node.iter() if (key := child.get("id"))}
    # Sharing an entire definition also shares every id inside it. Decide which
    # subtrees can be shared before renaming any of their descendants.
    while True:
        shared = set().union(*duplicates.values()) if duplicates else set()
        changing = collisions - shared
        stale = [node for node in duplicates if _references(node) & changing]
        if not stale:
            break
        for node in stale:
            duplicates.pop(node)
    for node in fragment.iter():
        if (old := node.get("id")) is not None and old in changing:
            rename(node, old)
    _rewrite_references(fragment, renamed)
    return set(duplicates)


def _definition_has_context(
    node: etree._Element, root: etree._Element, *, include_root: bool
) -> bool:
    """Share only definitions that do not depend on source ancestor styling."""
    neutral = {"id", "transform", "viewBox", "width", "height", "x", "y", "version"}
    for ancestor in node.iterancestors():
        if ancestor is root and not include_root:
            break
        if any(name not in neutral for name in ancestor.attrib):
            return True
        if ancestor is root:
            break
    return False


def svg_intrinsic_size(svg_string: str) -> tuple[float, float, float, float]:
    """Return (width, height, min_x, min_y) of an SVG string."""
    return _intrinsic_size(parse_svg(svg_string))


def _intrinsic_size(root: etree._Element) -> tuple[float, float, float, float]:
    if local_name(root) != "svg":
        raise ValueError("Expected an SVG document with an <svg> root")
    view_box = root.get("viewBox")
    if view_box:
        min_x, min_y, width, height = [float(value) for value in view_box.replace(",", " ").split()]
        if not all(math.isfinite(v) for v in (min_x, min_y, width, height)):
            raise ValueError("SVG viewBox values must be finite")
        if width <= 0 or height <= 0:
            raise ValueError("SVG intrinsic size must be positive")
        return width, height, min_x, min_y
    from figworks.core.units import to_px

    width = to_px(root.get("width", "1px"))
    height = to_px(root.get("height", "1px"))
    if width <= 0 or height <= 0:
        raise ValueError("SVG dimensions must be positive")
    return width, height, 0.0, 0.0


def svg_physical_size(svg_string: str) -> tuple[float, float]:
    """Return the (width, height) an SVG document asks to be drawn at, in px.

    Taken from the root's ``width``/``height`` with their units, falling back to
    the viewBox extents when either is missing.
    """
    return svg_geometry(svg_string)[1]


def svg_geometry(
    svg_string: str,
) -> tuple[tuple[float, float, float, float], tuple[float, float]]:
    """Read the source viewport and physical dimensions from one parsed root."""
    from figworks.core.units import to_px

    root = parse_svg(svg_string)
    intrinsic = _intrinsic_size(root)
    view_w, view_h, _, _ = intrinsic
    width, height = root.get("width"), root.get("height")
    return intrinsic, (
        to_px(width) if width is not None else view_w,
        to_px(height) if height is not None else view_h,
    )


_TRANSFORM_RE = re.compile(r"([a-zA-Z]+)\s*\(([^)]*)\)")


def accumulated_scale(node: etree._Element) -> float:
    """Document px per user unit inside ``node``, from every ancestor transform.

    The linear part of a transform chain scales area by the product of each
    function's determinant, so the uniform scale is its square root. That is
    exact for the translate/uniform-scale chains FigWorks writes, and the mean
    scale for anything else. The document root's viewBox is 1:1 by construction.
    """
    det = 1.0
    current: etree._Element | None = node
    while current is not None:
        for name, args in _TRANSFORM_RE.findall(current.get("transform", "")):
            values = [float(value) for value in args.replace(",", " ").split()]
            if name == "scale":
                det *= values[0] * (values[1] if len(values) > 1 else values[0])
            elif name == "matrix":
                det *= values[0] * values[3] - values[1] * values[2]
        current = current.getparent()
    return math.sqrt(abs(det))


# Which point of a box an alignment names, as fractions of its width and height.
ALIGN: dict[str, tuple[float, float]] = {
    "center": (0.5, 0.5),
    "north": (0.5, 0.0),
    "south": (0.5, 1.0),
    "east": (1.0, 0.5),
    "west": (0.0, 0.5),
    "northeast": (1.0, 0.0),
    "northwest": (0.0, 0.0),
    "southeast": (1.0, 1.0),
    "southwest": (0.0, 1.0),
}


def align_fractions(align: str) -> tuple[float, float]:
    try:
        return ALIGN[align]
    except KeyError:
        raise ValueError(f"align must be one of {sorted(ALIGN)}, got {align!r}") from None


def fit_transform(
    box: tuple[float, float, float, float],
    intrinsic: tuple[float, float, float, float],
    *,
    preserve_aspect_ratio: bool = True,
    align: str = "center",
) -> str:
    """Build a transform that fits ``intrinsic`` content inside ``box``.

    ``box`` is ``(x, y, width, height)`` and ``intrinsic`` is the result of
    :func:`svg_intrinsic_size`. When aspect ratio is preserved the content is
    scaled uniformly and placed by ``align`` in the room left over; otherwise
    it is stretched to fill the box.
    """
    x, y, width, height = box
    src_w, src_h, min_x, min_y = intrinsic
    fx, fy = align_fractions(align)

    shift = f" translate({-min_x:g} {-min_y:g})" if (min_x or min_y) else ""
    if src_w and src_h and width and height and preserve_aspect_ratio:
        scale = min(width / src_w, height / src_h)
        dx = x + (width - src_w * scale) * fx
        dy = y + (height - src_h * scale) * fy
        return f"translate({dx:g} {dy:g}) scale({scale:g}){shift}"
    if src_w and src_h and width and height:
        scale_x = width / src_w
        scale_y = height / src_h
        return f"translate({x:g} {y:g}) scale({scale_x:g} {scale_y:g}){shift}"
    return f"translate({x:g} {y:g})"


def natural_transform(
    box: tuple[float, float, float, float],
    intrinsic: tuple[float, float, float, float],
    physical: tuple[float, float],
    *,
    align: str = "center",
) -> str:
    """Place content at the physical size its document declares, aligned in ``box``.

    Nothing is scaled to fit: an 8 pt label stays 8 pt, and content larger
    than the box overhangs it.
    """
    x, y, width, height = box
    view_w, view_h, min_x, min_y = intrinsic
    own_w, own_h = physical
    if not (view_w and view_h and own_w and own_h):
        raise ValueError("content has no intrinsic size to place at")
    fx, fy = align_fractions(align)
    shift = f" translate({-min_x:g} {-min_y:g})" if (min_x or min_y) else ""
    return (
        f"translate({x + (width - own_w) * fx:g} {y + (height - own_h) * fy:g})"
        f" scale({own_w / view_w:g} {own_h / view_h:g}){shift}"
    )


def resolve_svg_source(source: Any) -> str:
    """Resolve an SVG document, Matplotlib figure, path, or SVG string.

    SVG-producing libraries can integrate without a FigWorks adapter by
    exposing ``to_svg_document()``.  VecTeX fragments implement this small
    protocol directly.
    """
    to_svg_document = getattr(source, "to_svg_document", None)
    if callable(to_svg_document):
        document = to_svg_document()
        if not isinstance(document, str):
            raise TypeError("to_svg_document() must return an SVG string")
        return document

    from matplotlib.figure import Figure as MplFigure

    from figworks.matplotlib import mpl_to_svg

    if isinstance(source, MplFigure):
        return mpl_to_svg(source)
    if isinstance(source, str):
        stripped = source.lstrip()
        if stripped.startswith("<svg") or stripped.startswith("<?xml"):
            return source
        path = Path(source)
        if path.exists():
            return path.read_text(encoding="utf-8")
        return source
    if isinstance(source, Path):
        return source.read_text(encoding="utf-8")
    raise TypeError("Expected an SVG document provider, Matplotlib figure, SVG path, or SVG string")
