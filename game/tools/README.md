# Offline render pipeline (photo-mode shot descriptors)

Turns an in-game photo descriptor (`screenshots/open-airship-*.json`) into an
offline-rendered still (and optionally a short camera animation) for promo
material.

**Honest scope:** this is a higher-quality *stylised* render of the same world,
not a photorealistic one. The in-browser world is the source of truth; the
offline scene is regenerated from the descriptor's seed with the game's own
`src/world.ts`, so it matches the sim's geometry for the same generator version.
Descriptors captured with older world code may differ. Time of day is not stored
in the descriptor, so the renderer uses a fixed sun; wind streaks and HUD are not
rendered.

## Requirements

- Node 24+ (the exporter imports `src/world.ts` directly via type stripping)
- Blender 4.0+ (`blender` on PATH)
- ffmpeg (only for the animations)

## Usage

One shot:

```bash
cd game
node tools/export-shot.mjs screenshots/<shot>.json screenshots/renders/bundles/<shot>.json [--resolution 385]
blender -b --factory-startup --python tools/render_shot.py -- \
  --bundle screenshots/renders/bundles/<shot>.json \
  --out screenshots/renders/stills/<shot>.png \
  --engine eevee --samples 64 --width 1600 --height 900
```

The terrain grid defaults to 385² (about 31 m facets on the 12 km map; the
old 193² was 62 m). Higher values cost export time and bundle size.

EEVEE runs on software GL here; above roughly 30M TAA sample-pixels
(resolution × samples) it silently renders blank frames, so the renderer
automatically caps the sample count for the requested resolution.

Every descriptor in `screenshots/` (stills, plus animations with `--animate`):

```bash
cd game
bash tools/render_gallery.sh            # stills
bash tools/render_gallery.sh --animate  # stills + 48-frame orbit clips (mp4)
```

Useful flags for `render_shot.py`: `--engine cycles|eevee`, `--samples`,
`--width`, `--height`, `--no-clouds`, `--animate --frames --fps --frames-dir`.
Cycles gives softer light but is much slower on CPU and this Blender build has
no denoiser; EEVEE is the practical default.

## How it works

1. **Exporter** (`export-shot.mjs`): reads the descriptor, regenerates the world
   with `createWorld()` (terrain, water table, biomes, trees, clouds, streams,
   airport/tower sites) and emits a scene bundle JSON: a 385² height/water/biome
   grid (the `--resolution` default; the old 193² was 62 m facets), a
   deterministic tree subset (max 6,000), the cloud list, stream
   polylines, the ship pose plus hull dimensions, and the camera pose.
2. **Renderer** (`render_shot.py`): builds the Blender scene from the bundle:
   vertex-coloured terrain, water surface, stream ribbons, instanced forests,
   camera-facing cloud billboards, the hangar airport and the stepped mooring
   tower, and the airship from the design fields (same proportions as
   `src/three/airshipModel.ts`). It converts the three.js frame
   (x east, y up, z south) to Blender (z up) as `(x, y, z) -> (x, -z, y)` and
   renders with Cycles or EEVEE.
3. **Animation**: `--animate` renders an eased ±12° orbit around the ship with
   a gentle push-in, reorienting the cloud billboards every frame; the gallery
   script encodes the frames to H.264 with ffmpeg.

Rendered output lives in `screenshots/renders/` (stills, animations, bundles;
bundles and logs are generated artifacts and can be deleted).
