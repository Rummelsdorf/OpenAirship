# OpenAirship Concept A (OA-01) — procedural Blender concept rendition

A parametric Blender model of this project's own concept airship —
**Scope (A) only**: the conventional commercial airship of
[`README.md`](../../README.md) and [`checklist.md`](../../checklist.md)
(T1.1 baseline: cruise 1–4 km, payload capability ≥ 500 kg, range
2,000 km, cruise 30–40 m/s; helium lift gas). The Scope (B)
stratospheric demonstrator is a different vehicle and is **not** shown.

> **Status:** artist's rendition of an unbuilt concept. No vehicle has
> been built, nothing is certified, and the dimensions below are
> illustrative Phase-1 starting points — **not mass-closed** (see
> Limitations). Like the historical examples in this directory, this is
> a visualisation aid, not an engineering dataset.

![Hero view](renders/01_hero.png)

---

## Key figures

| Feature | Value |
| --- | --- |
| Hull length | 72.0 m |
| Hull diameter | 14.4 m |
| Fineness ratio (L/D) | 5.0 (checklist T1.3 target band 4–6) |
| Hull volume (from profile) | ≈ 8,080 m³ |
| Hull surface (from profile) | ≈ 2,651 m² |
| Net helium lift, ISA (first-order) | ≈ 8,530 kg at sea level → ≈ 5,710 kg at 4 km |
| Overall bounding box | 73.1 × 20.1 × 18.7 m (incl. props, fins, gear) |
| Gondola / cargo body | 16.0 × 3.4 m, forward cabin + aft cargo bay |
| Tail | X-configuration fins (45°) with teal control surfaces |
| Propulsion (illustrative) | 3 electric pusher pods: port, starboard, aft centreline |
| Dorsal solar panels | 6 framed modules (concept feature, not sized) |

Volume, surface and lift are computed from the hull profile by the
build script and recorded in `model_manifest.json`, using the
relations in [`airship-equation.md`](../../airship-equation.md).
Structure + systems mass is still an open Phase-1 budget item, so the
≥ 500 kg payload capability of Scope (A) remains a **target**, not a
result demonstrated by this model.

## Concept features shown

- Smooth hull of revolution with frame seams, teal accent band, nose
  mooring cap and tail cap.
- X-configuration tail fins (fixed part + separate teal control
  surfaces) — chosen over a conventional cruciform to keep the lower
  fin clear of the ground and the aft centreline pod.
- Gondola with cockpit glazing cap, individual cabin window panes
  (forward), blank cargo bay with starboard cargo door (aft), teal
  keel beam, support struts and four landing wheels.
- Three pusher pods on struts with three-bladed propellers.
- Dorsal photovoltaic modules as framed panels following the hull
  curvature.
- Hull lettering “OPEN AIRSHIP” / “OA-01 CONCEPT A” (both sides).

## Regenerate

Prerequisite: Blender 4.0.2 (headless Eevee), as for the LZ 127 example.

```bash
cd examples/OpenAirshipConceptA
blender --background --python build_concept.py
```

To try different dimensions, edit `concept_params.json` (length,
diameter, fin tip radius, gondola size, propeller diameters) and
re-run — geometry, renders and the manifest all update. Colours live
in `build_materials()` and the hull shape in `_HULL_CTRL` at the top
of `build_concept.py`. The build script validates the fineness ratio
(plausible band 3–8) before modelling.

Views produced in `renders/` (1600 × 900): `01_hero`,
`02_side_starboard`, `03_front`, `04_top`, `05_gondola`,
`06_tail_fins`, `07_rear_quarter`.

## Files

| File | Content |
| --- | --- |
| `build_concept.py` | Procedural Blender build/render/export script (the source of truth) |
| `concept_params.json` | Editable dimensions |
| `OpenAirshipConceptA.blend` | Editable scene (git-ignored by default; see note below) |
| `OpenAirshipConceptA.glb` | glTF export for viewers / the game |
| `OpenAirshipConceptA_CFD.stl` | Simplified separate shells (hull, fins, gondola body, nacelles) for external-flow CFD after repair/union |
| `model_manifest.json` | Dimensions, first-order estimates, statistics, limitations (machine-readable) |
| `renders/*.png` | The seven preview renders |

Note: `.blend`/`.glb`/`.stl` and `renders/` are covered by the repo
`.gitignore`; the LZ 127 example set the precedent of force-adding
them so the renditions are browsable in a fresh clone.

## Limitations

- Concept phase: T1.1–T1.3 of `checklist.md` (mission profile,
  propulsion/lift concept, hull geometry) are still open decisions;
  this model visualises one plausible starting point in those bands.
- Not mass-closed: no structure/systems/energy mass budget. In
  particular the electric pods and solar skin are drawn at
  illustrative size and are **not** sized for the 2,000 km / ~20 h
  mission of Scope (A).
- Internal structure, ballonets, gas cells and cargo-handling
  equipment are not modelled.
- The CFD `.stl` is separate overlapping shells, not a watertight
  union — repair in a meshing tool before meshing for CFD.
- Colours and markings are design intent only.

## Provenance

Procedural approach adapted from
[`../LZ127GrafZeppelin/build_lz127.py`](../LZ127GrafZeppelin/build_lz127.py)
(lathe hull, lofted gondola, bevelled fin plates, Eevee view set).
Authored by AI agent Muse Ember 1.1 Free (OpenCode), Blender 4.0.2.
Unlike the LZ 127 reconstruction, there is no historical vehicle
behind this model — every dimension is a current project assumption
to be revised as Phase-1 sizing proceeds.
