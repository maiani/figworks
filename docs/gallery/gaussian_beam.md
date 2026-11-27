# A Gaussian beam in perspective

*Optics.* A 780 nm beam focused to a 30 µm waist diffracts through three equal-sized cross-sections a Rayleigh range (3.62 mm) apart, beside its radius and its transverse intensity from the same paraxial model.

![A Gaussian beam in perspective](../images/gallery-gaussian_beam.svg)

**What it shows of FigWorks.** A VecView scene in perspective, its bench rails converging. Each intensity map is scene geometry, colour bands lifted into its plane with `outlines.to_plane`, so the beam passes visibly through it. The maps share one intensity scale; transverse distances are expanded relative to axial ones.

**Requires** a VecView with PerspectiveCamera; no TeX.

```bash
python examples/gaussian_beam.py
```

[Python source](https://github.com/maiani/figworks/blob/main/examples/gaussian_beam.py) · [SVG](../images/gallery-gaussian_beam.svg)

## Preflight

Recorded by `python examples/gallery.py`; findings are for review, not a certification.

- `small-script`: 11

Not checked:

- Font/stroke sizes, visibility, raster resolution, and bounds of use instances.
- Painted bounds for paths, text, use, markers, and clipped or filtered content.
