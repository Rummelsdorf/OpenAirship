#!/usr/bin/env bash
# Renders every photo descriptor in screenshots/ with the offline pipeline.
# Usage: tools/render_gallery.sh [--animate]
# Stills go to screenshots/renders/stills, animations to .../animations.
set -euo pipefail
cd "$(dirname "$0")/.."

OUT=screenshots/renders
ANIMATE=${1:-}
mkdir -p "$OUT/bundles" "$OUT/stills" "$OUT/animations" "$OUT/frames"

for shot in screenshots/open-airship-*.json; do
  name=$(basename "$shot" .json)
  echo "== $name"
  node tools/export-shot.mjs "$shot" "$OUT/bundles/$name.json"
  blender -b --factory-startup --python tools/render_shot.py -- \
    --bundle "$OUT/bundles/$name.json" --out "$OUT/stills/$name.png" \
    --engine eevee --samples 64 --width 1600 --height 900 \
    > "$OUT/stills/$name.log" 2>&1

  if [ "$ANIMATE" = "--animate" ]; then
    rm -rf "$OUT/frames/$name"
    blender -b --factory-startup --python tools/render_shot.py -- \
      --bundle "$OUT/bundles/$name.json" --out "$OUT/animations/$name.mp4" \
      --engine eevee --samples 16 --width 640 --height 360 --fps 24 \
      --animate --frames 48 --frames-dir "$OUT/frames/$name" \
      > "$OUT/animations/$name.log" 2>&1
    ffmpeg -y -framerate 24 -i "$OUT/frames/$name/frame_%04d.png" \
      -c:v libx264 -pix_fmt yuv420p -crf 20 "$OUT/animations/$name.mp4" > /dev/null 2>&1
    rm -rf "$OUT/frames/$name"
  fi
done
echo "done"
