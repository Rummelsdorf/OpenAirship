# Rummelsdorf Luftschiff RL 01 — procedural Blender promotional model

A parametric Blender model of the **RL 01 “Rummelsdorf”**: a hybrid
helium / hydrogen / solar-hot-air airship with a transparent upper
hull, a solar sun deck 2 m below the canopy, and 1,000 kg payload
(6 passengers + 2 crew). Built for promotional pictures and video.
Sizing derivations and honest limits are in [`DESIGN.md`](DESIGN.md).

> **Status:** artist's rendition of an unbuilt concept. No vehicle
> has been built, nothing is certified, and the mass budget is a
> target allocation — not mass-closed (see Limitations).

![Hero view](renders/01_hero.png)

---

## Key figures

| Feature | Value |
| --- | --- |
| Hull length × diameter | 60.0 × 15.4 m (L/D 3.90) — sizing *result* inside the requested 40–60 m band |
| Hull volume / surface (from profile) | ≈ 7,701 m³ / ≈ 2,388 m² |
| Net lift, ISA (first-order) | ≈ 7,459 kg SL day → ≈ 6,769 kg at 1,000 m day |
| Mass budget total (incl. 1,000 kg payload) | 6,350 kg (margin +17.5 % SL day, +6.6 % at 1,000 m) |
| Lift mix (by volume) | H₂ cells 55 % · He inert blanket 30 % · hot-air deck 15 % (≈2.6 % of day lift) |
| Upper hull | Transparent canopy (±82° sector) + aluminium ribs/rings |
| Sun deck | Solar shell 2 m below canopy; 23 × 5 m deck at z = +3.05 m, bathing towels, railings, hot-air ducts, staircase to gondola |
| Gondola | 13 m panoramic cabin, 6 passengers + 2-crew cockpit |
| Propulsion | 2 H₂ jet-turbine pods w/ rear ducted fans + 2 electric ducted manoeuvring fans + 2 external H₂ tanks |
| Performance target | 80 km/h cruise, 120 km/h max |
| Tail | X-configuration fins (45°) with teal control surfaces |

## Concept features shown

- Opaque lower hull with frame seams, teal/gold bands, teal
  cheatlines and “RUMMELSDORF” / “RL 01” lettering (both sides).
- Transparent upper canopy with a fine diagonal metal mesh (two
  crossing helical ribbon families, ~0.6 m diamonds, strands
  0.075 m, ~24 % coverage, nose tip to tail) revealing the pale H₂ cell body
  (0.86 R, cell seams) with the helium blanket as the shell space
  outside it.
- Curved solar-cell shell 2 m inside the canopy, centre skylight
  strip open over the sun deck, plus an outer solar skin directly
  beneath the canopy and under-deck wing panels flanking the deck.
- Sun deck with bathing towels (no benches), railings, equipment
  lockers and orange-banded hot-air ducts — from inside in
  `09_sundeck_interior.png`.
- 8 opaque segmented gas-cell crowns directly beneath the sun-deck
  floor, and a 27-tread staircase from the deck aft landing down
  between the cell rows to a hatch on the aft gondola roof
  (`10_staircase_gas_cells.png`).
- Gondola with cockpit glazing, panoramic window panes, passenger
  doors, keel beam, support struts and landing wheels.
- Hybrid propulsion: turbine pods with intake, exhaust stacks and
  rear ducted fans; gondola electric ducted fans; silver H₂ saddle
  tanks with orange bands on the lower aft hull.
- X-configuration tail fins (fixed + separate teal control surfaces).

## Regenerate

Prerequisite: Blender 4.0.2 (headless Eevee), as for the other
examples in this repository.

```bash
cd examples/RummelsdorfRL01
blender --background --python build_rl01.py
```

To try different dimensions, edit `rl01_params.json` (length,
diameter, fin tip radius, gondola size, propeller diameters) and
re-run — geometry, renders and the manifest all update. Colours
live in `build_materials()`; the hull shape in `_HULL_CTRL`.

Promotional flight video (12 s, 288 frames @ 24 fps, 960×540):
camera rises from the gondola aft hatch up the staircase, crosses
the sun deck, exits through the canopy and orbits outside above a
drifting cloud layer with rotors running:

```bash
blender --background RummelsdorfRL01.blend --python render_flight_animation.py
ffmpeg -y -framerate 24 -i renders/flight_frames/frame_%04d.png \
  -c:v libx264 -pix_fmt yuv420p -crf 18 RummelsdorfRL01_flight.mp4
```

Promotional orbit video (5 s, 120 frames @ 24 fps, 854×480):

```bash
blender --background RummelsdorfRL01.blend --python render_orbit_video.py
ffmpeg -y -framerate 24 -i renders/video_frames/frame_%04d.png \
  -c:v libx264 -pix_fmt yuv420p -crf 18 RummelsdorfRL01_promo.mp4
```

Views produced in `renders/` (1600 × 900): `01_hero`,
`02_side_starboard`, `03_front`, `04_top`, `05_gondola`,
`06_tail_fins`, `07_rear_quarter`, `08_canopy_solar_deck`,
`09_sundeck_interior`, `10_staircase_gas_cells`.

## Files

| File | Content |
| --- | --- |
| `build_rl01.py` | Procedural Blender build/render/export script (the source of truth) |
| `render_orbit_video.py` | Orbit-camera promo video frames from the `.blend` |
| `render_flight_animation.py` | Staircase-to-above-clouds flight video (camera path, spinning rotors, clouds) from the `.blend` |
| `rl01_params.json` | Editable dimensions |
| `DESIGN.md` | Sizing, lift/mass/power estimates, safety note, open Phase-1 decisions |
| `RummelsdorfRL01.blend` | Editable scene (git-ignored by default; force-added like the other examples) |
| `RummelsdorfRL01.glb` | glTF export for viewers / the game |
| `RummelsdorfRL01_CFD.stl` | Simplified separate shells for external-flow CFD after repair |
| `RummelsdorfRL01_promo.mp4` | 5 s orbit promo video |
| `RummelsdorfRL01_flight.mp4` | 12 s staircase/deck/outside flight video |
| `model_manifest.json` | Dimensions, first-order estimates, statistics, limitations (machine-readable) |
| `renders/*.png` | The ten preview renders |

## Limitations

- Concept phase: the hydrogen safety case, mass closure, energy
  closure and certification route are all open (see `DESIGN.md` §7).
- Solar electrolysis harvests only ≈2–4 kg H₂/day from surplus —
  makeup/fuel supplement, not a daily lift refill (§4).
- Hot air contributes ≈2.6 % of day net lift at +45 K deck rise;
  the sun deck is primarily a passenger/trim feature (§2).
- The H₂ body is a schematic inner volume (0.86 R), not a
  cell-by-cell tank layout; the He blanket is shell volume, not a
  meshed surface. Internal frame/ballonets/valves are not modelled.
- The CFD `.stl` is separate overlapping shells, not a watertight
  union — repair in a meshing tool before meshing for CFD.
- Canopy transparency is a promotional alpha shader, not physical
  ETFE transmission. Colours and markings are design intent only.

## Provenance

Procedural approach adapted from
[`../OpenAirshipConceptA/build_concept.py`](../OpenAirshipConceptA/build_concept.py)
(lathe hull, lofted gondola, bevelled fin plates, Eevee view set),
extended with a split transparent canopy, internal sun deck and
ducted fans. Authored by AI agent Muse Ember 1.1 Free (OpenCode),
Blender 4.0.2. Design decisions (payload, lift mix, sun deck,
night propulsion, performance, size band, visual style) were made
with the project owner on 2026-12-15; the 60 × 15.4 m size is the
sizing result documented in `DESIGN.md`.
