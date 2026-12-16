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
   (existing raw WAVs are reused when narration text is unchanged; the
   played WAV is re-padded with trailing silence each run), SRT/ASS
   subtitles, and writes `scenes.json` + `sources.json` into the episode dir.
   Top-level options: `language` (`en` → Amy Medium, `de` → Thorsten High;
   `model` overrides), `framing` (`fullscreen` = placed images/videos fill
   the whole frame with a text/credit overlay and aspect-ratio pans,
   default `panel` = legacy side-panel layouts), `sentence_silence`
   (default 0.5 s) and `trailing_pad_s` (default 0.5 s pause after each
   scene/item). `clean_s` (default 5, clamped 3–7) is how long each
   full-screen image/video is shown with no text overlay before the
   overlay fades in.
4. QC per `../VIDEOGENERATION.md` quality gate: extract frames from the
   final MP4 (every external/history scene, both slideshow halves, video
   scenes at two timestamps, pan start/middle/end frames), check
   credits/legibility/subtitle overlap, `ffprobe` streams/duration,
   measured loudness and the 500 ms inter-item pauses. Note: long
   subtitle sentences can wrap up into low credit lines — keep credits
   ≤3 lines on media scenes and sentences reasonably short. On-screen
   lettering is sentence case (never all caps) and the disclosure reads
   "automatically generated".
5. Write the episode `README.md` + `script.md`, commit the episode
   text/code files only. Media binaries, frames/audio/clips and the MP4
   stay uncommitted pending human approval (see rights rules in
   `../VIDEOGENERATION.md`).

## episode.json schema (summary — full docstring in the script)

Top level: `week`, `window_label`, optional `footer_left`, `language`,
`framing`, `model`, `sentence_silence`, `trailing_pad_s`,
`tts_engine` (`piper` default | `chatterbox`), `tts_python`,
`tts_language_id`, `tts_voice_prompt`, `tts_model`, `tts_seed`,
`scenes[]`, `sources[]`. With `tts_engine: "chatterbox"` the generator
calls `chatterbox_tts.py` with the configured venv python (model loaded
once, per-sentence WAVs cached by text hash, exact per-sentence subtitle
cues); the episode python environment must have the Chatterbox
multilingual model installed (see `~/projects/chatterbox/`).
Scene-level `"overlay": "bottom"` stacks the title into the bottom bar
instead of a top bar (e.g. for wide figures whose legend sits at the top).

Scene fields: `id` (`s01`…), `layout` (`title_photo` | `agenda` | `standard`),
`title` (lines), `bullets`/`body`, `notes`, `footer` (right footer text),
`archival` (bool), `chart` (`route`|`bars`|`trajectory`, plus `route`/`bars`
params), `thumbs` (agenda), `narration`, `source_ids`, `title_text`, `visual`,
`media_files`, `media_credit`.

Media:
- `{"kind":"image","file":"research/assets-local/<WEEK>/<asset>.jpg","credit":[…]}`
- `{"kind":"schematic","name":"slipstream"|"fuzzy","credit":[…],"labels":{…}}`
  (`labels` overrides the drawn tag/labels, e.g. for German slides)
- `{"kind":"video","file":"…mp4","trim":[start,end],"frame_at":12,"credit":[…], "label":"…"}`
- `slideshow: [media, media]` — two images crossfaded at the narration midpoint

With `"framing": "fullscreen"` (see `../VIDEOGENERATION.md`), images and
videos fill the whole 1920×1080 frame: stills are cover-scaled with one
dimension at 100 % and panned (wide left-to-right, tall top-to-bottom,
exact 16:9 static), videos are centre-cropped to cover, and title/
bullets/credit/footer sit in semi-opaque overlay bars on a transparent
PNG. With the default `panel` framing they are placed in the right-hand
media panel with credit lines under the image (legacy episodes).

Files must actually be opened/inspected before placement (media-first rule
in `../VIDEOGENERATION.md`); placed asset files are copied into the
episode `media/` directory automatically.

## Episodes

| Week | Config | Notes |
|---|---|---|
| 2026-W49 | `weekly/2026-W49/episode.json` | 10 scenes; Pontryagin figs slideshow + deep dive |
| 2026-W50 | `weekly/2026-W50/episode.json` | 15 scenes; Pathfinder video panel, route + bars charts |
| 2026-W50-de | `weekly/2026-W50-de/episode.json` | German version of W50 (Thorsten High); full-screen media with pans, 500 ms pauses; same research/sources/media as 2026-W50 |

The first two episodes were converted from their former per-episode
`build_video.py` scripts and regenerated end-to-end (identical narration
WAVs reused), with matching measured QC (W49: −15.01 LUFS;
W50: −14.98 LUFS). They use the legacy `panel` framing; new episodes
should use `fullscreen` per `../VIDEOGENERATION.md`.
