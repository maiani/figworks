"""Preflight reports observable risks without rendering or changing the figure."""

import base64
from io import BytesIO

import pytest
from lxml import etree
from PIL import Image

from figworks import Figure
from figworks.fonts import ResolvedFace


def fonts(face):
    return ResolvedFace("/fake/font.otf", (face.family,), ((0, 0x10FFFF),))


def figure(body, width=200, height=100):
    fig = Figure(width, height)
    wrapper = etree.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')
    fig.document.root.extend(wrapper)
    return fig


def codes(report):
    return [item.code for item in report.issues]


def test_report_is_read_only_repeatable_and_does_not_replace_export_policy():
    fig = figure('<rect id="box" x="10" y="10" width="20" height="20"/>', "100mm", "50mm")
    before = fig.document.to_string()
    report = fig.check(resolve_fonts=fonts)
    assert report.ok
    assert not report.issues
    assert not report.unchecked
    assert report == fig.check(resolve_fonts=fonts)
    assert fig.document.to_string() == before
    report.raise_for_errors()


def test_duplicate_ids_and_missing_references_are_errors():
    fig = figure('<g id="same"/><g id="same"/><use href="#missing"/>')
    report = fig.check(resolve_fonts=fonts)
    assert not report.ok
    assert codes(report) == ["duplicate-id", "broken-reference"]
    assert report.issues[0].element_id == "same"
    assert report.issues[0].path
    with pytest.raises(ValueError, match="missing"):
        report.raise_for_errors()


def test_font_failures_are_collected():
    fig = figure('<text font-family="Missing">Hello</text>')
    report = fig.check(resolve_fonts=lambda face: None)
    assert not report.ok
    assert "font" in codes(report)
    assert "Missing" in report.issues[0].message


def test_import_scaling_changes_text_and_stroke_thresholds():
    fig = Figure(100, 100)
    fig.panel("p", 0, 0, 50, 50).add(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        '<text id="label" font-size="8pt">Hello</text>'
        '<line id="curve" x1="10" y1="10" x2="90" y2="10" stroke="black" '
        'stroke-width="0.3pt"/></svg>',
        id="plot",
    )
    report = fig.check(resolve_fonts=fonts)
    assert {"small-text", "thin-stroke"} <= set(codes(report))
    assert report.ok  # thresholds are warnings, not structural errors
    assert any("4 pt" in item.message for item in report.issues)
    assert any("0.15 pt" in item.message for item in report.issues)
    disabled = fig.check(min_font_pt=0, min_stroke_pt=0, resolve_fonts=fonts)
    assert "small-text" not in codes(disabled)
    assert "thin-stroke" not in codes(disabled)


def test_inline_overrides_inheritance_and_nonuniform_transform():
    fig = figure(
        '<g font-size="20pt" transform="rotate(30) scale(0.2 3)">'
        '<text id="small" style="font-size: 8pt">Hi</text></g>'
    )
    report = fig.check(resolve_fonts=fonts)
    issue = next(item for item in report.issues if item.code == "small-text")
    assert issue.element_id == "small"
    assert "1.6 pt" in issue.message


def test_page_bounds_follow_transform_order():
    inside = figure(
        '<g transform="translate(100 0) scale(2)"><rect x="10" y="10" width="20" height="20"/></g>'
    )
    outside = figure(
        '<g transform="scale(2) translate(100 0)"><rect x="10" y="10" width="20" height="20"/></g>'
    )
    assert "outside-page" not in codes(inside.check(resolve_fonts=fonts))
    assert "outside-page" in codes(outside.check(resolve_fonts=fonts))


def test_clipping_complex_geometry_and_css_are_explicitly_unchecked():
    fig = figure(
        '<defs><clipPath id="clip"><rect width="10" height="10"/></clipPath></defs>'
        '<g clip-path="url(#clip)"><rect width="500" height="500"/></g>'
        '<path d="M0 0 C100 500 200 100 0 0"/>'
    )
    report = fig.check(resolve_fonts=fonts)
    assert "outside-page" not in codes(report)
    assert any("bounds" in item for item in report.unchecked)
    styled = figure("<style>text {font-size: 20pt; font-family: Custom}</style><text>hi</text>")
    report = styled.check(resolve_fonts=lambda face: pytest.fail("CSS font selection is unknown"))
    assert report.ok
    assert any("Stylesheets" in item for item in report.unchecked)


def test_hidden_shapes_and_definitions_are_not_measured():
    fig = figure(
        '<defs><rect width="999" height="999"/></defs>'
        '<g display="none"><rect width="999" height="999"/></g>'
    )
    assert not fig.check(resolve_fonts=fonts).issues


def raster(width=100, height=100):
    buffer = BytesIO()
    Image.new("RGB", (width, height)).save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def test_raster_dpi_uses_physical_placement_and_aspect_ratio():
    # 100 pixels at 96 CSS px (one inch) is 100 dpi.
    fig = figure(f'<image href="{raster()}" width="96" height="96"/>')
    report = fig.check(resolve_fonts=fonts)
    assert {"embedded-image", "low-resolution"} <= set(codes(report))
    assert "100 dpi" in next(
        item.message for item in report.issues if item.code == "low-resolution"
    )
    # Meet scales the image to 24 px, not the wider viewport.
    fig = figure(f'<image href="{raster()}" width="96" height="24"/>')
    assert "low-resolution" not in codes(fig.check(resolve_fonts=fonts))
    fig = figure(f'<image href="{raster()}" width="96" height="24" preserveAspectRatio="none"/>')
    assert "low-resolution" in codes(fig.check(resolve_fonts=fonts))
    fig = figure(f'<g transform="scale(4)"><image href="{raster()}" width="24" height="24"/></g>')
    assert "low-resolution" in codes(fig.check(resolve_fonts=fonts))


def test_external_resources_are_reported_without_fetching():
    fig = figure(
        '<image href="https://invalid.example/chart.png" width="40" height="40"/>'
        '<rect width="5" height="5" fill="url(other.svg#gradient)"/>'
    )
    report = fig.check(resolve_fonts=fonts)
    assert codes(report).count("external-resource") == 2
    assert any("external" in item for item in report.unchecked)


def test_bad_image_does_not_abort_report():
    fig = figure('<image href="data:image/png;base64,broken" width="40" height="40"/>')
    assert "image-unreadable" in codes(fig.check(resolve_fonts=fonts))


def test_export_feature_warning_depends_on_target():
    fig = figure('<foreignObject/><filter id="f"/><animate attributeName="x"/>')
    assert codes(fig.check(resolve_fonts=fonts)).count("export-feature") == 3
    assert "export-feature" not in codes(fig.check(target="svg", resolve_fonts=fonts))


@pytest.mark.parametrize("transform", ["translate(10px)", "bogus(1)", "scale(1 2 3)"])
def test_unknown_transform_is_not_silently_ignored(transform):
    fig = figure(f'<g transform="{transform}"><rect width="500" height="500"/></g>')
    report = fig.check(resolve_fonts=fonts)
    assert any("transforms" in item for item in report.unchecked)
    assert "outside-page" not in codes(report)


@pytest.mark.parametrize("value", [-1, float("nan"), float("inf")])
def test_invalid_thresholds(value):
    with pytest.raises(ValueError, match="threshold"):
        Figure(100, 100).check(min_font_pt=value)


def test_unknown_target():
    with pytest.raises(ValueError, match="target"):
        Figure(100, 100).check(target="eps")


def test_hidden_and_unused_text_do_not_require_fonts():
    fig = figure(
        '<defs><text font-family="Missing">Unused</text></defs>'
        '<g display="none"><text font-family="Missing">Hidden</text></g>'
        '<text visibility="hidden" font-family="Missing">Hidden</text>'
    )
    report = fig.check(resolve_fonts=lambda face: pytest.fail("unused text must not resolve fonts"))
    assert report.ok


def test_visible_child_of_hidden_text_is_checked():
    fig = figure(
        '<text visibility="hidden" font-family="Missing">Hidden'
        '<tspan visibility="visible">Visible</tspan></text>'
    )
    assert not fig.check(resolve_fonts=lambda face: None).ok


def test_nested_viewport_measurements_are_unchecked():
    fig = figure(
        '<svg viewBox="0 0 10 10" width="100" height="100">'
        '<text font-size="1">Not one output pixel</text></svg>'
    )
    report = fig.check(resolve_fonts=fonts)
    assert "small-text" not in codes(report)
    assert any("viewports" in item for item in report.unchecked)


def test_matplotlib_caps_stylesheet_does_not_disable_font_measurements():
    fig = figure(
        "<defs><style>*{stroke-linejoin: round; stroke-linecap: butt}</style></defs>"
        '<text font-size="3pt">Small</text>'
    )
    report = fig.check(resolve_fonts=fonts)
    assert "small-text" in codes(report)
    assert not any("Stylesheets" in item for item in report.unchecked)


def test_page_sized_native_background_tolerates_svg_number_rounding():
    fig = Figure("180mm", "130mm")
    fig.rect(x=0, y=0, width="180mm", height="130mm", fill="white", stroke="none")
    assert "outside-page" not in codes(fig.check(resolve_fonts=fonts))


def test_uniform_point_viewport_uses_physical_sizes():
    fig = Figure(200, 100)
    fig.document.root.set("width", "200pt")
    fig.document.root.set("height", "100pt")
    fig.document.root.append(etree.fromstring('<text id="label" font-size="8">Eight points</text>'))
    report = fig.check(resolve_fonts=fonts, min_font_pt=7)
    assert "viewport" not in codes(report)
    assert "small-text" not in codes(report)


def test_findings_name_nearest_semantic_group_but_keep_exact_path():
    fig = figure('<g id="spectrum"><text font-size="2">Tiny</text></g>')
    issue = next(
        item for item in fig.check(resolve_fonts=fonts).issues if item.code == "small-text"
    )
    assert issue.element_id == "spectrum"
    assert issue.path.endswith("/*") or "text" in issue.path


def test_a_sub_or_superscript_of_a_large_enough_label_is_a_note():
    # A 7 pt label (28/3 px) with a mathtext subscript at 0.7 of it, and one at 0.49.
    run = '<tspan style="font-size: {}px">{}</tspan>'
    label = run.format(28 / 3, "R") + run.format(0.7 * 28 / 3, "p")
    nested = run.format(28 / 3, "x") + run.format(0.49 * 28 / 3, "2")
    fig = figure(f'<text y="20">{label}</text><text y="40">{nested}</text>', "100mm", "50mm")
    report = fig.check(min_font_pt=5, resolve_fonts=fonts)
    notes = [item for item in report.issues if item.code == "small-script"]
    assert len(notes) == 1 and notes[0].severity == "info" and "4.9 pt" in notes[0].message
    # A script of a script is excused by nothing: it stays a warning.
    assert codes(report).count("small-text") == 1


def test_script_of_a_label_rounded_to_the_threshold_is_a_note():
    # A log-axis tick, 10 with a 0.7 exponent, whose 6 pt base a placement
    # scale has rounded a hair below the threshold.
    run = '<tspan style="font-size: {}px">{}</tspan>'
    body = run.format(8, "10") + run.format(0.7 * 8, "1")
    fig = figure(f'<text y="20" transform="scale(0.999999)">{body}</text>', "100mm", "50mm")
    report = fig.check(min_font_pt=6, resolve_fonts=fonts)
    assert codes(report) == ["small-script"]


def test_small_text_beside_small_text_is_still_a_warning():
    run = '<tspan style="font-size: {}px">{}</tspan>'
    body = run.format(5.5 * 4 / 3, "a") + run.format(0.7 * 5.5 * 4 / 3, "b")
    report = figure(f'<text y="20">{body}</text>', "100mm", "50mm").check(
        min_font_pt=6, resolve_fonts=fonts
    )
    assert "small-script" not in codes(report)
    assert codes(report).count("small-text") == 2


def test_font_shorthand_is_checked_and_measured_like_its_longhands():
    """Matplotlib before 3.10 writes text style only as the ``font`` shorthand."""
    fig = figure(
        "<text style=\"font: italic 3pt 'cmex10'\">Z</text>"
        '<g transform="scale(4)"><text style="font: 3pt \'Heros\'">big</text></g>'
    )
    asked = []

    def resolve(face):
        asked.append(face)
        return None if face.family == "cmex10" else fonts(face)

    report = fig.check(resolve_fonts=resolve)
    assert not report.ok
    font_errors = [item.message for item in report.issues if item.code == "font"]
    assert len(font_errors) == 1
    assert "cmex10:weight=regular:slant=italic" in font_errors[0]
    assert {face.family for face in asked} == {"cmex10", "Heros"}
    small = [item for item in report.issues if item.code == "small-text"]
    assert len(small) == 1, "3 pt is small; 3 pt scaled by 4 is not"
    assert not any("shorthand" in item for item in report.unchecked)


def test_shorthand_size_follows_declaration_order():
    later = figure('<text style="font-size: 20pt; font: 3pt Heros">a</text>')
    earlier = figure('<text style="font: 3pt Heros; font-size: 20pt">a</text>')
    assert "small-text" in codes(later.check(resolve_fonts=fonts))
    assert "small-text" not in codes(earlier.check(resolve_fonts=fonts))


def test_unreadable_font_shorthand_is_an_error_and_its_size_unchecked():
    report = figure('<text style="font: caption">a</text>').check(resolve_fonts=fonts)
    assert "font" in codes(report)
    assert any("shorthand" in item for item in report.unchecked)


@pytest.mark.parametrize("target", ["svg", "pdf", "png"])
def test_matplotlib_imshow_headers_and_natural_size_overflow(target):
    import matplotlib.pyplot as plt

    fig = Figure("100mm", "60mm", theme="aps")
    panel = fig.panel("map", "1mm", "3.5mm", "40mm", "40mm")
    plot, ax = panel.subplots()
    try:
        # Deliberately overhang the 40 mm allocation with a 60 mm canvas.
        plot.set_size_inches(60 / 25.4, 60 / 25.4)
        plot.subplots_adjust(left=0.17, right=0.86)
        im = ax.imshow([[0, 1], [1, 0]], aspect="equal")
        plot.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        panel.add(plot, id="heatmap", fit="none")
        fig.label("a", panel.nw, id="letter")
        before = fig.document.to_string()
        report = fig.check(target=target, resolve_fonts=fonts, min_raster_dpi=10000)
        assert "image-unreadable" not in codes(report)
        assert "low-resolution" in codes(report)
        overflow = next(i for i in report.issues if i.code == "outside-panel")
        assert "map" in overflow.message
        assert overflow.element_id == "heatmap"
        assert any(i.code == "outside-page" and i.element_id == "letter" for i in report.issues)
        assert any(i.code == "outside-page" and i.element_id == "heatmap" for i in report.issues)
        assert fig.document.to_string() == before
        assert report == fig.check(target=target, resolve_fonts=fonts, min_raster_dpi=10000)
    finally:
        plt.close(plot)


def test_natural_viewport_check_fits_transforms_and_deletion():
    fig = Figure(100, 100)
    source = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 40 40"/>'
    panel = fig.panel("p", 30, 30, 40, 40)
    node = panel.add(source, fit="none", id="source")
    assert not fig.check(resolve_fonts=fonts).issues
    node.set("transform", "translate(-100 -100)")
    assert "outside-page" in codes(fig.check(resolve_fonts=fonts))
    fig.document.root.remove(node)
    assert not fig.check(resolve_fonts=fonts).issues


@pytest.mark.parametrize("scale, warns", [(1, False), (0.999999, False), (0.99, True)])
def test_small_text_threshold_tolerates_svg_rounding(scale, warns):
    fig = figure(f'<text x="10" y="20" font-size="6pt" transform="scale({scale})">x</text>')
    report = fig.check(resolve_fonts=fonts)
    assert ("small-text" in codes(report)) is warns
    if warns:
        message = next(i.message for i in report.issues if i.code == "small-text")
        assert "5.94 pt" in message and "threshold 6 pt" in message


def test_bad_embedded_image_explains_inspection_failure():
    fig = figure('<image width="10" height="10" href="data:image/png;base64,!!!"/>')
    report = fig.check(resolve_fonts=fonts)
    warning = next(i for i in report.issues if i.code == "image-unreadable")
    assert "Error:" in warning.message
    assert "re-export" in warning.message
    assert "not an export failure" in warning.message


def test_3d_clipped_geometry_remains_explicitly_unchecked():
    import matplotlib.pyplot as plt

    fig = Figure(300, 200)
    panel = fig.panel("p", 30, 30, 180, 120)
    plot, ax = panel.subplots(subplot_kw={"projection": "3d"})
    try:
        ax.plot([-10, 10], [0, 0], [0, 0])
        ax.set_xlim(-1, 1)
        panel.add(plot, fit="axes")
        assert any("clipped" in item for item in fig.check(resolve_fonts=fonts).unchecked)
    finally:
        plt.close(plot)


def test_unidentified_raster_warning_is_repeatable():
    fig = figure('<image width="10" height="10" href="data:image/png;base64,YWJjZA=="/>')
    report = fig.check(resolve_fonts=fonts)
    assert report == fig.check(resolve_fonts=fonts)
    assert "unsupported or corrupt" in next(
        i.message for i in report.issues if i.code == "image-unreadable"
    )


@pytest.mark.parametrize("axis", ["x", "y"])
@pytest.mark.parametrize("coordinate, offset, warns", [(10, -30, True), (-10, 30, False)])
def test_text_anchor_includes_displacement_before_transform(axis, coordinate, offset, warns):
    fig = figure(
        f'<text {axis}="{coordinate}" d{axis}="{offset}" '
        'transform="translate(5 5) scale(2)">x</text>'
    )
    assert ("outside-page" in codes(fig.check(resolve_fonts=fonts))) is warns


def test_text_coordinate_lists_are_explicitly_unchecked():
    fig = figure('<text x="10" y="20" dx="-30 5">xy</text>')
    report = fig.check(resolve_fonts=fonts)
    assert "outside-page" not in codes(report)
    assert any("multiple coordinates" in value for value in report.unchecked)


def test_empty_text_container_does_not_report_its_unused_anchor():
    fig = figure('<text x="-10"><tspan x="30" y="30">inside</tspan></text>')
    assert "outside-page" not in codes(fig.check(resolve_fonts=fonts))


@pytest.mark.parametrize(
    "transform", ["translate(150 30)", "translate(30 30) scale(2)", "translate(30 30) rotate(45)"]
)
def test_panel_containment_tracks_edited_source_transform(transform):
    fig = Figure(300, 200)
    panel = fig.panel("p", 30, 30, 20, 20)
    source = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"/>'
    node = panel.add(source, fit="none", id="source")
    assert "outside-panel" not in codes(fig.check(resolve_fonts=fonts))
    node.set("transform", transform)
    report = fig.check(resolve_fonts=fonts)
    assert "outside-panel" in codes(report)
    assert "outside-page" not in codes(report)
    warning = next(i for i in report.issues if i.code == "outside-panel")
    assert warning.element_id == "source"
    assert "beyond panel 'p'" in warning.message


def test_panel_allocation_and_source_share_parent_coordinates():
    fig = Figure(300, 200)
    panel = fig.panel("p", 30, 30, 20, 20)
    node = panel.add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 20 20"/>', fit="none")
    parent = etree.SubElement(fig.document.root, "g", transform="translate(20 20) scale(2)")
    parent.append(node)
    assert "outside-panel" not in codes(fig.check(resolve_fonts=fonts))
    node.set("transform", "translate(50 30) translate(-10 -20)")
    warning = next(i for i in fig.check(resolve_fonts=fonts).issues if i.code == "outside-panel")
    assert "10.6 mm" in warning.message


@pytest.mark.parametrize("width,warns", [(0.25, False), (0.249999, False), (0.249, True)])
def test_stroke_threshold_tolerates_only_svg_rounding(width, warns):
    from matplotlib.figure import Figure as MplFigure

    plot = MplFigure(figsize=(2, 2))
    ax = plot.add_axes((0.1, 0.1, 0.8, 0.8))
    ax.set_axis_off()
    ax.plot([0, 1], [0, 1], linewidth=width)
    figure = Figure("50.8mm", "50.8mm")
    figure.add(plot, x=0, y=0, w="50.8mm", h="50.8mm", fit="none")
    issues = figure.check(min_stroke_pt=0.25, resolve_fonts=fonts).issues
    assert any(issue.code == "thin-stroke" for issue in issues) is warns
