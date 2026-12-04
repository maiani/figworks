"""Cache source renders as standalone SVGs before placement in the document."""

from __future__ import annotations

import hashlib
import json
import warnings
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

import matplotlib as mpl

from figworks.core.element import local_name, parse_svg, resolve_svg_source, validate_ids

type Frame = tuple[float, float, float, float]

# A trailing processing instruction leaves the producer's SVG bytes intact.
_MARKER = b"\n<?figworks-cache-v2 "


def _render(source: Any, *, axes: bool) -> tuple[str, Frame | None]:
    if not axes:
        return resolve_svg_source(source), None

    from matplotlib.figure import Figure as MplFigure

    from figworks.matplotlib import axes_frame, mpl_to_svg

    if not isinstance(source, MplFigure):
        raise ValueError("fit='axes' needs a Matplotlib figure")
    # Drawing applies any layout engine, fixing the frame before measurement.
    svg = mpl_to_svg(source, bbox_inches=None)
    return svg, axes_frame(source)


def _source_key(source: Any) -> str | bytes | None:
    key_method = getattr(source, "svg_cache_key", None)
    if not callable(key_method):
        return None
    key = key_method()
    if key is not None and not isinstance(key, (str, bytes)):
        raise TypeError("svg_cache_key() must return str, bytes, or None")
    return key


def render_source(
    source: Any, *, directory: Path | None, axes: bool = False
) -> tuple[str, Frame | None]:
    from figworks import __version__

    builder = callable(source) and not callable(getattr(source, "to_svg_document", None))
    key = _source_key(source) if directory is not None else None
    if builder and key is None:
        source = source()
        builder = False
        key = _source_key(source) if directory is not None else None
    if key is None or directory is None:
        return _render(source, axes=axes)

    # A keyed builder may return a Matplotlib figure. Include the bridge's
    # export settings as well as the producer's versioned input key.
    owner = type(source)
    namespace = (owner.__module__, owner.__qualname__)
    if builder:
        namespace = (
            getattr(source, "__module__", namespace[0]),
            getattr(source, "__qualname__", namespace[1]),
        )
    mpl_settings = None
    if builder or not callable(getattr(source, "to_svg_document", None)) or axes:
        mpl_settings = (mpl.__version__, {k: repr(v) for k, v in mpl.rcParams.items()})
    context = json.dumps(
        ("svg-source-v2", namespace, __version__, builder, axes, mpl_settings, type(key).__name__),
        sort_keys=True,
    ).encode()
    token = key.encode() if isinstance(key, str) else key
    key = hashlib.sha256(context + b"\0" + token).hexdigest()
    path = directory / f"{key}.svg"
    try:
        record = _read(path, key, axes=axes)
    except OSError as exc:
        warnings.warn(f"Could not read FigWorks cache {path}: {exc}", stacklevel=3)
        record = None
    if record is not None:
        return record

    value = source() if builder else source
    svg, frame = _render(value, axes=axes)
    if isinstance(value, Path) or (isinstance(value, str) and not value.lstrip().startswith("<")):
        return svg, frame  # Read a builder's returned file again on its next call.
    root = parse_svg(svg)
    if local_name(root) != "svg":
        raise ValueError("Expected an SVG document with an <svg> root")
    validate_ids(root)
    try:
        _write(path, key, svg, frame)
    except OSError as exc:
        warnings.warn(f"Could not write FigWorks cache {path}: {exc}", stacklevel=3)
    return svg, frame


def _read(path: Path, key: str, *, axes: bool) -> tuple[str, Frame | None] | None:
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return None
    svg, marker, trailer = data.rpartition(_MARKER)
    if not marker or not trailer.endswith(b"?>\n"):
        return None
    fields = trailer[:-3].split()
    if len(fields) != (6 if axes else 2) or fields[0] != key.encode():
        return None
    frame_fields = fields[2:]
    if hashlib.sha256(svg + b" " + b" ".join(frame_fields)).hexdigest().encode() != fields[1]:
        return None
    if axes:
        w, h, x, y = map(float, frame_fields)
        return svg.decode(), (w, h, x, y)
    return svg.decode(), None


def _write(path: Path, key: str, svg: str, frame: Frame | None) -> None:
    body = svg.encode()
    bounds = b" ".join(repr(float(value)).encode() for value in frame or ())
    checksum = hashlib.sha256(body + b" " + bounds).hexdigest().encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(tmp.name)
    try:
        with tmp:
            tmp.write(body)
            tmp.write(_MARKER + b" ".join((key.encode(), checksum, bounds)) + b"?>\n")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
