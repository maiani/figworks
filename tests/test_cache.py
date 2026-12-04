import matplotlib as mpl
import numpy as np
import pytest
from lxml import etree

from figworks import Figure

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><text id="a">{}</text></svg>'


class Scene:
    def __init__(self, value):
        self.value = value

    def svg_cache_key(self):
        return "scene-v1/" + self.value

    def to_svg_document(self):
        print("render", self.value)
        return SVG.format(self.value)


def test_existing_add_calls_reuse_individual_sources(tmp_path, capsys):
    def build(cache_dir, x, color, label):
        fig = Figure(200, 200, cache_dir=cache_dir)
        a = fig.panel("left", x, 20, 50, 50)
        b = fig.panel("right", 90, 20, 50, 50)
        a.add(Scene("trace"), id="measurement", fit="none")
        b.add(Scene(color), id="model")
        fig.label(label, a.nw)
        return fig.to_svg_document()

    first = build(tmp_path, 0, "red", "A")
    assert capsys.readouterr().out == "render trace\nrender red\n"
    moved = build(tmp_path, 10, "red", "B")
    assert capsys.readouterr().out == "" and moved != first
    assert moved == build(None, 10, "red", "B")
    capsys.readouterr()
    edited = build(tmp_path, 10, "blue", "B")
    assert capsys.readouterr().out == "render blue\n"
    assert edited == build(None, 10, "blue", "B")


def test_keyed_matplotlib_builder_reuses_frame_and_tracks_inputs(tmp_path, capsys):
    from matplotlib.figure import Figure as MplFigure

    class Plot:
        def __init__(self, value):
            self.value = value

        def svg_cache_key(self):
            return f"plot-v1/{self.value}"

        def __call__(self):
            print("build")
            plot = MplFigure(figsize=(2, 1))
            ax = plot.add_axes((0.2, 0.3, 0.7, 0.6))
            ax.set_xlabel("Time")
            ax.plot([0, 1], [1, self.value])
            return plot

    def place(x=0, value=1, cache=tmp_path):
        fig = Figure(240, 160, cache_dir=cache)
        fig.panel("p", x, 0, 100, 80).add(Plot(value), id="plot", fit="axes")
        return fig.to_svg_document()

    first = place()
    moved = place(x=10)
    assert capsys.readouterr().out == "build\n" and moved != first
    assert moved == place(x=10, cache=None)
    assert place(value=2) != first
    with mpl.rc_context({"lines.linewidth": 9}):
        restyled = place()
        assert restyled != first and restyled == place(cache=None)
    assert capsys.readouterr().out == "build\n" * 4


@pytest.mark.parametrize("as_builder", [True, False])
def test_unkeyed_memmap_reads_changed_measurement(tmp_path, as_builder):
    filename = str(tmp_path / "measurement.bin")

    def signal():
        reading = np.memmap(filename, dtype="float64", mode="r")[0]
        return SVG.format(reading)

    class Measurement:
        def to_svg_document(self):
            return signal()

    def place(directory):
        fig = Figure(50, 50, cache_dir=directory)
        fig.panel("p", 0, 0, 50, 50).add(signal if as_builder else Measurement())
        return fig.to_svg_document()

    cache = tmp_path / "cache"
    np.array([1.0]).tofile(filename)
    first = place(cache)
    np.array([2.0]).tofile(filename)
    assert first != place(cache) == place(None)
    assert not cache.exists()


def test_unkeyed_builder_runs_but_reuses_its_keyed_result(tmp_path, capsys):
    def build():
        print("build")
        return Scene("a")

    for _ in range(2):
        Figure(50, 50, cache_dir=tmp_path).panel("p", 0, 0, 50, 50).add(build)
    assert capsys.readouterr().out == "build\nrender a\nbuild\n"


def test_file_is_svg_and_recovers_from_damage(tmp_path, capsys):
    def place():
        fig = Figure(50, 50, cache_dir=tmp_path)
        fig.add(Scene("A"), x=0, y=0, w=50, h=50)
        return fig.to_svg_document()

    expected = place()
    (path,) = tmp_path.iterdir()
    assert path.suffix == ".svg"
    assert etree.parse(path).xpath("string(//*[@id='a'])") == "A"
    original = path.read_bytes()
    path.write_bytes(original.replace(b">A<", b">B<"))
    assert place() == expected
    assert path.read_bytes() == original
    assert place() == expected
    assert capsys.readouterr().out == "render A\n" * 2


def test_unfingerprintable_source_and_failed_build(tmp_path, capsys):
    class LiveSource(Scene):
        def svg_cache_key(self):
            return None

    def broken():
        raise RuntimeError("unavailable")

    for _ in range(2):
        panel = Figure(20, 20, cache_dir=tmp_path).panel("p", 0, 0, 20, 20)
        panel.add(LiveSource("live"))
        with pytest.raises(RuntimeError, match="unavailable"):
            panel.add(broken)
    assert capsys.readouterr().out == "render live\n" * 2
    assert not list(tmp_path.iterdir())


def test_builder_returning_svg_path_rereads_source(tmp_path):
    file = tmp_path / "input.svg"

    def source():
        return str(file)

    def build():
        panel = Figure(20, 20, cache_dir=tmp_path / "cache").panel("p", 0, 0, 20, 20)
        panel.add(source)
        return panel.figure.to_svg_document()

    file.write_text(SVG.format("before"))
    assert "before" in build()
    file.write_text(SVG.format("after"))
    assert "after" in build()


def test_fill_uses_the_same_render_as_panel_add(tmp_path, capsys):
    fig = Figure(100, 100, cache_dir=tmp_path)
    fig.panel("p", 0, 0, 50, 50).add(Scene("A"))
    fig.placeholder("slot", 50, 50, 30, 30)
    fig.fill("slot", Scene("A"))
    assert capsys.readouterr().out == "render A\n"
    assert fig.document.root.xpath("//*[local-name()='text']/text()").count("A") == 2
