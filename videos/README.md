# OpenAirship Weekly — video generation

One generic generator for every weekly episode. Per-episode build scripts
are retired; episodes are data (`episode.json`), the engine is shared.

```bash
# render slides + narration + subtitles for one episode
python3 videos/generate_weekly_video.py --week 2026-W49
# …and assemble scene clips -> final MP4 + thumbnail
python3 videos/generate_weekly_video.py --week 2026-W49 --assemble
# equivalent explicit form:
python3 videos/generate_weekly_video.py --episode videos/weekly/2026-W49 --assemble
```

## How a run works

1. Do the research run first (`../research/README.md`): digest, `seen.jsonl`,
   harvested assets in `research/assets.jsonl` (+ `fetch_assets.py` downloads).
2. Create `videos/weekly/<WEEK>/episode.json` (schema below) with scenes,
   narration text, placed media and the full `sources` array.
3. Run the generator (above). It renders slides (Pillow, Nimbus Mono PS
   Bold — the Pillow-usable Courier 10 Pitch Bold equivalent), Piper TTS
   (existing WAVs are reused when narration text is unchanged), SRT/ASS
   subtitles, and writes `scenes.json` + `sources.json` into the episode dir.
4. QC per `../VIDEOGENERATION.md` quality gate: extract frames from the
   final MP4 (every external/history scene, both slideshow halves, the
   video panel at two timestamps), check credits/legibility/subtitle
   overlap, `ffprobe` streams/duration, measured loudness. Note: long
   subtitle sentences can wrap up into low right-hand credit lines — keep
   credits ≤3 lines on media scenes and sentences reasonably short.
5. Write the episode `README.md` + `script.md`, commit the episode
   text/code files only. Media binaries, frames/audio/clips and the MP4
   stay uncommitted pending human approval (see rights rules in
   `../VIDEOGENERATION.md`).

## episode.json schema (summary — full docstring in the script)

Top level: `week`, `window_label`, optional `footer_left`, `scenes[]`, `sources[]`.

Scene fields: `id` (`s01`…), `layout` (`title_photo` | `agenda` | `standard`),
`title` (lines), `bullets`/`body`, `notes`, `footer` (right footer text),
`archival` (bool), `chart` (`route`|`bars`|`trajectory`, plus `route`/`bars`
params), `thumbs` (agenda), `narration`, `source_ids`, `title_text`, `visual`,
`media_files`, `media_credit`.

Media (right panel, credit lines drawn under the image):
- `{"kind":"image","file":"research/assets-local/<WEEK>/<asset>.jpg","credit":[…]}`
- `{"kind":"schematic","name":"slipstream"|"fuzzy","credit":[…]}`
- `{"kind":"video","file":"…mp4","trim":[start,end],"frame_at":12,"credit":[…], "label":"…"}`
  (muted overlay panel; slide shows a still frame from the same segment)
- `slideshow: [media, media]` — two images crossfaded at the narration midpoint

Files must actually be opened/inspected before placement (media-first rule
in `../VIDEOGENERATION.md`); placed asset files are copied into the
episode `media/` directory automatically.

## Episodes

| Week | Config | Notes |
|---|---|---|
| 2026-W49 | `weekly/2026-W49/episode.json` | 10 scenes; Pontryagin figs slideshow + deep dive |
| 2026-W50 | `weekly/2026-W50/episode.json` | 15 scenes; Pathfinder video panel, route + bars charts |

Both episodes were converted from their former per-episode `build_video.py`
scripts and regenerated end-to-end (identical narration WAVs reused),
with matching measured QC (W49: −15.01 LUFS; W50: −14.98 LUFS).
