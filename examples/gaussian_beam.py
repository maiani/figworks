"""A Gaussian beam diffracting, seen in perspective through three cross-sections.

Panel a follows the beam through three equal-sized cross-sections; they are
virtual sampling planes, not screens, and the beam passes through each. Panel b
gives its 1/e^2 radius and panel c the transverse intensity. All three come from
one ideal paraxial TEM00 model in vacuum, with M^2 = 1; no data are measured.
The schematic expands transverse distances relative to axial ones.

The intensity maps are scene geometry, not embedded plots. A radially symmetric
map is a stack of discs, one per colour band; ``vecview.outlines.to_plane`` lifts
each into its cross-section, so any camera, perspective included, draws it exactly.

Model: https://www.newport.com/n/gaussian-beam-optics
Run ``python examples/gaussian_beam.py`` for SVG, PDF, and PNG. Needs a VecView
with PerspectiveCamera; no TeX installation is needed.
"""

from __future__ import annotations

from itertools import pairwise
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import vecview
from matplotlib.colorbar import ColorbarBase
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap, ListedColormap, to_hex
from vecview import outlines

from figworks import Figure, load_theme

OUT = Path(__file__).resolve().parent / "out"
THEME = load_theme("nature")
INK = "#263744"
COLORS = ("#276c91", "#a35431", "#715096")
SAMPLES = (0.0, 1.0, 2.0)  # distance from the waist, in Rayleigh ranges
NAMES = ("Waist", "One Rayleigh range", "Two Rayleigh ranges")
LABELS = (r"$z=0$", r"$z=z_R$", r"$z=2z_R$")
WAVELENGTH = 0.780  # micrometres, in vacuum
WAIST = 30.0  # micrometres; 1/e^2 intensity radius
RAYLEIGH = np.pi * WAIST**2 / WAVELENGTH / 1000  # mm
CMAP = LinearSegmentedColormap.from_list(
    "beam_intensity", ["#f7f5ef", "#f8d99b", "#e99754", "#bc4c35", "#642c36"]
)
LEVELS = np.linspace(0, 1, 41)  # intensity bands, shared by every map and the scale
BANDS = [to_hex(CMAP((lo + hi) / 2)) for lo, hi in pairwise(LEVELS)]
EDGES = (-0.25, *SAMPLES, 2.25)  # the beam drawn, cut where it crosses a plane


def radius(q):
    """Beam radius in waist units, at distance q in Rayleigh ranges."""
    return np.sqrt(1 + np.asarray(q) ** 2)


def intensity(r, q):
    """Intensity relative to the on-axis intensity at the waist (fixed power)."""
    width = radius(q)
    return np.exp(-2 * (np.asarray(r) / width) ** 2) / width**2


def axial(q):
    """World x at distance q from the waist: five world units per Rayleigh range."""
    return 5 * (np.asarray(q) - 1)


def transverse(q, points):
    """Points given in waists across the beam, lifted into the cross-section at q.

    Half a world unit per waist, which is the expanded transverse scale.
    """
    return outlines.to_plane(points, origin=(axial(q), 0, 2), u=(0, 0.5, 0), v=(0, 0, 0.5))


def circle(r, n=128):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return r * np.column_stack((np.cos(t), np.sin(t)))


def draw_beam(scene):
    # Each stretch between two planes lies in front of the plane before it, as
    # seen from the camera, so it is drawn on the layer above that plane.
    for j, (q0, q1) in enumerate(pairwise(EDGES)):
        layer = 10 * (j + 1)
        scene.polyline(
            layer,
            [(axial(q0), 0, 2), (axial(q1), 0, 2)],
            stroke="#a35431",
            stroke_width=1.0,
            id=f"optical-axis-{j}",
        )
        q = np.linspace(q0, q1, 60)
        r = 0.5 * radius(q)
        # These lines mark the 1/e^2 envelope; the maps show the intensity.
        for i, angle in enumerate(np.radians((0, 90, 180, 270))):
            scene.polyline(
                layer,
                np.column_stack((axial(q), r * np.cos(angle), 2 + r * np.sin(angle))),
                stroke="#c8804b",
                stroke_width=1.1,
                stroke_dasharray="4 3",
                id=f"beam-envelope-{i}-{j}",
            )


def draw_cross_section(scene, k, q):
    layer = 10 * k + 15  # above the beam behind it, below the beam in front
    peak = intensity(0, q)
    square = [(-4, -4), (4, -4), (4, 4), (-4, 4)]  # the map spans four waists each way
    scene.polygon(
        layer,
        transverse(q, square),
        fill=BANDS[0],
        stroke=COLORS[k],
        stroke_width=1.8,
        id=f"plane-{k}",
    )
    # Where the intensity exceeds each level, the next band's colour fills a disc.
    for i, level in enumerate(LEVELS[1:-1], start=1):
        if level >= peak:
            break
        r = radius(q) * np.sqrt(np.log(peak / level) / 2)
        scene.polygon(layer, transverse(q, circle(r)), fill=BANDS[i], id=f"intensity-{k}-{i}")
    scene.polygon(
        layer,
        transverse(q, circle(radius(q))),
        fill="none",
        stroke="#756659",
        stroke_width=0.7,
        stroke_dasharray="3 2",
        id=f"one-e-squared-{k}",
    )
    scene.text(
        50,
        (axial(q), 0, 4.55),
        NAMES[k],
        size=14,
        fill=COLORS[k],
        font_family=THEME.font_family,
        text_anchor="middle",
        id=f"plane-label-{k}",
    )


def beam_scene() -> vecview.Scene:
    camera = vecview.PerspectiveCamera(
        azim_deg=-52, elev_deg=20, scale=40, distance=15, origin=(0, 0, 1.6)
    )
    scene = vecview.Scene(camera, pad=5)
    scene.faces(
        0,
        vecview.box_faces((0, 0, -0.45), (14, 4.8, 0.3)),
        cull=True,
        fill="#edf0f2",
        stroke="#aab7bf",
        stroke_width=0.7,
        id="optical-bench",
    )
    # Parallel rails and equally spaced fiducials make the perspective visible.
    for i, y in enumerate((-2.05, 2.05)):
        scene.cylinder(
            1,
            (-6.7, y, -0.2),
            (6.7, y, -0.2),
            0.07,
            fill="#a5b1bb",
            highlight="#f6f8fa",
            id=f"rail-{i}",
        )
    for i, x in enumerate(np.arange(-6, 7)):
        scene.polyline(
            2,
            [(x, -2.4, -0.29), (x, -2.14, -0.29)],
            stroke="#8d9ba5",
            stroke_width=0.8,
            id=f"bench-tick-{i}",
        )
    draw_beam(scene)
    for k, q in enumerate(SAMPLES):
        draw_cross_section(scene, k, q)
    return scene


def plot_width(ax):
    q = np.linspace(-2.5, 2.5, 401)
    ax.fill_between(q, 0, radius(q), color="#f2e2d1")
    ax.plot(q, radius(q), color=INK, gid="beam-radius")
    for sample, color in zip(SAMPLES, COLORS, strict=True):
        ax.plot(sample, radius(sample), "o", color=color, ms=4, mec="white", mew=0.5)
        ax.vlines(sample, 0, radius(sample), color=color, lw=0.7, ls=":")
    ax.text(0.05, 0.92, r"$w=w_0\,[1+(z/z_R)^2]^{1/2}$", transform=ax.transAxes, va="top")
    ax.set(
        xlim=(-2.5, 2.5),
        ylim=(0, 3.4),
        xlabel=r"Axial distance $z/z_R$",
        ylabel=r"Beam radius $w/w_0$",
        yticks=(0, 1, 2, 3),
    )


def plot_profiles(ax):
    r = np.linspace(-4, 4, 401)
    for i, (q, color, label) in enumerate(zip(SAMPLES, COLORS, LABELS, strict=True)):
        ax.plot(r, intensity(r, q), color=color, label=label, gid=f"profile-{i}")
    ax.set(
        xlim=(-4, 4),
        ylim=(0, 1.08),
        xlabel=r"Transverse position $x/w_0$",
        ylabel=r"Intensity $I/I(0,0)$",
        xticks=(-4, -2, 0, 2, 4),
    )
    ax.legend(frameon=False, loc="upper right", handlelength=1.3)


def plot_scale(ax):
    """The maps' colour bands, as a scale."""
    bands = ListedColormap(BANDS)
    scale = ColorbarBase(
        ax,
        cmap=bands,
        norm=BoundaryNorm(LEVELS, bands.N),
        orientation="horizontal",
        ticks=(0, 0.5, 1),
    )
    scale.solids.set_edgecolor("face")  # no hairline seams between bands
    scale.minorticks_off()
    ax.set_xlabel(r"Intensity $I/I(0,0)$")


def build_figure() -> Figure:
    fig = Figure(width=THEME.page["double"], height="96mm", theme=THEME, background="white")
    panels = fig.grid(
        [["beam", "width"], ["beam", "profiles"]],
        width_ratios=(1.65, 1),
        margins=("5mm", "3mm", "10mm", "6mm"),
        gap=("13mm", "16mm"),
    )
    beam = panels["beam"]
    beam.add(beam_scene(), id="beam-scene")
    # The scale sits in the free lower left of panel a, under the waist plane.
    box = dict(x=beam.x + 0.04 * beam.w, y=beam.y + 0.84 * beam.h, w=0.3 * beam.w, h="2mm")
    scale = fig.panel("intensity-scale", **box)
    plots = [(panels["width"], plot_width), (panels["profiles"], plot_profiles)]
    plots.append((scale, plot_scale))
    with plt.rc_context(THEME.rc() | {"axes.spines.top": False, "axes.spines.right": False}):
        for panel, draw in plots:
            plot, ax = panel.subplots()
            draw(ax)
            panel.add(plot, id=f"{panel.id}-plot", fit="axes")
            plt.close(plot)
    for letter, name in zip("abc", ("beam", "width", "profiles"), strict=True):
        fig.label(letter, panels[name].nw)
    return fig


def main() -> None:
    OUT.mkdir(exist_ok=True)
    fig = build_figure()
    print(fig.check().summary())
    for suffix in (".svg", ".pdf", ".png"):
        fig.save(OUT / f"gaussian_beam{suffix}")
    print(f"wrote {OUT / 'gaussian_beam.svg'}, PDF, and PNG")


if __name__ == "__main__":
    main()
