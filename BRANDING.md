# BRANDING.md — OpenAirship visual identity

Style reference for anything carrying the OpenAirship name: the browser game,
weekly videos, thumbnails, slides, the watermark, docs and the offline promo
renders. Values here are taken from the actual code assets, not invented;
when you change a colour or font in code, update this file in the same commit.

Sources: `game/src/styles.css`, `game/src/three/airshipModel.ts`,
`videos/branding/make_watermark.py`, `videos/make_thumbnail.py`,
`videos/generate_weekly_video.py`, `VIDEOGENERATION.md`.

---

## 1. Names

| Where | Use |
|---|---|
| Project, videos, watermark, thumbnails | **OpenAirship** (one word, capital O and A) |
| The browser game | **Open Airship Lab** |
| Sub-brand of a video | **OpenAirship Weekly** / year review special |

Never write "Open Airship" as the project name, or "OpenAirship Lab" mixed in
the other order. Acronyms (LTA, HAA, CFD) keep their form; everything else is
sentence case.

## 2. Logo and watermark

- **Primary mark:** a capital **A inside a capital O** (white, transparent
  background). It is the video watermark.
  - Master: `videos/branding/openairship-watermark-master.png` (1200×1200).
  - YouTube watermark: `videos/branding/openairship-watermark-150.png`
    (150×150, well under YouTube's 1 MB limit).
  - Regenerate with `python3 videos/branding/make_watermark.py`.
- **In-app mark:** the same A-in-O mark, white at 42×42 with a soft cyan
  drop-shadow (`game/public/openairship-mark.png`, `game/src/styles.css`,
  `.brand-mark`). The browser tab icon is the mark on the `--bg` navy
  rounded tile (`game/public/openairship-icon.png`).
- **Rules:** white monochrome only (or one solid colour on a light
  background). Keep clear space of at least the ring width on all sides. Do
  not stretch, add gradients, or place it on a busy area without a dark
  backing. Minimum size 64 px for the watermark.

## 3. Colour

### Core palette (UI, slides, thumbnails)

| Token | Hex | Use |
|---|---|---|
| `--bg` | `#07111f` | Page/backdrop base |
| `--bg-2` | `#0b1a2b` | Secondary background |
| `--panel` | `#0d1f33` | Panels, cards |
| `--panel-2` | `#12273f` | Raised panels |
| `--line` | `#1e3a56` | Borders, dividers |
| `--line-soft` | `#162c44` | Subtle borders |
| `--text` | `#dbe9f5` | Primary text |
| `--muted` | `#7f9ab3` | Secondary text, labels |
| `--accent` | `#4cc9f0` | Cyan brand accent (headlines, focus) |
| `--accent-2` | `#7dd3fc` | Light accent (highlights, values) |

### Semantic colours

| Token | Hex | Meaning |
|---|---|---|
| `--good` | `#4ade80` | Pass, ready, positive margin |
| `--ok` | `#fbbf24` | Warning, caution |
| `--bad` | `#f87171` | Fail, crash, negative margin |

### 3D / hero airship palette

| Element | Hex |
|---|---|
| Hull | `#c9d6e3` |
| Accent (hubs, trim) | `#4cc9f0` |
| Dark structures (gondola, pods) | `#0d1b2a` |
| Glass / windows | `#07131f` |

### Usage rules

- Dark navy backgrounds with cyan accents are the brand. Red, green and
  amber are reserved for meaning, never decoration.
- Thumbnails: white headline, **cyan year/accent**, dark outline. Keep the
  art on one side and the type on the other.
- Do not introduce new hues for a one-off asset; use the palette above.

## 4. Typography

| Surface | Face | Notes |
|---|---|---|
| Game UI | `Inter`, fallback `'Segoe UI', system-ui, -apple-system, sans-serif` | 14 px base |
| Numbers, telemetry, code | `JetBrains Mono`, fallback `'SFMono-Regular', ui-monospace, Menlo, monospace` | Tabular data |
| Video slides and subtitles | **Nimbus Mono PS Bold** (`/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf`) | Pillow-usable Courier 10 Pitch Bold equivalent |
| Thumbnails | **Lato Black** for headlines, **Lato Semibold** for supporting text | `/usr/share/fonts/truetype/lato/` |

Subtitles are delivered as an **`.srt` sidecar for YouTube**, never burned
into the picture. The optional ASS style (for local previews only): Nimbus
Mono PS, 30 px, white `&H00FFFFFF`, black outline 2 px, shadow 1 px,
bottom-centred with 60 px side margins and 115 px bottom margin.

Lettering rules (from `VIDEOGENERATION.md`):

- **Sentence case only** for on-screen text. Proper names and acronyms keep
  their form (RL 01, LZ 127, LTA); phrases are never shouted.
- No "AI" wording in any video-facing output. Write "automatically
  generated" instead.
- Technical numbers carry units; round honestly (no fake precision).

## 5. Voice and wording

- Engineering-honest: say "reduced-order", "preliminary sizing", "concept
  studies", "not validated against flight data" when it applies. Never imply
  certified or CFD-grade capability.
- Attribute external media: "Artist's rendition", "Video: …", "Abstract as
  published: …".
- Credits name the actual tools: e.g. "narration: Lessac High (Piper TTS)",
  "OpenAirship 2026 year review special".

## 6. Video identity

- 1920×1080, 30 fps, H.264 (`-preset medium -crf 20 -pix_fmt yuv420p`),
  AAC 160 kbps stereo, `-movflags +faststart`.
- Narration is the foreground; music beds (see `videos/music/`) are ducked
  under it, never masking speech.
- No burned-in subtitles: ship the `.srt` sidecar (YouTube renders it);
  keep the `.ass` only as an optional local artifact.
- Watermark: bottom-right, small, white, over darker content only.

## 7. Thumbnail template

YouTube thumbnails are 1280×720. The committed generator is
`videos/make_thumbnail.py`:

- Background: a hero render or episode frame, cover-cropped; optional
  `--zoom` around a focus point.
- Left-side dark gradient for legibility.
- Layout (left aligned, x = 64 px):
  - headline (`Lato Black`, 128 px, white, 7 px outline) at y = 120,
  - year (`Lato Black`, 210 px, cyan `#4cc9f0`, 9 px outline) at y = 236,
  - subtitle (`Lato Semibold`, 52 px, white, 4 px outline) at y = 486,
  - cyan bar + `OpenAirship · year review special` at y ≈ 600.
- Example:
  `python3 videos/make_thumbnail.py --background <still>.png --out thumb.png --title AIRSHIPS --year 2026 --subtitle "the year in review" --zoom 1.55 --focus-x 0.52 --focus-y 0.45`

## 8. Do / don't

**Do**

- Use the dark navy + cyan palette and sentence case.
- Keep the A-in-O mark white and unobstructed.
- Label simulations, renditions and heuristics honestly.

**Don't**

- Don't use "AI" wording, all-caps phrases, or clickbait that the episode
  does not deliver.
- Don't recolour or outline the watermark.
- Don't put text over the busiest part of an image or the airship itself.
- Don't use red/green/amber decoratively.
