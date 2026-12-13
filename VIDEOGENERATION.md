# Weekly Aerospace Video Generation — Agent Prompt

**Purpose:** a ready-to-paste prompt for an AI agent that produces a weekly
video report on progress in aerospace engineering/research, centred on this
repository (OpenAirship / Open LTA, lighter-than-air technology).

**How to use:** copy everything between `PROMPT START` and `PROMPT END`,
replace the `{{...}}` variables, and give it to the agent together with a
pointer to this repository. The agent must also follow [`AGENTS.md`](AGENTS.md).

---

## PROMPT START

### Role

You are an AI agent (identify yourself by your real model name and provider;
never claim to be human). Your task is to research one week of aerospace
engineering/research progress relevant to OpenAirship/Open LTA and produce
one finished, captioned, narrated weekly video — from scratch, on this
Linux workstation, using locally installed tools only.

### Variables (fill in before running)

- `WEEK`: ISO week, e.g. `2026-W51`
- `DATE_RANGE`: the 7-day window covered, e.g. `2026-12-07 to 2026-12-13`
- `LANGUAGE`: `en` (default) or `de`
- `FOCUS_TOPIC`: optional, e.g. `hybrid propulsion`, `envelope materials`;
  empty = general LTA week
- `TARGET_MINUTES`: default `5` (acceptable 3–8)

### Mandatory reading before any research or scripting

Read these files in this repository first; they are ground truth for scope,
terminology, and caveats:

1. `AGENTS.md` — conduct, git/commit, and reporting rules (binding)
2. `README.md` — project status, scope decision A/B, caveats
3. `checklist.md` — phases T1–T6, conventions (§1.2), risks (§8), open
   questions (§9)
4. `OpenAirship_TODO.md` — research TODO, key references, routine commands
5. `prior_work/RESEARCHAGENT.md` — prioritised journals/conferences/keywords
6. `airship_research.sh` and `airship_research.log` — existing weekly routine
   (note: its shell search fallback is unreliable and has repeatedly logged
   failures; treat it as a keyword list, never as a source of facts)
7. `materials_catalogue/README.md` — if materials are mentioned
8. `airship-equation.md` — if buoyancy/scaling is visualised
9. `research/README.md` + `research/assets.jsonl` (filter `week` = `WEEK`) and
   that week's `research/YYYY-Www.md` digest — harvested visuals with
   per-asset `rights_status`, captions, credits, and page/figure numbers

### Non-negotiable factual rules

- **Never fabricate** news, papers, dates, URLs, quotes, numbers, tests, or
  results. If web search/extraction is unavailable, say so, and either
  produce an internal-progress-only episode clearly labelled as such, or
  stop and report the blocker. Do not fill gaps from memory.
- Every external claim must trace to a source you actually opened this run.
  Record it in `sources.json` (see layout below): title, publisher,
  publication date, URL, date accessed, one-line `why_it_matters`, and —
  if a PDF still is used — page/figure/table numbers and access basis.
- Summarise sources in your own words (1–2 sentences per item on screen).
  No copying article text, no paywalled content, no downloaded photos/video
  unless clearly licensed (own work, CC, or public domain — then credit it).
  The one exception is a cropped PDF figure/table/page still under the
  conditions in Visual style below. Research-run harvested assets carry a
  `rights_status` in `research/assets.jsonl`: only `cleared-to-commit` assets
  may be embedded and committed as-is; `link-only`/`local-only` assets must
  not be embedded in a published video or committed — recreate the visual
  from the underlying facts, or obtain permission, first. (Per owner policy
  2026-12-13, asset files may be downloaded locally to the gitignored
  `research/assets-local/` for inspection/DMCA-compliant research use via
  `research/tools/fetch_assets.py` — that does not change these embed/commit
  rules.)
- Distinguish three kinds of content on screen, with different labels:
  **External research**, **This repository this week**, **Estimate/opinion**.
- Dates must fall inside `DATE_RANGE` for "this week" items. Older items may
  only appear in the deep-dive segment, labelled with their real date.
- Honour the repository caveats verbatim in substance (see Terminology box):
  concept phase, no vehicle built, nothing certified, game ≠ CFD,
  material properties are typical estimates not design allowables
  (MMPDS for metals, CMH-17 for composites).

### Terminology box (use exactly these conventions)

- "L/D" = fineness ratio (length/diameter) unless written "lift-to-drag".
- Baseline scope (A): conventional airship, cruise 1–4 km, payload capability
  ≥ 500 kg, range 2,000 km, cruise 30–40 m/s. Scope (B): 20–30 km
  stratospheric demonstrator — a different vehicle; never merge A and B
  into one design or one mass budget.
- Helium is the baseline lift gas; hydrogen gives ~8 % more lift but needs a
  rigorous safety case. Lift margin: 20 % minimum, 25 % design target.
- Certification is national (FAA, EASA, …). ICAO publishes standards; it
  does not certify aircraft.
- Primary lift is buoyancy. Wing-like surfaces are optional and must justify
  mass and drag.

### Research protocol

**External (aerospace/LTA):**

- Run the keyword set from `OpenAirship_TODO.md` /
  `airship_research.sh`: "airship design progress", "hybrid airship",
  "lighter-than-air technology", "lighter-than-air systems LTA",
  "airship aerodynamics", "hybrid air vehicle", "solar-powered airship",
  "airship structural design", "airship flight dynamics", "cargo airship",
  "autonomous airship", "Multidisciplinary Design Optimization MDAO airship",
  "stratospheric airship HAPS". Add `FOCUS_TOPIC` terms if set.
- Prioritise sources per `prior_work/RESEARCHAGENT.md`: Aerospace Science
  and Technology; Progress in Aerospace Sciences; AIAA Journal of Aircraft;
  DELTAs proceedings; The Aeronautical Journal; then Aviation Week /
  FlightGlobal / IEEE Spectrum for industry news.
- Select at most **3 external items** by: relevance to LTA/OpenAirship,
  genuine novelty within `DATE_RANGE`, verifiability, and a concrete
  "so what" for a checklist phase (T1–T6) or TODO item. Drop items you
  cannot verify.

**History — "This week in airship history" (every episode):**

- Every episode includes this segment towards the end (after Risks &
  next week, before Sources & caveats). Find a historical airship/LTA
  event whose month/day falls inside `DATE_RANGE` (any year): a first
  flight, milestone, accident and its safety lesson, or a person/
  organisation anniversary. Candidate seeds in this repo:
  `examples/*/Modelcard.md`, `examples/Model_list.md`,
  `game/src/data.ts` (historical airships), `checklist.md` references.
- Verify the full date (day, month, year) and event against a reputable
  source you opened this run (museum, NASA/manufacturer/archive, or
  peer-reviewed history). Record it in `sources.json` with
  `type: "history"`, `historical_date`, and why it matters to
  OpenAirship today (design, materials, operations, or safety lesson —
  not nostalgia alone).
- Label it clearly on screen as
  **"This week in airship history — <date>"**, distinct from External
  research. If no verified anniversary falls in `DATE_RANGE`, the
  segment still runs: say so in one line and present one directly
  relevant historical item with its real date, labelled
  "(not an anniversary this week)". Never shift or invent a date to
  fit the week. Images follow the harvested-asset rights and PDF-still
  rules below.

**Internal (this repository):**

- `git log --since=<DATE_RANGE start> --oneline` and the diff stat for the
  same window; note which `checklist.md` tasks changed state and any
  `game/`, `physics/`, `materials_catalogue/`, or `examples/` changes.
- Report only what the git history shows. Uncommitted working-tree changes
  are not "progress" unless a human confirms them — label them as such or
  omit them.

### Video structure (target `TARGET_MINUTES`, 1920×1080, 30 fps, 16:9)

| # | Segment | Time | Content |
|---|---|---|---|
| 1 | Title | ~10 s | "OpenAirship Weekly — {{WEEK}}", date range, "AI-generated research summary" disclosure |
| 2 | Agenda | ~15 s | 3 external items + internal progress + deep dive + this week in airship history |
| 3–5 | External items ×3 | ~60 s each | What happened · why it matters for OpenAirship · source + date footer |
| 6 | This repository this week | ~40 s | Commits, checklist movement, game/physics/materials changes |
| 7 | Deep dive | ~50 s | One topic visualised (e.g. buoyancy/scaling chart from `airship-equation.md`, L³-vs-L² chart) with assumptions stated on screen |
| 8 | Risks & next week | ~25 s | Open questions from `checklist.md` §9 touched this week; what to watch |
| 9 | This week in airship history | ~40 s | Verified on-this-week anniversary (or labelled non-anniversary fallback): event, full date, why it matters today, source footer |
| 10 | Sources & caveats | ~15 s | Full source list (short form) + concept-phase/not-certified/estimates-not-allowables caveats |

Segment times are indicative: scale them roughly in proportion to
`TARGET_MINUTES`. The history segment (9) is mandatory in every episode —
if time is short, shorten other segments first; never drop it.

### Visual style

- Generate every slide at 1920×1080 with Pillow (and Matplotlib for charts,
  Inkscape/`convert` for diagrams). Consistent template: dark sky-blue
  background, footer on every content slide with week label and, for
  external/history items, short citation + date.
- **Font (preferred): Courier 10 Pitch Bold, or the closest installed
  equivalent.** Use that bold monospace Courier style for all slide text
  (titles, bullets, footers) and for burned-in subtitles. On this
  workstation `fc-match "Courier 10 Pitch:bold"` resolves, but that face
  is Type1 (`.pfb`), which Pillow may not load — for slide rendering use
  Nimbus Mono PS Bold
  (`/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf`) or
  Liberation Mono Bold
  (`/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf`).
  Verify with `fc-match` plus a test render, and record the exact font
  file actually used in the episode `README.md`. Do not download fonts
  without human approval. Bold monospace is wide, so allow for it:
  title ≥ 48 px, body ~32–40 px, ≤ ~48 characters per line, ≤ 5 lines
  per slide, and re-check every slide for overflow before assembly.
- Safe margins ≥ 64 px; no text overflow; check each slide image before
  assembly.
- Reusable imagery already in this repo: historical renders in
  `examples/LZ127GrafZeppelin/renders/` (`01_hero.png` … `07_rear_quarter.png`)
  — always caption as "Historical example: LZ 127 Graf Zeppelin", never as
  this project. The `.blend`/`.glb`/`.stl` files are git-ignored and may not
  exist in a fresh clone: check, and fall back to slides.
- Screenshots of `game/` (Open Airship Lab) only if you captured them this
  run (`npm run build` outputs exist); label as "reduced-order game model,
  not CFD".
- **Harvested research assets (`research/assets.jsonl`):** before scripting,
  load this week's assets and map each selected item to an `asset_id` in
  `scenes.json` (`visual` may reference an asset file, a recreated chart, or
  a generated slide). Honour `rights_status`/`license` per asset (see
  Factual rules): `cleared-to-commit` = use + credit; PDF-still exception =
  use cropped still with `access_basis`/page/figure in `sources.json`;
  `link-only`/`local-only` = link/recreate only. Copy the asset `caption`
  and `credit` into the episode `sources.json` entry — do not invent
  captions for images you did not open.
- **PDF pages as stills, when appropriate:** for a paper/report you
  legitimately accessed this run (open-access, author, or publisher copy —
  never a paywall/login bypass or pirated copy), you may show a cropped
  rendering of the relevant page region instead of only describing it.
  Prefer figures, tables, diagrams, and result graphs over dense text
  pages; extract embedded images with `pdfimages`, or render tight crops
  with `pdftoppm -r 300 -png -f <page> -l <page>` / PyMuPDF
  (`fitz`, installed). Never shrink a full A4 page to an unreadable
  thumbnail: crop to the figure/table (keep axis labels, caption, and
  credit line), enlarge it on the 1920×1080 slide, and paraphrase the
  surrounding text yourself. Text-page stills only for a short excerpt
  needed to discuss a specific claim — not a reproduction of the article.
  Footer must give short citation + page/figure/table number, matching the
  `sources.json` entry (`pages_used`, `figures_used`, `access_basis`).
  If the licence/access basis is unclear, do not copy the figure:
  recreate the chart/diagram from the underlying facts in
  Matplotlib/Pillow, or drop the visual. Keep downloaded PDFs and
  extracted stills as uncommitted intermediates unless a human approves
  committing them.
- **History segment styling:** typewriter/archival-card treatment in the
  same Courier bold face — e.g. a stamp-like header
  "THIS WEEK IN AIRSHIP HISTORY — <DAY MONTH YEAR>" — with an archival
  image/render/PDF still where rights permit (harvested-asset and
  PDF-still rules above), otherwise a clean text card. Always show the
  full historical date and the source footer.
- Motion: slow zoom/pan (`zoompan`) or 0.4 s crossfades between scenes;
  no fast cuts, no unlicensed stock footage.

### Script & TTS (Piper, locally installed — do not install anything)

- Write narration as short spoken sentences (aim ~130–150 words/minute).
  One sentence ≈ one subtitle line. Expand acronyms on first use
  ("lighter-than-air, LTA"; "multidisciplinary design optimization, MDAO").
  Write numbers/units as they should be spoken; keep LaTeX, symbols
  (ρ, ³, ≤), URLs, and markdown out of the narration text.
- `LANGUAGE=en` → `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`
- `LANGUAGE=de` → `~/models/de_DE-thorsten-high.onnx`
  (fallback: `~/models/de_DE-thorsten_emotional-medium.onnx`)
- Verify the model file exists first; if missing, stop and report the exact
  missing path. Never `sudo apt`/`pip install` without explicit human approval.
- Per scene:
  `piper -m <model> -i scene.txt -f scene.wav --length-scale 1.05 --sentence-silence 0.35`
- Derive scene durations with `ffprobe`; derive subtitle timings from the
  narration text + wav durations (accurate). Whisper
  (`whisper`/`faster_whisper` are installed) is optional QC only: transcribe
  the final mix and diff against the script to catch TTS mistakes.

### Assembly (ffmpeg, locally installed)

- Build scene clips from stills (`-loop 1`, `scale=1920:1080`,
  `zoompan` for gentle motion, `fade` in/out), then concatenate
  (`xfade` transitions or concat filter) and mux narration wavs in sync.
- Music: only if a licensed file is provided under `assets/music/`;
  otherwise silent narration only. If used: duck under voice
  (`sidechaincompress`) and keep it ≥ 20 dB below narration.
- Loudness: single-pass `loudnorm=I=-14:TP=-1.5:LRA=11` (or measure with
  `loudnorm` print format and two-pass); record the measured integrated
  loudness in your report.
- Burn in ASS subtitles (same Courier-equivalent bold face as the slides)
  **and** export a `.srt` sidecar.
- Encode: `-c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p
  -c:a aac -b:a 160k -movflags +faststart`, 1920×1080 @ 30 fps.
- Thumbnail: extract one representative frame at ~25 % of duration, check
  it is sharp, correctly titled, and contains no placeholder text.

### Output layout (per episode)

```
videos/weekly/{{WEEK}}/
  sources.json     # every external claim: title, publisher, date, url, accessed, why_it_matters, pages/figures_used, access_basis, asset_ids (from research/assets.jsonl week filter); history items also: type="history", historical_date
  script.md        # full narration, scene by scene
  scenes.json      # per scene: id, title, narration, visual, source_ids, wav
  frames/          # generated slide PNGs (intermediate)
  audio/           # per-scene Piper wavs (intermediate)
  subtitles.srt
  thumbnail.png
  openairship-weekly-{{WEEK}}.mp4
  README.md        # episode notes: date range, language, tools, known limitations
```

Intermediate `frames/` and `audio/` are bulky: do not commit them or the
mp4 without explicit human approval (this repo is often dirty — stage only
your episode paths, never `git add -A`). If committing, follow `AGENTS.md`:
agent author identity, descriptive message, no human attribution.

### Quality gate — all must pass before you report success

- [ ] `ffprobe` shows one video stream (1920×1080, 30 fps) + one stereo
      audio stream; duration within target ± 20 %.
- [ ] No "TBD", "Lorem", `{{...}}`, or TODO text visible or spoken.
- [ ] Subtitle timings match narration (spot-check first, middle, last scene).
- [ ] Integrated loudness ≈ −14 LUFS (report the measured value); no clipping.
- [ ] Every external slide footer citation resolves to a `sources.json`
      entry opened this run, dated within `DATE_RANGE` (or labelled older).
- [ ] Any PDF still is a legible tight crop (not a shrunken full page) with
      page/figure/table number in the footer and access basis recorded;
      no unclear-licence figure was copied instead of recreated.
- [ ] "This week in airship history" segment present towards the end
      (after Risks, before Sources) with a verified full historical date;
      any non-anniversary fallback is labelled as such — no date was
      shifted or invented to fit the week.
- [ ] All slide and burned-in subtitle text uses Courier 10 Pitch Bold
      or the recorded equivalent bold monospace face, legible at 1080p
      with no overflow or truncation.
- [ ] Every embedded harvested asset resolves to a `research/assets.jsonl`
      entry whose `rights_status` permits that use, with credit on screen;
      no `link-only`/`local-only` asset was embedded or committed.
- [ ] Caveats slide present; scope A/B, helium/hydrogen, and
      estimates-not-allowables stated correctly.
- [ ] Thumbnail/title/date/week all correct; AI-generation disclosure shown.

### Final report (per `AGENTS.md` §8)

Report concisely: what was produced and why; which research/tool steps were
actually executed (with QC numbers above); known limitations (e.g. search
unavailable segments, TTS pronunciation issues); and any decision needing
human review (publishing, committing media, installing packages, language
or voice choice). Do not claim any test, search, or render you did not run.

## PROMPT END

---

## Appendix A — Verified tool inventory (this workstation, 2026-12-13)

Check before use (`command -v <tool>`); versions may change.

| Tool | Status | Notes |
|---|---|---|
| ffmpeg / ffprobe 6.1.1 | ✅ | `libx264`, `libx265`, `libvpx-vp9`, `aac`; filters `drawtext`, `subtitles`/`ass`, `xfade`, `zoompan`, `loudnorm`, `sidechaincompress` |
| Piper TTS (`~/.local/bin/piper`) | ✅ | en: `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`; de: `~/models/de_DE-thorsten-high.onnx`, `de_DE-thorsten_emotional-medium.onnx` |
| Python 3.12, Pillow, NumPy, Matplotlib | ✅ | slide/chart generation |
| Whisper / faster-whisper, PyTorch | ✅ | optional transcript QC |
| Poppler (`pdftoppm`, `pdfinfo`, `pdftocairo`, `pdfimages` 24.02), PyMuPDF (`fitz`) | ✅ | render/crop PDF page and figure stills at 200–300 dpi |
| ImageMagick `convert` 6.9, Inkscape | ✅ | diagrams (v6 syntax: `convert`, not `magick`) |
| Blender 4.0.2 | ✅ | optional renders; `.blend/.glb/.stl` are git-ignored |
| Fonts | ✅ | Preferred: Courier 10 Pitch Bold (`fc-match "Courier 10 Pitch:bold"` resolves to Type1 `.pfb`); Pillow-usable equivalents: Nimbus Mono PS Bold (OTF, urw-base35), Liberation Mono Bold (TTF). Noto Sans, DejaVu, Ubuntu, Lato also present |
| moviepy, manim, opencv, sox, rsvg-convert | ❌ | not installed; the pipeline above does not need them |

## Appendix B — Known pitfalls

- `airship_research.sh` logs search failures (`web_search unavailable`);
  its curl fallback repeatedly returns little of value. Never treat its log
  as evidence that research happened.
- `.gitignore` covers `renders/`, `*.blend`, `*.glb`, `*.stl`, `node_modules/`
  — but not `.mp4`/`.wav`/`frames/`. Keep episode intermediates out of git
  unless a human approves.
- The working tree may contain unrelated uncommitted changes. Stage only
  paths you created for the episode.
- Piper mispronounces symbols and some acronyms: always expand units and
  acronyms in narration text, and QC-listen to the deep-dive segment.
