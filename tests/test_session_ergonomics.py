"""Authoring conveniences: attribute spelling, anchors as points, stroked shapes."""

import pytest

from figworks import Figure


def test_anchor_is_a_coordinate_pair_with_separate_name():
    anchor = Figure(100, 100).panel("p", 10, 20, 40, 60).north
    assert tuple(anchor) == anchor.as_tuple() == (30, 20)
    assert anchor[0] == anchor.x
    assert anchor[-1] == anchor.y
    assert anchor[:] == (30, 20)
    assert len(anchor) == 2
    assert anchor.name == "p.north"
    with pytest.raises(IndexError):
        _ = anchor[2]


@pytest.mark.parametrize("value", ["title", "two\nlines"])
def test_text_svg_attributes_override_theme_defaults(value):
    fig = Figure(100, 100)
    node = fig.text(value, 30, 30, **{"text-anchor": "middle", "font-size": "8pt"})
    assert node.get("text-anchor") == "middle"
    assert node.get("font-size") == "8pt"
    label = fig.label("a", (30, 30), **{"font-size": "9pt", "font-weight": "bold"})
    assert label.get("font-size") == "9pt"
    assert label.get("font-weight") == "bold"


def test_conflicting_attribute_spellings_are_rejected():
    with pytest.raises(ValueError, match="Duplicate SVG attribute"):
        Figure(100, 100).text("title", 30, 30, font_size="8pt", **{"font-size": "9pt"})


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("value", [None, "8pt"])
def test_duplicate_spellings_rejected_even_with_none(reverse, value):
    attrs = {"font-size": None, "font_size": value}
    if reverse:
        attrs = dict(reversed(list(attrs.items())))
    with pytest.raises(ValueError, match="Duplicate SVG attribute"):
        Figure(100, 100).text("title", 30, 30, **attrs)


@pytest.mark.parametrize("hyphenated", [False, True])
@pytest.mark.parametrize("label", [False, True])
def test_explicit_none_omits_theme_attributes(hyphenated, label):
    attrs = dict(font_size=None, font_family=None, font_weight=None)
    if hyphenated:
        attrs = {key.replace("_", "-"): value for key, value in attrs.items()}
    fig = Figure(100, 100)
    node = fig.label("a", (30, 30), **attrs) if label else fig.text("x", 30, 30, **attrs)
    assert all(node.get(key) is None for key in ("font-size", "font-family", "font-weight"))


def test_arrow_accepts_hyphenated_attributes_over_theme_defaults():
    fig = Figure(100, 100)
    node = fig.arrow("a", (10, 10), (50, 50), **{"stroke-width": 2})
    assert node.get("stroke-width") == "2"


@pytest.mark.parametrize("shape", ["line", "polyline", "path"])
def test_open_shapes_take_the_theme_stroke_unless_given(shape):
    fig = Figure(100, 100, theme="aps")
    draw = {
        "line": lambda **kw: fig.line(x1=0, y1=0, x2=10, y2=10, **kw),
        "polyline": lambda **kw: fig.polyline([(0, 0), (5, 5), (10, 0)], **kw),
        "path": lambda **kw: fig.path("M 0 0 L 10 10", **kw),
    }[shape]
    node = draw()
    assert node.get("stroke") == fig.theme.stroke
    assert node.get("stroke-width") == fig.theme.stroke_width
    assert node.get("fill") == ("none" if shape == "polyline" else None)
    node = draw(stroke="red", **{"stroke-width": "2pt"})
    assert (node.get("stroke"), node.get("stroke-width")) == ("red", "2pt")
    if shape != "line":
        assert draw(fill="blue").get("fill") == "blue"
    assert draw(stroke=None).get("stroke") is None


def test_closed_shapes_take_only_what_is_given():
    fig = Figure(100, 100)
    node = fig.rect(x=0, y=0, width=10, height=10)
    assert node.get("stroke") is None and node.get("fill") is None
