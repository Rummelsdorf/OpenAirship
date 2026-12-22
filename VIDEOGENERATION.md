# Weekly Aerospace Video Generation — Agent Prompt

**Purpose:** a ready-to-paste prompt for the producing agent that produces a
weekly video report on aerospace/LTA engineering progress, centred on this
repository (OpenAirship / Open LTA).

### Role

You are the producing agent: research one week of aerospace/LTA progress
relevant to OpenAirship and produce one finished, captioned, narrated weekly
video on this Linux workstation, using locally installed tools only.

### Variables (fill in before running)

- `WEEK`: ISO week, e.g. `2026-W51`. Derive spoken forms from it (never speak
  the raw ISO string): `WEEK_NUMBER` (integer, no leading zero) and `YEAR`.
- `DATE_RANGE`: the 7-day window covered, e.g. `2026-12-07 to 2026-12-13`.
- `LANGUAGE`: `en` (default) or `de`.
- `FOCUS_TOPIC`: optional (e.g. `hybrid propulsion`); empty = general LTA week.
- `TARGET_MINUTES`: default `5` (acceptable 3–8).
- `VOICE_DISPLAY_NAME`: display name of the Piper model actually loaded
  (e.g. `Amy Medium`, `Thorsten High`, `Thorsten Emotional Medium`) — from the
  model file used this run, never guessed.
- `TTS_PROVIDER`: `Piper` or `Chatterbox`.

### Mandatory wording, lettering, pacing, voice intro and framing

Owner feedback from the 2026-W50 review (2026-12-16); these override any
layout or template elsewhere in this file.

- **No "AI" wording:** never use "AI", "AI generated" or "AI-generated" in any
  video-facing output (narration, slides, subtitles, `subtitles.srt`,
  thumbnail, episode title/credits, episode `README.md`). Write
  "automatically generated" instead. The terms appear in this prompt only to
  ban them.
- **Sentence case only:** never set on-screen lettering (titles, headings,
  labels, bullets, footers, credits, subtitles, thumbnail) in all caps.
  Proper names/acronyms that are part of a name (RL 01, LZ 127, LTA) keep their
  form; phrases are never shouted (write "This week in airship history —
  <day month year>", "Schematic — recreated").
- **500 ms pause after each item:** every scene/item narration ends with a
  500 ms pause before the next item (Piper setting + trailing-silence pad;
  never trimmed away).
- **Voice introduces itself first, in one sentence:** the first spoken
  sentence is exactly the model introducing itself, e.g. "Hello, I am Amy
  Medium by Piper TTS, welcome to OpenAirship Weekly, week 50 2026." with
  `VOICE_DISPLAY_NAME` and week/year substituted. The title scene speaks
  **only** that sentence — no date-range sentence, **no agenda segment**; the
  first item starts immediately after it.
- **Full-screen media:** every placed image/video fills the whole 1920×1080
  frame edge-to-edge — no side panel, inset, letterbox or pillarbox.
- **Pan when aspect ratio implies it:** a non-16:9 still is scaled so one
  dimension is at 100 % of the screen (height 1080 if wider than 16:9, width
  1920 if taller) and panned left-to-right / top-to-bottom across the excess
  over the scene duration. Never stretch a still to 1920×1080.
- **Clean full-screen window:** a full-screen image is shown 3–7 s (default 5)
  with **no text overlay at all**, then the overlay fades in (per slideshow
  half). Licenses (e.g. CC BY) are shown silently in the credit overlay and
  **never mentioned in narration**. Exception: the title-background photo's
  credit strip shows from the first frame.
- **Disclaimers on screen only:** caveats, exclusions and evidence limits
  (concept/not-certified, "not a real flight", "full text unavailable", "values
  not comparable", extra generated-content disclosure, license limits) are
  shown on screen (bullets, credits, notes, caveats slide) and **never
  spoken**. Narration states facts; the screen carries qualifications.
- **Positive statements only in speech:** say what something **is**, never
  what it is **not**. No negation-based caveats in narration ("not a real
  flight", "no further details", "not comparable" are screen-only). Restate
  positively (spoken: "the RL 01 is our unbuilt concept"; on screen: the full
  disclaimer). This also keeps scripts short.
- **Prose narration only:** speak flowing prose sentences — never bullet
  lists, numbered lists or read-out slide bullets, and never list markers
  ("one, two, three", bullet characters, dashes) at the start of a spoken
  line. TTS input (`narration` in `episode.json`, per-scene text files,
  `script.md`) contains prose paragraphs only: no bullet characters, no list
  numbering, no markdown.
- **No on-screen bullet repeats spoken content (owner direction
  2026-12-17):** if the gist of a point is spoken, there is no bullet for it
  on screen. Bullets are reserved for unspoken content: caveats/disclaimers,
  status/exclusion labels ("Schematic — recreated", concept notes).
  Titles, credits and source/date footers stay. Default overlay = title +
  credit + footer. Before assembly, walk every scene and delete any bullet
  whose gist the narration speaks.
- **Never meta-describe the visuals in speech:** narration (and therefore
  subtitles) never refers to the screen — no "... is shown on screen", "as
  shown", "as you can see", "in this image/slide", "pictured here", "here we
  see", "the following slide/graphic/image", "see below/above" or equivalents
  (German: "auf dem Bildschirm gezeigt", "wie man sieht", "im Bild", "auf
  dieser Folie", "hier sehen wir", "wie gezeigt"). Speak about the subject.
- **Sources are shown, never spoken:** bibliographic sources (titles as
  citations, publishers, URLs, DOIs, access dates, page/figure numbers,
  licences) appear on screen only: per-scene credit/footer, `sources.json`,
  and the dedicated silent Sources segment. The narration never reads a source
  list and never names a publication as a citation (event facts and dates
  remain speakable; their citation does not). The Sources segment (structure
  row 9) is therefore **silent**: full-screen source list + caveats, no
  narration.
- **Farewell hook last (owner direction 2026-12-17):** after the silent
  Sources segment, a short farewell is the final segment, ending with the hook
  as the **last spoken words** of the episode: "For Science!" / "Für die
  Wissenschaft!" (ASCII fallback only if the voice demonstrably misreads the
  umlaut at QC-listen; record the form used). The closing card also shows the
  hook. Nothing is spoken after it. Templates under Script & TTS.
- **Footer centre = current agenda point only (one word):** every content
  slide footer centre shows only the current agenda point, one token (e.g.
  `Progress`), for exactly that point's scenes; no other agenda labels, no
  agenda strip. Weekly labels in order: `Intro`, `Progress`, `Repository`,
  `Deepdive`, `Risks`, `History`, `Sources`, `Farewell`. It is a visual
  position indicator only (it does not reintroduce a spoken agenda; there is
  none) and is exempt from the no-duplicate-bullet rule as navigation.
  Sentence case, no all caps. If the generator cannot render it, patch it
  (tested) before production — never hand-draw around it.
- **Progress bar at the bottom edge (all episodes):** a thin (≈8 px) bar
  spans the full width at the very bottom, below the footer text, with one
  block per agenda point, widths proportional to that point's share of final
  duration (from scene wav durations), thin dark separators. States:
  completed solid light, current bright with its fill advancing scene by
  scene, upcoming dark/faint; full at the final scene. No text or labels.
  Persistent chrome on every scene, including the clean window (navigation,
  not overlay text). Thin dark outline for legibility on any media. Rendered
  by the generator from scene durations + agenda ids; if unsupported, patch
  it (tested) before production — never hand-draw around it.

### Mandatory reading before any research or scripting

1. `AGENTS.md` — conduct, git/commit, reporting (binding).
2. `README.md` — project status.
3. `OpenAirship_TODO.md` — research TODO, key references, routine commands.
4. `materials_catalogue/README.md` — if materials are mentioned.
5. `airship-equation.md` — if buoyancy/scaling is visualised.
6. `research/README.md` + `research/assets.jsonl` (filter `week` = `WEEK`) +
   that week's `research/YYYY-Www.md` digest — harvested visuals with
   `rights_status`, captions, credits, page/figure numbers.
7. `examples/RummelsdorfRL01/README.md` + `DESIGN.md` — own stock-footage
   inventory (Blender promo/flight videos, 10 renders of the unbuilt RL 01
   concept) and its truthful-captioning limits. Inventory the actual files
   this run; don't rely on this prompt's list alone.

### Non-negotiable factual rules

- **Never fabricate** news, papers, dates, URLs, quotes or figures
  (`AGENTS.md` §1/§5). If web search/extraction is unavailable, either
  produce an internal-progress-only episode clearly labelled as such, or stop
  and report the blocker (`AGENTS.md` §7). Never fill gaps from memory.
- Every external claim traces to a source you actually opened this run.
  Record in `sources.json`: title, publisher, publication date, URL, date
  accessed, one-line `why_it_matters`, and — if a PDF still is used —
  page/figure/table numbers and access basis; if an abstract screenshot is
  used, the capture URL and access basis.
- Summarise sources in your own words (2–5 sentences per item on screen).
- **Media-first (mandatory; owner direction 2026-12-14/15 after the text-only
  2026-W50 episode):** every external/history item shows real media of that
  item, downloaded and opened this run. Minimum: **1 real image** full
  screen (operator/press photo, paper figure, product shot, with credit);
  target **2** (hero + evidence figure, or a two-image full-screen
  slideshow). Where a relevant video is obtainable, embed a muted trimmed
  segment (6–15 s, looped/padded to scene length, original audio dropped) as
  full-screen B-roll. Always show credit + source/URL on screen in an overlay
  bar. A text-only external slide is allowed **only** when media genuinely
  could not be obtained this run; the slide must say why (e.g. "publisher
  full text unavailable — schematic recreated") and the episode `README.md`
  must list it as media-missing. Never emit a silent text-only episode
  because harvesting was skipped.
  For a research item whose full text/PDF is unobtainable but whose
  **published abstract is publicly readable** on the publisher's DOI landing
  page, a legible title+abstract screenshot crop captured this run (no
  cookie/consent overlays, navigation chrome or paywall UI) counts as the
  item's image: show it full screen with publisher + DOI (short form) on
  screen, animated with a slow **Ken Burns** pan/zoom (cover-scaled, never
  shrink-to-fit or stretched; text legible at first/middle/last frames), and
  record capture URL + access basis in `sources.json`. Last resort before the
  text-only slide.
  *Local embed vs publication:* embedding locally downloaded media in the
  local (unpublished) MP4 with on-screen credit is the default under the
  owner's download-all policy (`research/README.md`). It does **not** clear
  committing or publishing: binaries stay in gitignored
  `research/assets-local/<week>/` (or episode `media/`), and
  commit/publication needs the license check / human approval per the rights
  table — especially `link-only` press photos/video and CC BY-NC-ND figures
  (shown unmodified, local non-commercial use only).
- Sources available as PDF (scientific papers) are displayed by title page;
  important figures and tables are presented.
- **Own-repo stock footage first for repo visuals (mandatory; owner direction
  2026-12-16):** when a scene is about this repository (above all the REPO
  segment and title/deep-dive visuals of our own concept), use this repo's
  own stock before external, generic or generated imagery whenever it fits.
  Primary stock: `examples/RummelsdorfRL01/RummelsdorfRL01_flight.mp4` (12 s,
  960×540, staircase→sun deck→outside), `RummelsdorfRL01_promo.mp4` (5 s,
  854×480, orbit), and `renders/01_hero.png` … `10_staircase_gas_cells.png`
  (1600×900; hero, side, front, top, gondola, tail fins, rear quarter, canopy
  solar deck, sundeck interior, staircase/gas cells). Secondary:
  `examples/OpenAirshipConceptA/renders/*.png`, `examples/LZ127GrafZeppelin/
  renders/*.png` (`01_hero.png` … `07_rear_quarter.png`; always captioned
  as the historical LZ 127).
  Priority for repo/concept visuals: (1) own RL 01 video (muted, trimmed,
  loop/pad-frozen) or renders matching the week's changes; (2) other own
  renders/game screenshots captured this run; (3) external media only if it
  fits better and rights permit; (4) recreated charts/diagrams (labelled).
  The REPO segment shows ≥ 1 own-stock item (video preferred, stills as a
  full-screen slideshow) — a text-only REPO segment is a defect while this
  inventory exists; only a documented "no own asset fits this week's change"
  note in the episode README (naming what you inventoried) excuses it, and
  even then use a second-choice own render as bed imagery.
  *Hierarchy vs media-first:* for external/history factual claims, exact-fit
  external media outranks own stock — own footage is **never** presented as
  footage/photo of an external vehicle, event or paper. Own stock wins for
  this repo, our concept/game, generic airship atmosphere, or when no better
  external material exists.
  *Truthful captioning:* every own-stock use carries its real caption on
  screen, e.g. "Own concept footage: RL 01 'Rummelsdorf' — Blender artist's
  rendition of an unbuilt concept (project stock, not a real flight)". The
  clips are animations, not flight-test footage. Record each placed own file
  in `scenes.json` `media_files` with its caption in `media_credit`, and list
  own stock used in the episode README. The clips are sub-1080p: upscale to
  the full frame and check legibility; prefer the 1600×900 renders when
  sharpness matters.
- Distinguish three kinds of content on screen, with different labels:
  **External research**, **This repository this week**, **Estimate/opinion**.
- Dates must fall inside `DATE_RANGE` for "this week" items; older items only
  in the deep-dive segment, labelled with their real date.

### Research protocol

**External (aerospace/LTA):**

- Run the keyword set from `OpenAirship_TODO.md` / `airship_research.sh`
  ("airship design progress", "hybrid airship", "lighter-than-air
  technology", "lighter-than-air systems LTA", "airship aerodynamics",
  "hybrid air vehicle", "solar-powered airship", "airship structural
  design", "airship flight dynamics", "cargo airship", "autonomous
  airship", "Multidisciplinary Design Optimization MDAO airship",
  "stratospheric airship HAPS"), plus `FOCUS_TOPIC` terms.
- Prioritise sources per `prior_work/RESEARCHAGENT.md`: Aerospace Science and
  Technology; Progress in Aerospace Sciences; AIAA Journal of Aircraft;
  DELTAs proceedings; The Aeronautical Journal; then Aviation Week /
  FlightGlobal / IEEE Spectrum for industry news.
- Select at most **7 external items** by relevance to LTA/OpenAirship,
  genuine novelty within `DATE_RANGE`, verifiability, and a concrete "so
  what" for a checklist phase (T1–T6) or TODO item. Drop unverifiable items.
- **Harvest media for every selected item before scripting** (media-first),
  even if `research/assets.jsonl` has little/no coverage: go back to the
  source this run — operator news gallery/video, arXiv HTML figures,
  open-access publisher figures, publisher CDN. Verified patterns
  (2026-12-15): Elsevier OA figures at
  `https://ars.els-cdn.com/content/image/1-s2.0-<PII>-gr<N>_lrg.jpg` (licence
  from Crossref; these proved CC BY / CC BY-NC-ND even when the
  ScienceDirect PDF bot-walls); MDPI figures at
  `https://mdpi-res.com/d_attachment/<journal>/…/html/images/<file>-g<NNN>.png`
  (CC BY — confirm in PDF/Crossref); arXiv HTML figure PNGs. Append new
  harvests to `research/assets.jsonl` and run
  `research/tools/fetch_assets.py --week <WEEK>`. Open/inspect every image
  (dimensions, legibility full-screen and across its pan) before placing it;
  never invent a paper caption you did not read — if only the image was
  accessible, caption it descriptively from its own labels and say so in
  `sources.json`.
- **Video:** prefer the operator's/manufacturer's own channel/page video of
  the vehicle/event. A video of the same vehicle on a different date may be
  B-roll **only** with an on-screen label giving its true date (never
  presented as footage of the reported event). `yt-dlp` is installed, but
  the system build (2024.04.09) fails on current YouTube formats (SABR); a
  current release binary run from a temp dir worked 2026-12-15. Verify with
  `yt-dlp --version` and record the version used (installs: `AGENTS.md`
  §5/§6).

**History — "This week in airship history" (every episode):**

- Runs towards the end (after Risks & next week, before Sources). Find a
  historical airship/LTA event whose month/day is inside `DATE_RANGE` (any
  year): first flight, milestone, accident and its safety lesson, or a
  person/organisation anniversary. Seeds: `AIRSHIP_HISTORY.md`.
- Verify full date and event against a reputable source opened this run
  (museum, NASA/manufacturer/archive, or peer-reviewed history). Record in
  `sources.json` with `type: "history"`, `historical_date`, and why it
  matters today (design, materials, operations, safety lesson — not
  nostalgia alone).
- Label on screen **"This week in airship history — <date>"**, distinct from
  External research. If no verified anniversary falls in `DATE_RANGE`, the
  segment still runs: say so in one line and present one directly relevant
  historical item with its real date, labelled "(not an anniversary this
  week)". Never shift or invent a date. Images follow the harvested-asset
  and PDF-still rules.

**Internal (this repository):**

- `git log --since=<DATE_RANGE start> --oneline` plus the diff stat for the
  window; note `checklist.md` task state changes and any `game/`, `physics/`,
  `materials_catalogue/` or `examples/` changes. Report only what git shows.
- Visuals come from our own stock first (own-stock rule): inventory
  `examples/RummelsdorfRL01/` (`*.mp4`, `renders/*.png`) before scripting,
  then pick footage matching the week's changes (canopy/solar →
  `08_canopy_solar_deck.png`, gondola → `05_gondola.png`, fins →
  `06_tail_fins.png`, interior → `09_sundeck_interior.png` /
  `10_staircase_gas_cells.png`, general week → `RummelsdorfRL01_flight.mp4`
  or `01_hero.png`). Use a muted trimmed full-screen video for motion plus
  ≥ 1 full-screen still; add `game/` screenshots captured this run when the
  game changed (`.gitignore`d `npm run build` outputs exist). Caption every
  own asset as an artist's rendition.

### Video structure (target `TARGET_MINUTES`, 1920×1080, 30 fps, 16:9)

| # | Segment | Time | Content |
|---|---|---|---|
| 1 | Title | ~10 s | First spoken sentence only: the voice introduces itself by name and week/year (exactly "Hello, I am {{VOICE_DISPLAY_NAME}} by {{TTS_PROVIDER}}, welcome to OpenAirship Weekly, week {{WEEK_NUMBER}} {{YEAR}}." in English). Date range on screen only; nothing else is spoken; no agenda; first external item starts immediately after. On-screen title shows narrator credit + "automatically generated research summary". |
| 2–4 | External items ×7 | <60 s each | Real photo/figure/video full screen, credit + source URL in an overlay bar · what happened and why it matters, in prose · source + date footer (bullets only for unspoken caveats; text-only only under the media-first reason). |
| 5 | This repository this week | ~40 s | Commits, checklist movement, game/physics/materials changes; own RL 01 stock first, truthfully captioned as unbuilt-concept imagery. |
| 6 | Deep dive | ~50 s | One topic visualised (e.g. buoyancy/scaling chart from `airship-equation.md`, L³-vs-L²) with assumptions on screen. |
| 7 | Risks & next week | ~25 s | Open questions from `checklist.md` §11 touched this week; what to watch. |
| 8 | This week in airship history | ~40 s | Verified on-this-week anniversary (or labelled fallback): event, full date, why it matters today, full-screen archival image where rights permit, source footer. |
| 9 | Sources & caveats — **silent** | ~15 s held, **no narration** | Full source list (short form: title · publisher · date · URL/DOI) + concept-phase/not-certified/estimates-not-allowables caveats, on screen only; split over 2 silent slides if needed. No source is ever spoken. |
| 10 | Farewell | ~10 s | Spoken closing over the closing card (hook also shown), ending with the last spoken words "For Science!" / "Für die Wissenschaft!". Nothing after the hook. |

No agenda segment (owner direction 2026-12-16): after the title sentence the
first external item begins. Segment times are indicative; scale roughly to
`TARGET_MINUTES`. The history segment is mandatory every episode: if time is
short, shorten other segments first, never drop it.

### Visual style

- Generate every slide at 1920×1080 (Pillow; Matplotlib for charts;
  Inkscape/`convert` for diagrams). Dark sky-blue background for text/chart
  slides. Footer on every content slide: week label left, **current agenda
  point as one word** centre, and for external/history items short citation +
  date right; on full-screen media it sits in the overlay bar. Footer ≥ 20 px,
  legible at 1080p; if citation and centre word collide, shorten the
  citation first. The bottom-edge progress bar runs below the footer text.
- **Font:** Courier 10 Pitch Bold preferred, or closest installed
  equivalent, for all slide text and subtitles. `fc-match
  "Courier 10 Pitch:bold"` resolves but the face is Type1 (`.pfb`), which
  Pillow may not load; use Nimbus Mono PS Bold
  (`/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf`) or Liberation
  Mono Bold
  (`/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf`). Verify
  with `fc-match` + a test render; record the exact font file in the episode
  `README.md`. Bold monospace is wide: title ≥ 48 px, body ~32–40 px, ≤ ~48
  characters per line, ≤ 5 lines per slide; re-check every slide for
  overflow.
- **Lettering case:** sentence case for every on-screen text (see above);
  check every render before assembly.
- Safe margins ≥ 64 px; no overflow; check each slide image before assembly.
- **Own-repo stock footage** (use first for repo/concept visuals; inventory
  in the own-stock rule): renders `01_hero.png` … `10_staircase_gas_cells.png`
  (1600×900) captioned "Own concept: RL 01 'Rummelsdorf' — artist's rendition
  of an unbuilt concept (project render, not a real vehicle)";
  `RummelsdorfRL01_flight.mp4` (12 s, 960×540, 24 fps) and `_promo.mp4`
  (5 s, 854×480) as muted full-screen B-roll (trim/loop/pad-freeze, audio
  dropped, upscaled to 1080p; accept softness or prefer a sharp still),
  captioned "Own concept footage: RL 01 Blender animation — unbuilt concept,
  not flight footage"; secondary `OpenAirshipConceptA/renders/*.png` and the
  historical `LZ127GrafZeppelin/renders/*.png`.
- `game/` screenshots only if captured this run (build outputs exist), full
  screen, labelled "reduced-order game model, not CFD".
- **Harvested research assets (`research/assets.jsonl`):** before scripting,
  map each selected item to an `asset_id` in `scenes.json` (`visual` may be a
  downloaded asset shown full screen, a full-screen video, a slideshow, a
  recreated chart or a generated slide; record placed files, framing/pan and
  on-screen credit in `media_files`/`media_credit`). Honour
  `rights_status`/`license`: `cleared-to-commit` = use + credit; PDF-still
  exception = cropped still with `access_basis`/page/figure in
  `sources.json`; `link-only`/`local-only` = local episode embed with
  on-screen credit only (never commit/publish), or link/recreate for any
  published version. Copy the asset `caption` and `credit` into the episode
  `sources.json` entry; never invent captions for images you did not open.
- **PDF pages as stills, when appropriate:** for a paper/report accessed this
  run, you may show a cropped rendering of the relevant page region. Prefer
  figures, tables, diagrams and result graphs over dense text pages; extract
  embedded images with `pdfimages`, or render tight crops with
  `pdftoppm -r 300 -png -f <page> -l <page>` / PyMuPDF (`fitz`). Never shrink
  a full A4 page to an unreadable thumbnail: crop to the figure/table (keep
  axis labels, caption, credit), show full screen (pan top-to-bottom if taller
  than 16:9), and paraphrase the surrounding text yourself. Text-page stills
  only for a short excerpt needed for a specific claim — not a reproduction
  of the article. Footer: short citation + page/figure/table number, matching
  the `sources.json` entry (`pages_used`, `figures_used`, `access_basis`).
  If the license/access basis is unclear, do not copy the figure: recreate it
  from the underlying facts in Matplotlib/Pillow, or drop the visual. Keep
  downloaded PDFs and stills as uncommitted intermediates unless a human
  approves committing them.
- **Published-abstract screenshots:** when only the abstract is publicly
  readable (publisher DOI page), capture a legible title+abstract crop and
  treat it like a PDF text still: full screen, Ken Burns pan/zoom across the
  crop for the scene duration (cover-scaled; vertical pans for tall crops;
  gentle zoom ≤ ~1.15×), footer with short citation + DOI, matching the
  `sources.json` entry (`capture_url`, `access_basis`). Never include
  cookie/consent overlays, navigation chrome or paywall UI.
- **History segment styling:** typewriter/archival-card treatment in the same
  Courier bold face (e.g. stamp-like header "This week in airship history —
  <day month year>", sentence case), with a full-screen archival image/
  render/PDF still where rights permit, otherwise a clean text card. Always
  show the full historical date and source footer.
- **Full-screen layouts (default for external/history items):** every placed
  image/video fills the whole frame edge-to-edge; no text column beside the
  media, no inset panel, no letterbox/pillarbox, no slide background showing
  around it. Title + credit go in a compact semi-opaque overlay bar at the
  top or bottom; bullets only for unspoken content (caveats, disclaimers,
  status/labels such as "Schematic — recreated") — if the narration speaks a
  point's gist, no bullet for it appears (shorten remaining text to fit the
  overlay, never shrink the image for text). Keep the usual source/date
  footer in the overlay. Place the overlay where it hides the least important
  part of the image; verify in the rendered frames that figure labels/axes and
  the credit (≥ 24 px, credit + short source/DOI/URL, on the media it credits)
  stay legible.
  **Clean window (mandatory):** every full-screen image (each slideshow half)
  is shown 3–7 s (default 5) with no overlay before the overlay fades in
  (fade the overlay's alpha channel; never the plain `fade` filter, which
  darkens colours). Licence lines sit in the credit overlay and are never
  spoken. Exceptions: the title-background photo's credit strip from frame
  one, and the persistent progress bar (navigation chrome, not overlay
  text).
  **Aspect-ratio pan (mandatory for stills):** a still that is not exactly
  16:9 is cover-scaled with one dimension at 100 % and panned across the
  excess for the full scene duration: wider than 16:9 → height 1080, pan
  left-to-right; taller → width 1920, pan top-to-bottom; exactly 16:9 → fill
  statically (a very slow covering zoom is allowed). Never stretch to
  1920×1080, never fit with bars. Variants: (a) *slideshow* — two strong
  figures, each full screen in turn, crossfade at the narration midpoint (two
  slide frames, one scene, each with its own credit overlay); (b) *full-screen
  video* — muted trimmed clip scaled/cropped (centre crop, aspect preserved)
  to cover the frame, overlay text unchanged, on-screen label with the clip's
  true date/credit; (c) title slide may use a full-bleed darkened news photo.
  Recreated schematics/charts are the fallback only and keep their
  "Schematic — recreated" label (sentence case). Check every placed image at
  full-screen size, including first/middle/last pan frames, for legibility;
  a figure whose axis labels vanish must be cropped to the relevant
  sub-figure or replaced.
- **Motion:** the aspect-ratio pan for stills (left-to-right wide,
  top-to-bottom tall), a static hold for exact-16:9 stills, and 0.4 s
  crossfades between scenes; no fast cuts, no unlicensed stock footage. Never
  use a generic `zoompan` that shrinks a still inside the frame or crops both
  dimensions.

### Script & TTS (Piper, locally installed — do not install anything)

- Narration: short spoken sentences (~130–150 words/minute), one sentence ≈
  one subtitle line. Expand acronyms on first use ("lighter-than-air, LTA";
  "multidisciplinary design optimization, MDAO"). Write numbers/units as they
  should be spoken; keep LaTeX, symbols (ρ, ³, ≤), URLs and markdown out of
  the narration. German dates are spelled out as words for TTS, never dotted
  ordinals (e.g. "am siebten Dezember zweitausendsechsundzwanzig"; week/year
  in the intro keep the template digits).
- License names are never spoken; they appear silently in the credit overlay.
- No spoken disclaimers, positive statements only (see Mandatory wording):
  narration says what something is, never what it is not; every
  exclusion/limitation moves to the screen. This also keeps the episode at
  target length, so write tight from the start.
- Prose only, no bullet points in speech (see Mandatory wording): continuous
  prose paragraphs; on-screen bullets only for unspoken caveats/labels and
  never read aloud; no "firstly/secondly" enumerations; a bullet whose gist
  is spoken is deleted from the screen.
- Never meta-describe the visuals (see Mandatory wording): no "... is shown
  on screen", "as shown", "as you can see", "in this image/slide", "pictured
  here", "here we see", "the following slide/graphic", "see below/above"
  (German equivalents likewise) in narration or subtitles.
- Sources are never spoken: URLs, DOIs, publisher names as citations, access
  dates and licence names stay out of narration; they live in footers/
  credits, the silent Sources segment and `sources.json` (facts and story
  dates in narration are fine).
- **500 ms pause after each item (mandatory):** generated with
  `--sentence-silence 0.5` between sentences and, in Assembly, 500 ms of
  trailing silence per scene wav (Piper does not guarantee a trailing pause
  after a scene's last sentence). Never trim it when deriving durations or
  concatenating; subtitle timings include it.
- `LANGUAGE=en` → `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`;
  `LANGUAGE=de` → `~/models/de_DE-thorsten-high.onnx` (fallback
  `~/models/de_DE-thorsten_emotional-medium.onnx`).
- **The voice model introduces itself FIRST, in one sentence:** the very
  first spoken sentence (scene 1, sentence 1, before any topic or date
  range) introduces the narrator by its Piper display name and welcomes
  viewers to this week/year. Templates (substitute `{{VOICE_DISPLAY_NAME}}`,
  `{{WEEK_NUMBER}}`, `{{YEAR}}`; derive week/year from `{{WEEK}}`, e.g.
  `2026-W50` → week 50, 2026):
  - `en_US-amy-medium` ("Amy Medium") → *"Hello, I am Amy Medium by Piper
    TTS, welcome to OpenAirship Weekly, week {{WEEK_NUMBER}} {{YEAR}}."*
  - `de_DE-thorsten-high` ("Thorsten High") → *"Hallo, ich bin Thorsten
    High von Piper TTS, willkommen zu OpenAirship Weekly, Woche
    {{WEEK_NUMBER}} {{YEAR}}."*
  - fallback `de_DE-thorsten_emotional-medium` ("Thorsten Emotional
    Medium", never "Thorsten High") → the same German sentence with that
    name.
  - Chatterbox multilingual engine (`videos/chatterbox_tts.py`,
    reference-voice cloning, per-sentence generation) names that
    engine/voice instead, e.g. *"Hallo, ich bin die Stimme von Chatterbox
    TTS, willkommen zu OpenAirship Weekly, Woche {{WEEK_NUMBER}}
    {{YEAR}}."* Prefer Chatterbox when Piper mangles the other language's
    words/names in a mixed-language episode.
  One sentence only: no second intro sentence, no raw ISO week string. The
  title scene contains only this sentence (no date-range sentence, no
  agenda). The title slide simultaneously shows the same credit on screen
  (e.g. "Narrated by Amy Medium (Piper TTS) · automatically generated
  research summary"), so the introduction works sound-off. This spoken
  persona is the voice model only; it does not replace the producing agent's
  identity duty (`AGENTS.md` §1/§8). QC: the first `.srt`/ASS subtitle line
  is this exact sentence, including display name and spoken week/year.
- **Farewell last, ending with the hook (mandatory):** the final spoken
  segment is a short farewell over the closing card whose last sentence is
  exactly the hook — "For Science!" / "Für die Wissenschaft!" (ASCII
  fallback only if QC-listen shows the umlaut mishandled; record the form).
  Nothing after it. Templates (substitute week/year as in the intro):
  - en: *"Thank you for watching. That was OpenAirship Weekly, week
    {{WEEK_NUMBER}} {{YEAR}}. We will be back next week with fresh progress
    from the world of airships. For Science!"*
  - de: *"Danke fürs Zuschauen. Das war OpenAirship Weekly, Woche
    {{WEEK_NUMBER}} {{YEAR}}. Wir sind nächste Woche mit neuen Fortschritten
    aus der Luftschiffwelt zurück. Für die Wissenschaft!"*
  The closing card shows the hook (sentence case). The silent Sources segment
  (row 9) plays **before** the farewell with no narration; the farewell
  starts only on the closing card. QC: the last subtitle line is the hook
  sentence, verbatim.
- Verify the model file exists first; if missing, stop and report the exact
  path (installs: `AGENTS.md` §5/§6).
- Per scene (0.5 s = the inter-sentence pause):
  `piper -m <model> -i scene.txt -f scene.wav --length-scale 1.05 --sentence-silence 0.5`
  then pad the scene wav with 0.5 s of trailing silence.
- Derive scene durations with `ffprobe`; derive subtitle timings from
  narration text + wav durations. Whisper (`whisper`/`faster_whisper` are
  installed) is optional QC only: transcribe the final mix and diff against
  the script to catch TTS mistakes.

### Assembly (ffmpeg, locally installed)

- Build scene clips from stills (`-loop 1`, cover-scaled and panned — never
  stretched, never fitted with bars), concatenate (`xfade` or concat filter)
  and mux narration wavs in sync. Check first/middle/last frame of each clip.
  Cover-scale and pan across scene duration `D`:
  - wider than 16:9 (height 100 %):
    `scale=-2:1080,crop=1920:1080:x='(in_w-1920)*t/D':y=0` (left-to-right);
  - taller than 16:9 (width 100 %):
    `scale=1920:-2,crop=1920:1080:x=0:y='(in_h-1080)*t/D'` (top-to-bottom);
  - exactly 16:9: `scale=1920:1080`, static.
  Clip types: *still* (above), *slideshow* (two full-screen stills, crossfade
  at the narration midpoint), *full-screen video* (muted source trimmed to
  the scene length via `trim`/`setpts`, looped or pad-frozen if short,
  `scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080`
  centre crop, original audio dropped; own-stock clips such as
  `RummelsdorfRL01_flight.mp4`/`_promo.mp4` get the same upscaled full-screen
  treatment). Composite text/credit overlays on top (`overlay`/`drawtext`),
  faded in only after the clean window (alpha-channel fade, e.g. extract/
  fade/remerge the alpha plane).
- **Inter-item pause:** pad every scene wav with 500 ms of trailing silence
  (`apad` or an appended silent segment); keep it in scene duration, subtitle
  timings and concatenated audio. Do not trim it.
- Assembly must be reproducible from a script committed with the episode
  (e.g. `videos/generate_weekly_video.py` + `episode.json` including the
  ffmpeg clip/concat/loudnorm/thumb steps), not manual one-off commands;
  record any unscriptable command in the episode `README.md`.
- Music: use the OpenAirship music beds (see "Background music" below) or a
  licensed file under `assets/music/`; duck under the voice
  (`sidechaincompress`) so the narration is never masked.
- Loudness: `loudnorm=I=-14:TP=-1.5:LRA=11` (single-pass, or measure + two-pass);
  record the measured integrated loudness in the report.
- Do **not** burn subtitles into the picture: YouTube takes the `.srt`
  sidecar. The styled `.ass` may be kept as an optional local artifact only.
- Encode: `-c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac
  -b:a 160k -movflags +faststart`, 1920×1080 @ 30 fps.
- Thumbnail: one representative frame at ~25 % of duration; check it is
  sharp, correctly titled and free of placeholder text.

### Background music (OpenAirship music beds)

`videos/music/` ships five 60 s instrumental beds generated with ACE-Step 1.5
(48 kHz stereo FLAC; prompts, seeds and provenance in `videos/music/`):
introduction (atmospheric, slowly building), exposition (calm piano and pads),
investigation (darker drones, restrained tension), emotional (warm strings,
sparse piano) and conclusion (reflective, uplifting). They are the default
background music; never use a track with vocals under narration.

- **One bed per chapter, looped** - not a rotating playlist. Map chapters to
  beds by content. The 2026 year review used: title `s01` -> introduction;
  Jan-Mar `s02-s10` -> exposition; Apr-Oct `s11-s23` -> investigation; the
  industry-heavy Nov-Dec block `s24-s36` -> emotional; numbers/sources/farewell
  `s37-s38` -> conclusion. Chapter boundaries come from the scene timeline
  (`episode.json` + `audio/durations.json`), not from guesses.
- **Mix with the committed script:**
  `python3 videos/mix_music.py --video <episode>.mp4 --out <episode>-music.mp4`
  (`--chapters "s01-s01:01_introduction.flac,..."` to remap, `--mix-wav` to dump
  the mixed audio). Defaults: beds normalised to -24 LUFS with measured static
  gains, sidechain ducking under the narration (threshold 0.045, ratio 5,
  25 ms attack, 500 ms release), a -2.5 dB presence-band dip at 3 kHz, a 45 Hz
  high-pass and a -1 dBFS limiter.
- **Keep the narration dominant.** Verify speech intelligibility objectively:
  the speech-window RMS with and without music must differ by less than
  0.5 dB, and a `faster_whisper` transcription of the final 15 s must contain
  the closing words. If a word is missing, fix the assembly first (see
  Appendix B drift entry) before touching the mix.
- Beds are 60 s: loop them per chapter, fade at chapter joins (0.8 s), and
  fade the music in/out over the episode.
- New beds can be generated on CPU with `~/projects/ACE-Step-1.5/run_beds.sh`
  (~95 min per 60 s bed on this 4-core box); record prompt and seed with the
  file, as in `videos/music/configs/`.

### Output layout (per episode)

```
videos/weekly/{{WEEK}}/
  sources.json     # every external claim: title, publisher, date, url, accessed, why_it_matters,
                   # pages/figures_used, access_basis, asset_ids (from research/assets.jsonl week
                   # filter); history items also type="history", historical_date
  script.md        # full narration, scene by scene
  scenes.json      # per scene: id, title, narration, visual, source_ids, wav, agenda point id,
                   # framing (full-screen; source dimensions + pan direction for panned stills),
                   # media_files/media_credit (placed media + on-screen credit; REPO scene lists
                   # own-stock files, e.g. examples/RummelsdorfRL01/...)
  media/           # local copies of placed news media actually used (uncommitted)
  frames/          # generated slide PNGs (intermediate)
  audio/           # per-scene Piper wavs (intermediate)
  subtitles.srt
  thumbnail.png
  OpenAirship-weekly-{{WEEK}}_{{YEAR}}.mp4
  README.md        # episode notes: date range, language, tools, known limitations
```

`frames/` and `audio/` are bulky and stay uncommitted (commits, approvals,
staging: `AGENTS.md` §2/§3/§6).

### Quality gate — all must pass before reporting success

- [ ] `ffprobe`: one video stream (1920×1080, 30 fps) + one stereo audio stream; duration within target ± 20 %.
- [ ] No "TBD", "Lorem", `{{...}}` or TODO text visible or spoken.
- [ ] **Wording:** no "AI", "AI generated" or "AI-generated" anywhere video-facing; disclosure reads "automatically generated".
- [ ] **Lettering case:** no on-screen lettering in all caps; sentence case throughout (proper names/acronyms excepted).
- [ ] **500 ms pauses:** a measured 500 ms pause follows every item/scene, and subtitle timings include the pauses.
- [ ] **Full-screen media + pan:** every placed image/video fills the frame edge-to-edge (no panel, inset, letterbox, stretch); every non-16:9 still is cover-scaled and panned left-right (wide) or top-bottom (tall) - verified on first/middle/last frames of the final MP4.
- [ ] **Clean window + silent licenses:** every full-screen image (each slideshow half) is overlay-free for 3–7 s before the overlay fades in (frames at ~2 s and ~8 s); no license is mentioned in narration; German narration dates are spoken words without dotted ordinals.
- [ ] **No spoken disclaimers, positive speech only:** the script contains no disclaimers/exclusions (grep negation words such as not/no/never/without/nothing in English episodes); every qualification is on screen instead; duration within `TARGET_MINUTES` ± 20 %.
- [ ] **No spoken bullet points:** spoken text is prose only - no line starts with a bullet/list marker (•, -, *, "1."), no markdown; subtitle lines are prose sentences (hyphens inside words are fine).
- [ ] **No on-screen bullet duplicates spoken gist:** every remaining bullet carries only unspoken content (caveat/disclaimer/label); titles, credits and footers are exempt.
- [ ] **No meta visual narration:** grep narration/subtitles for the banned phrases above (English + German) - zero hits.
- [ ] **Footer centre agenda word:** every content scene's footer centre shows only the current agenda point as exactly one word (`Intro`/`Progress`/`Repository`/`Deepdive`/`Risks`/`History`/`Sources`/`Farewell`), legible, no other agenda labels; verified on first, middle and last segments (word changes at boundaries, constant within a segment); no spoken agenda segment exists.
- [ ] **Bottom-edge progress bar:** every scene carries the segmented bar (one block per agenda point, widths ∝ final durations): completed solid, current advancing, upcoming faint, no text - verified on first, middle and final frames and during clean windows; never collides with footer text.
- [ ] **Silent sources:** the Sources segment has no narration audio (no wav/subtitle cues; full source list + caveats legible on screen), and no narration reads citations (grep the script for `http`, `doi.org`, `10.` DOI prefixes and publisher names used as citations - story facts/dates are fine).
- [ ] **Farewell hook last:** the final spoken segment is the farewell template in the episode language, its last sentence exactly the hook, the last subtitle line that sentence, the closing card shows the hook, nothing spoken after it.
- [ ] Subtitle timings match narration (spot-check first/middle/last scene).
- [ ] Integrated loudness ≈ −14 LUFS (report measured value); no clipping.
- [ ] Every external slide footer citation resolves to a `sources.json` entry opened this run, dated within `DATE_RANGE` (or labelled older).
- [ ] Any PDF still is a legible tight crop (not a shrunken page) with page/figure/table number in the footer and access basis recorded; no unclear-license figure copied instead of recreated.
- [ ] Any abstract screenshot is a legible title+abstract crop (no overlays/paywall UI) with publisher + DOI in the footer, Ken Burns pan/zoom applied, capture URL + access basis recorded, and used only when no image/video/PDF of the item was obtainable.
- [ ] History segment present towards the end (after Risks, before Sources) with a verified full date; a non-anniversary fallback is labelled as such, no date shifted or invented.
- [ ] All slide and subtitle text uses the recorded bold monospace face, is legible at 1080p with no overflow/truncation, and is sentence case.
- [ ] Every embedded harvested asset resolves to a `research/assets.jsonl` entry whose `rights_status` permits that use, with credit on screen; no `link-only`/`local-only` asset was committed or published (local embed with credit permitted).
- [ ] **Media-first:** every external/history item shows ≥ 1 real downloaded full-screen image (target 2 incl. slideshow halves) opened this run, with credit + source in an overlay on the media; one frame per scene extracted from the final MP4 and inspected (legible, credited, no placeholder, media fills the frame). Any text-only external item states its reason on the slide and in the README. Report the count.
- [ ] Any embedded video segment is muted, correctly trimmed, and labelled with its true date/credit; no B-roll presented as footage of an event it does not show.
- [ ] **Voice-model introduction first:** the first spoken sentence is the single template sentence naming the actual voice/TTS model, the first subtitle line is that exact sentence, and the title slide shows the "automatically generated" disclosure.
- [ ] **Own stock in the REPO segment:** ≥ 1 item from `examples/RummelsdorfRL01/` (`*.mp4` preferred, `renders/*.png` stills, full screen) used and truthfully captioned as an artist's rendition.
- [ ] Thumbnail/title/date/week correct; "automatically generated" disclosure shown (never "AI generated").

### Final report

Follow `AGENTS.md` §8. Video-specific additions: the QC numbers above; media-per-item count; own-stock count for the REPO segment; confirmation that the first spoken sentence is the single voice-introduction sentence naming model, week and year; that narration is prose-only (no spoken bullets, no on-screen bullet duplicating spoken gist, no meta visual narration); that every source was shown on screen only (silent Sources, no spoken citations); that the episode ends with the farewell whose last words are the hook; the measured 500 ms inter-item pauses; that no video-facing output uses "AI"/"AI-generated" or all-caps lettering ("automatically generated", sentence case); the number of full-screen images/videos placed and how many stills were panned (wide left-right / tall top-bottom); and video-specific limitations (unavailable segments, TTS pronunciation issues).

---

## Appendix A — Verified tool inventory (2026-12-13)

Check before use (`command -v <tool>`); versions may change.

| Tool | Status | Notes |
|---|---|---|
| ffmpeg / ffprobe 6.1.1 | ✅ | `libx264`, `libx265`, `libvpx-vp9`, `aac`; filters `drawtext`, `subtitles`/`ass`, `xfade`, `zoompan`, `loudnorm`, `sidechaincompress` |
| Piper TTS (`~/.local/bin/piper`) | ✅ | en: `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`; de: `~/models/de_DE-thorsten-high.onnx`, `de_DE-thorsten_emotional-medium.onnx` |
| Python 3.12, Pillow, NumPy, Matplotlib | ✅ | slide/chart generation |
| Whisper / faster-whisper, PyTorch | ✅ | optional transcript QC |
| Poppler (`pdftoppm`, `pdfinfo`, `pdftocairo`, `pdfimages` 24.02), PyMuPDF (`fitz`) | ✅ | render/crop PDF page and figure stills at 200–300 dpi |
| ImageMagick `convert` 6.9, Inkscape | ✅ | diagrams (v6 syntax: `convert`, not `magick`) |
| Blender 4.0.2 | ✅ | optional renders; `.blend/.glb/.stl` git-ignored |
| Fonts | ✅ | Courier 10 Pitch Bold preferred (`fc-match` resolves to Type1 `.pfb`); Pillow-usable: Nimbus Mono PS Bold (OTF), Liberation Mono Bold (TTF); Noto Sans, DejaVu, Ubuntu, Lato present |
| yt-dlp | ⚠️ | system 2024.04.09 too old for current YouTube (SABR/403); current release binary (2026.12.12, run 2026-12-15 from a temp dir, no system install) downloaded operator video fine. Check `--version` and record it (installs: `AGENTS.md` §5/§6) |
| moviepy, manim, opencv, sox, rsvg-convert | ❌ | not installed; the pipeline does not need them |

## Appendix B — Known pitfalls (only those not covered above)

- `airship_research.sh` logs search failures (`web_search unavailable`); its curl fallback returns little. Never treat its log as evidence research happened.
- Episode intermediates under `videos/weekly/` are gitignored as a whole (`.gitignore: videos/weekly/`); stage only paths you created (`AGENTS.md` §3/§6).
- Piper mispronounces symbols and some acronyms: expand units and acronyms in narration, and QC-listen the deep-dive segment.
- **Text-only trap (2026-W50 lesson):** 15 text slides because 4 assets for 8 items were all `link-only` and the builder treated that as "never show". Link-only governs committing/publishing, not the local embed. Harvest per item before scripting; when a publisher bot-walls (ScienceDirect, Polimi repo, Canadian Science Publishing did on 2026-12-15), try publisher CDN figure URLs, Crossref/Unpaywall/OpenAlex/Semantic Scholar OA locations and repository copies before a labelled schematic.
- Old `yt-dlp` builds silently yield only storyboard formats on current YouTube: check `-F` or `--version` before concluding a video is unavailable.
- **Audio/video drift in assembled episodes (2026 year review):** concatenating per-scene clips keeps each clip's AAC encoder priming, so the narration drifts behind the visuals (~65 ms per scene, ~2.6 s after 39 scenes) and the final words fall past the video's end and are cut. Assemble the narration as ONE PCM track from the scene WAVs (`narration-track.wav`) and mux it against the concatenated video; never reuse the clips' audio for the final. Never mix music with `amix=duration=first` + `-shortest` when the music timeline is shorter than the narration - it truncates the tail.
- **Own-footage trap:** the RL 01 clips are Blender animations of an unbuilt concept (sub-1080p) and the renders are 1600×900 stills - never caption them as flight-test footage or as any external vehicle/event; expect softness when a clip fills 1080p, and prefer a render still when sharpness matters.
