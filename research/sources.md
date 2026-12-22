# Research Sources — Tested Source List

Status column is honest: **live-tested** means the endpoint returned usable
results on 2026-12-13. **Listed** sources are known watchlist entries whose
current news URL must be confirmed on the first run that needs them — do not
cite a listed source's URL until verified.

Last tested: 2026-12-17 (Tier 1 rows re-tested for the year-review run); the
Tier 2-4 endpoints below were last tested 2026-12-13.

## Tier 1 — Official (companies, agencies, regulators)

| Source | URL | Status |
|---|---|---|
| LTA Research — Updates | https://ltaresearch.com/updates | **Live-tested 2026-12-13.** Dated post list; newest post 2026-12-08 (Pathfinder 1 Castle Airport flight). |
| Hybrid Air Vehicles — News | https://www.hybridairvehicles.com/news | **Live-tested 2026-12-13.** Dated list; newest item 2026-11-19, none in 2026-11-28→12-13 window. |
| Lockheed Martin (Pathfinder / LMH-1) | — | Listed. Confirm current newsroom URL on first use. |
| Zeppelin Luftschifftechnik (NT) | — | Listed. Confirm current news URL on first use. |
| Flying Whales (LCA60T) | https://www.flying-whales.com/actualites/ | **Live-tested 2026-12-17** (year-review run): dated FR news index, paginated; 2026 items Jun–Dec enumerated (pp.1–4), Jan–early-Apr on p.5 not fetched. |
| Sceye (HAPS) | https://www.prnewswire.com/news/sceye/ (press releases via PR Newswire) | **Live-tested 2026-12-17:** ST1 return release 2026-09-09 fetched in full; Ars Technica long-form 2026-10-19 also fetched. |
| Kelluu | — | Listed. Confirm current news URL on first use. |
| NASA | — | Listed. Use site search for airship/LTA items. |
| AFRL / DARPA (HAPS programs) | — | Listed. Use site search. |
| FAA / EASA (LTA & HAPS certification) | — | Listed. Use site search for certification news. |

## Tier 2 — Academic APIs (keyless, tested 2026-12-13)

### OpenAlex — primary academic discovery

- **Use title search (precise):**
  `https://api.openalex.org/works?filter=title.search:airship,from_publication_date:<START>,to_publication_date:<END>,type:article&per-page=25&select=id,doi,title,publication_date`
  Tested 2026-11-28→12-13: exactly 4 hits, 3 topical + 1 history paper.
- **Do NOT use** bare `search=airship` (full-text): same window returned 18
  hits, mostly irrelevant (full text merely mentions airships). If used,
  every hit needs a title/abstract relevance screen before candidacy.
- No API key needed. Keyless requests share a small daily budget per IP and
  return a `notice` field saying so; a free personal key is optional.
- Add `select=` to keep responses small.

### Crossref — DOI verification and second discovery pass

- **Discovery query (tested):**
  `https://api.crossref.org/works?query.bibliographic=airship&filter=from-pub-date:<START>,until-pub-date:<END>&rows=25&sort=published&order=desc&select=title,DOI,published,URL,publisher,type`
  Tested 2026-11-30→12-13: 5 hits, all topical. Note: it *missed* a
  2026-11-30 Aeronautical Journal paper that OpenAlex found — always run
  both APIs and merge.
- **Single-work lookup:** `https://api.crossref.org/works/<DOI>` (no
  `select=` — tested: `select=` on single-work endpoint returned HTTP 400).
- Call sequentially: parallel burst calls returned HTTP 429 once.
- Date precision varies: some Elsevier items give month only
  (`2026-12`). Flag month-precision dates in the digest; do not invent a day.

### arXiv API — preprints (supplement, not peer-reviewed)

- `http://export.arxiv.org/api/query?search_query=all:%22airship%22&sortBy=submittedDate&sortOrder=descending&max_results=10`
  Tested 2026-12-13: newest submissions 2026-12-04 and 2026-12-02.
- Also try `all:%22stratospheric+airship%22+OR+all:%22lighter-than-air%22`.
- Evidence strength is always "preprint" unless the record shows a journal ref.

## Tier 3 — Trade press

| Source | URL | Status |
|---|---|---|
| SpaceNews RSS | https://spacenews.com/feed/ | **Live-tested 2026-12-13.** Feed works; scanned items 2026-12-01→12-12 contained no airship/HAPS items. Expect frequent zero-yield weeks; scan titles only. |
| Aviation Week | — | Listed, untested. Likely paywalled; test on first need. |
| FlightGlobal | — | Listed, untested. Test on first need. |
| IEEE Spectrum | — | Listed, untested. Test on first need. |

## Tier 4 — General websearch (fallback only)

Tested 2026-12-13 with the configured Bing+Mojeek `websearch` tool:
company/quoted queries returned mostly unrelated German-locale results
(e.g. Audacity downloads, hybrid-car buying advice), and undated snippets
surfaced an old May 2025 article as if current.

Rules for Tier 4 (from that evidence):

1. Tier-4-only items are capped at relevance **3** unless corroborated by a
   Tier 1/2 source.
2. **Always fetch the page** to verify its actual date before keeping an
   item. Snippet dates are not trusted.
3. Prefer direct fetches of Tier-1 news pages (above) over websearch — they
   are dated, primary, and in the trial produced the week's best item.
