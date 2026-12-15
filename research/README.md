# Weekly Airship/Aerospace Research — Runbook

Manual weekly workflow: an agent collects, deduplicates, and **scores**
progress in scientific/engineering aerospace and airship (lighter-than-air)
research, and harvests the articles' **visuals** (photos, diagrams, charts,
tables, video references) into `assets.jsonl` with captions, credits, and
rights status for downstream video generation (`../VIDEOGENERATION.md`);
the human writes the notes (`Your notes:` fields) and decides what
changes in `checklist.md` / `materials_catalogue/`. This supersedes
`airship_research.sh` (marked superseded 2026-12-13; retained for reference).

**Trigger:** human pastes the prompt below, default **Fridays** (change the
day here if you prefer Mondays). There is no cron/timer in v1 by design.
Revisit automating *collection only* after ~4 satisfactory manual runs.

## Copy-paste weekly prompt

```
Run the weekly research digest per research/README.md.
Window: the 7 days ending today (inclusive), plus until the day after the
last digest if that is longer. Read research/seen.jsonl first.
Produce research/YYYY-Www.md (ISO week) and append dispositions to
research/seen.jsonl. Score relevance; leave "Your notes:" blank for me.
Harvest visuals for kept items into research/assets.jsonl per the Visuals
section (link-first; record rights_status; never commit unclear-rights files).
Do not edit checklist.md or materials_catalogue/ — link items to them by tag.
```

## Procedure

1. **Window.** Standard: previous 7 days inclusive of today. If the last
   digest is more than 8 days old, extend back to the day after it and say
   so in the header. Inaugural run (2026-W50) used a labeled baseline window
   (2026-11-28→12-13) to seed the seen-store; normal runs are strict 7-day.
2. **Context load.** Read `../checklist.md` (task IDs T1.x–T6.x),
   `../materials_catalogue/README.md` §9 open questions, and
   `../OpenAirship_TODO.md`. Relevance is scored against these, not in the
   abstract. Tag every item `A` (conventional, 1–4 km, `checklist.md` §1.1),
   `B` (stratospheric/HAPS), or `adjacent`.
3. **Collect, in tier order** (see `sources.md` for endpoints + tested
   behaviour): Tier 1 official news pages → Tier 2 OpenAlex `title.search`
   **and** Crossref bibliographic query (both, always) → arXiv → Tier 3 RSS
   title scan → Tier 4 websearch only for gaps, subject to Tier-4 rules.
4. **Query matrix** (adapt terms per run; keep the themes):
   - A/direct: `"hybrid air vehicle"`, cargo airship flight test,
     Pathfinder/LMH-1/Airlander/Zeppelin NT/Flying Whales milestones.
   - B: `"stratospheric airship"`, HAPS, solar-electric endurance,
     superpressure/ballonet station-keeping, Sceye.
   - Adjacent enabling (only with a direct airship/HAPS application):
     envelope laminate helium permeability/UV aging, aviation PEM fuel
     cells, lightweight solar for stratospheric platforms, LTA
     guidance/flight dynamics/CFD (incl. multi-lobed), helium supply/recycling.
   - Certification/ops: FAA/EASA lighter-than-air or HAPS certification.
   - Academic API filters carry the date window; do not rely on ranking.
5. **Dedup.** Key = DOI (lowercased) if present, else arXiv ID, else
   normalized URL (lowercase host/path, strip `utm_*`/`fbclid` etc.),
   else seed slug. Also compare normalized titles. Match against every
   `key`/`title` in `seen.jsonl` — any disposition (kept, rejected) blocks
   re-reporting. Same story from multiple outlets = one item; keep the
   highest-tier source, list others under "also reported".
6. **Score.** Two independent axes:

   *Relevance to OpenAirship (0–5)*
   - 5: flight test, certification milestone, or peer-reviewed result
     directly on a parameter tracked in `checklist.md`.
   - 4: direct airship/HAPS research or company milestone with usable
     engineering detail.
   - 3: transferable adjacent result (balloon/HAPS tech, LTA control,
     battery/fuel-cell method, design tool) or metadata-only evidence.
   - ≤2: excluded from digest body (recorded in appendix/seen-store).

   *Evidence strength:* primary source | peer-reviewed | preprint |
   press release only | trade press only | title/metadata only.
   Tier-4-only items cap at relevance 3. Items scored ≥4 must be verified
   against full source text/abstract, not a search snippet.
7. **Harvest visuals** (kept items only, max ~4 per item — hero photo, key
   diagram, one result graph/table). See "Visuals" section below. Record
   every harvested asset in `assets.jsonl` **link-first**: an entry with
   caption/credit/rights is mandatory, a downloaded file is optional and
   class-dependent. If the source page/PDF was not opened this run, record
   zero assets for that item and say so — never invent figure numbers,
   captions, or dimensions.
8. **Write digest** `research/YYYY-Www.md` using the template below.
   Target 8–15 kept items; if a week yields more, raise the threshold
   rather than lengthening the digest. Every claim in an item traces to its
   linked source; evidence lines are extractive (abstract/press text),
   never invented "why it matters" prose. Counts must reconcile:
   candidates = kept + duplicates merged + rejected (with reasons).
9. **Record.** Append one `seen.jsonl` line per evaluated candidate
   (kept and rejected) and any new `assets.jsonl` lines *after* the digest
   is written. Then download this week's assets with
   `tools/fetch_assets.py --week <YYYY-Www>` (owner download-all policy;
   writes binaries + log under gitignored `assets-local/<week>/`).
   Present the diff; human fills notes; then commit digest +
   seen-store + asset manifest together with an agent-identified commit
   message (per `../AGENTS.md` §2). Downloaded binaries follow the rights
   classes below — cleared-to-commit files may be committed under
   `assets/<week>/` only with human approval; everything else stays in the
   gitignored `assets-local/` and is never committed.

## seen.jsonl schema

One JSON object per line, append-only:

```json
{"key":"doi:10.1017/aer.2026.10276","title":"...","url":"https://doi.org/...","date":"2026-11-30","first_seen":"2026-12-13","week":"2026-W50","disposition":"kept","relevance":4,"tier":2,"tags":["A","T2.4"]}
```

`disposition`: `kept` | `rejected-low` | `rejected-out-of-window` |
`rejected-duplicate` | `seed`. Seeds (from `OpenAirship_TODO.md` key
references) use `seed:<slug>` keys with `url:null` until a real URL is
verified. If the store grows past ~200 lines and eyeball matching gets
error-prone, add a small dedup helper script (v2).

## Visuals — assets.jsonl schema, rights, and video use

One JSON object per line, append-only, keyed by `asset_id`
(`YYYY-Www-NNN`, sequential within the week). Dedup by normalized
`asset_url`, or `source_key` + `page_figure` for PDF figures.

```json
{"asset_id":"2026-W50-001","week":"2026-W50","source_key":"url:...","source_url":"...","asset_url":"...","local_path":null,"type":"photo","caption":"...","credit":"...","license":"...","rights_status":"link-only","access_basis":"...","page_figure":null,"dimensions":null,"video_use":"...","first_seen":"2026-12-13","status":"link-only"}
```

- `type`: `photo | diagram | chart | graph | table | screenshot | render | video | video-still | map`.
- `caption`/`credit`: copied from the source page/PDF (alt text, figure
  caption, credit line). Never invented. `page_figure`: e.g. `Fig. 3, p.7`,
  or `null` for web images.
- `dimensions`: pixel size **only if measured** (e.g. ImageMagick
  `identify` on a local download); otherwise `null`. Add `sha256` only when
  a file is downloaded locally and hashed (`sha256sum`).
- **Videos:** never download/rip video. Record `type:"video"` with the
  platform URL, duration, relevant timestamps, thumbnail URL, and
  transcript availability in `video_use`; a `video-still` entry may be
  recorded link-first under the same rights rules. (No `yt-dlp` is in the
  verified tool inventory in `../VIDEOGENERATION.md` Appendix A — do not
  assume it exists.)
- **Charts/graphs:** also note in `video_use` whether underlying data are
  available (data table, OA source data) for *recreation*, or whether the
  chart would have to be digitised/estimated (label any recreated chart
  "recreated from <source> Fig. N", values approximate).

### Rights classes (binding — mirrors `../VIDEOGENERATION.md` factual rules)

**Owner policy (2026-12-13): download-all locally.** The repo owner directs
that every harvested asset be downloaded to the gitignored
`research/assets-local/<week>/` for DMCA-compliant personal/research use,
via `tools/fetch_assets.py` (stdlib-only; writes a sha256/dimensions
download log, skips existing files). Downloading does **not** change what
may be committed or published — the table's Commit/Video columns still
govern, and `rights_status` still records the artefact's actual licence.

| `rights_status` | Meaning | Download? | Commit file? | Video use |
|---|---|---|---|---|
| `cleared-to-commit` | Own work, public domain, or CC licence verified on the source (record licence + credit) | Yes → `assets-local/<week>/` (copy to `assets/<week>/` only if committing) | Only with human approval | Use + on-screen credit |
| `pdf-still-exception` | Legitimately accessed paper PDF (OA/author/publisher copy, never paywall bypass); cropped figure/table still per `VIDEOGENERATION.md` | Yes — original file to `assets-local/<week>/`; rendering (`pdftoppm`/`pdfimages`/PyMuPDF, 200–300 dpi tight crop) also local | No — uncommitted intermediate | Still on screen with citation + page/figure + `access_basis` in episode `sources.json`; paraphrase surrounding text |
| `link-only` | Rights unclear or all-rights-reserved (typical press/company photos) | Yes (owner download-all policy) → `assets-local/<week>/` only | **Never** | Do not embed in published video; link, seek permission, or recreate |
| `local-only` | Downloaded locally for inspection but not cleared for commit/publication | Yes → gitignored `assets-local/<week>/` | **Never** | Inspection/planning only; published video needs cleared or recreated equivalent |

Unknown licence ⇒ `link-only`. When in doubt, recreate the chart/diagram
from the underlying facts instead of copying the visual.

## Digest template

```markdown
# Weekly Research Digest — YYYY-Www
- Window: <start> → <end> | Run date: <date> | Run by: <agent/model>
- Candidates evaluated: N | Kept: N | Rejected: N (low: N, out-of-window: N) | Duplicates merged: N
- Sources checked: <list, incl. zero-yield sources>

## Direct airship progress (relevance ≥ 4)
### [<score>] <Title> — <publisher>, <date>
- Link: <url> | Tier: <1-4> | Evidence: <strength>
- Tags: <A|B|adjacent> · checklist <T..> · materials §<..>
- Evidence: <1–2 sentence extractive line from the source>
- Visuals: <asset_ids from assets.jsonl, or "none harvested — <reason>">
- Also reported: <url or —>
- Your notes: _(agent leaves blank)_

## Papers and preprints (relevance 3)
(same item format; tag B items clearly — B scope distribution is tracked
from these tags. Each item appears in exactly one section.)

## Adjacent enabling tech (relevance 3)
(same item format)

## Certification / policy
(same item format, or "None found in window")

## Appendix — rejected this week
| Title | Reason | Disposition in seen-store |
```

## Maintenance

- **Monthly:** any query/feed with zero kept items 3 runs running →
  downgrade to fallback or drop it in `sources.md` (record the change there).
- **Quarterly:** review the Tier-1 watchlist for new entrants/exits; spot-check
  that `assets.jsonl` URLs still resolve (mark dead links `status:"dead"` in a
  new appended note — never edit old lines) and re-check `link-only` assets
  before any video run that wants to use them.
- **After ~4 runs:** review the A/B/adjacent tag distribution as input to
  the scope decision in `checklist.md` §1.1; decide whether to automate
  collection (GitHub Actions cron writing raw candidates, agent still
  scoring) using these same files unchanged.
