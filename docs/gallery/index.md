# Gallery

Figures from across the sciences, each built by one self-contained script at its printed size, two journal columns wide, in the style of a journal that would print it: the qubit and graphene in Physical Review's (`aps`, 178 mm), the triode in an engineering handbook's (`vintage_style.md`, beside its script), the rest in Nature's (`nature`, 183 mm). Every one pairs a schematic with quantitative panels computed from the model it illustrates, and every element of the SVG stays editable.

Data shown as measurements are simulated, with fixed seeds; each script says which.

<div class="grid cards" markdown>

-   **[A transmon, from device to spectrum](transmon_figure.md)**

    [![A transmon, from device to spectrum](../images/gallery-transmon_figure.svg)](transmon_figure.md)

    *Superconducting qubits.* The device, its circuit and Hamiltonian, the cosine potential with its lowest states, and the charge dispersion that vanishes as E_J/E_C grows.

-   **[Dirac electrons in graphene](graphene_bands.md)**

    [![Dirac electrons in graphene](../images/gallery-graphene_bands.svg)](graphene_bands.md)

    *Condensed matter.* The honeycomb lattice, its two tight-binding bands touching at the Dirac points, the band structure along high-symmetry lines, and the density of states.

-   **[A microring resonator](microring_resonator.md)**

    [![A microring resonator](../images/gallery-microring_resonator.svg)](microring_resonator.md)

    *Photonics.* A ring coupled to a bus waveguide, its comb of resonances, and how the coupling regime shapes each dip.

-   **[A Gaussian beam in perspective](gaussian_beam.md)**

    [![A Gaussian beam in perspective](../images/gallery-gaussian_beam.svg)](gaussian_beam.md)

    *Optics.* A 780 nm beam focused to a 30 µm waist diffracts through three equal-sized cross-sections a Rayleigh range (3.62 mm) apart, beside its radius and its transverse intensity from the same paraxial model.

-   **[Stretching DNA with optical tweezers](optical_tweezers.md)**

    [![Stretching DNA with optical tweezers](../images/gallery-optical_tweezers.svg)](optical_tweezers.md)

    *Biophysics.* A DNA molecule held between two trapped beads, its worm-like-chain force-extension curve, and the Brownian motion that calibrates the trap.

-   **[The action potential](hodgkin_huxley.md)**

    [![The action potential](../images/gallery-hodgkin_huxley.svg)](hodgkin_huxley.md)

    *Neuroscience.* Sodium and potassium channels in the membrane, and the Hodgkin-Huxley model's spikes, conductances, and firing threshold.

-   **[A transiting hot Jupiter](exoplanet_transit.md)**

    [![A transiting hot Jupiter](../images/gallery-exoplanet_transit.svg)](exoplanet_transit.md)

    *Astrophysics.* The transit geometry, a limb-darkened light curve with residuals, and the planet's transmission spectrum.

-   **[Reaction paths on a potential-energy surface](energy_landscape.md)**

    [![Reaction paths on a potential-energy surface](../images/gallery-energy_landscape.svg)](energy_landscape.md)

    *Chemistry.* The Müller-Brown surface in 3D, its minimum-energy path, and the barriers along the reaction coordinate.

-   **[Earth's energy balance and the ice-albedo feedback](climate_energy_balance.md)**

    [![Earth's energy balance and the ice-albedo feedback](../images/gallery-climate_energy_balance.svg)](climate_energy_balance.md)

    *Climate science.* Where the planet gains and loses energy, why its ice edge can jump to a snowball state and back, and how fast the surface warms after CO2 doubles: a diffusive energy-balance model and a two-layer ocean, solved in the script.

-   **[Shocks in a production network](production_network.md)**

    [![Shocks in a production network](../images/gallery-production_network.svg)](production_network.md)

    *Economics.* What a collapse of chip productivity does to every sector of a CES input-output economy, why complementarity breaks Hulten's theorem for large shocks, how orders swell up a supply chain, and why hub suppliers stop shocks averaging out.

-   **[A vacuum triode, from the drafting table](vacuum_triode.md)**

    [![A vacuum triode, from the drafting table](../images/gallery-vacuum_triode.svg)](vacuum_triode.md)

    *Electronics.* A plate in the manner of a mid-century tube manual: the electrode assembly with a quarter cut away, the plate characteristics on graph paper with a load line, and the transconductance constructed on the mutual characteristics, all from Child's law.

</div>

## Rebuild

```bash
python examples/gallery.py         # build and audit every figure
python examples/gallery.py --docs  # also refresh these pages
```

The build needs VecView, VecWire, and TeX, and fails rather than skip a figure. It records each SVG's hash and preflight findings in `examples/out/gallery-report.json`.
