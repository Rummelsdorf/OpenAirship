# OpenAirship Research TODO
# Regular routine for airship design progress tracking

## Project: Rummelsdorf/OpenAirship
## Last reviewed: 2026-12-

### Phase 1 — Immediate (within current project)
- [ ] Add hybrid lift option to scope decision (checklist.md §1.1)
- [ ] Update material specifications with modern composites (carbon fiber/titanium vs. aluminum)
- [ ] Document electric propulsion requirements (fly-by-wire, distributed motors)

### Phase 2 — Short-term (before Phase 1 completion)
- [ ] Re-evaluate hydrogen vs. helium with modern safety cases (PEM fuel cells, 8% lift gain)
- [ ] Add CFD analysis step to design workflow (multi-lobed CFD, k-epsilon model, SIMPLE algorithm)
- [ ] Document certification milestones (FAA/EASA path, airworthiness criteria)

### Phase 3 — Medium-term (before build)
- [ ] Finalize hybrid lift proportion (buoyancy:aerodynamic ratio target)
- [ ] Select specific material suppliers and grades (MMPDS, CMH-17 references)
- [ ] Specify electric motor count and power distribution (12-motor Pathfinder 1 model)
- [ ] Define regulatory pathway and airworthiness criteria

### Phase 4 — Long-term (Option B: stratospheric/HAPS)
- [ ] Integrate solar-electric power system sizing (graphene-optimized panels)
- [ ] Add auto-navigation waypoint planning (wind-condition-aware routing)
- [ ] Research HAPS-scale payload and longevity targets (250kg target, 25-50x capability)

### Key References (update track)
1. "Research and advancements in hybrid airships—A review" (ScienceDirect, 2021)
2. "The Tech Is Finally Good Enough for an Airship Revival" (IEEE Spectrum, 2023)
3. "The Dawn of Multi-lobed Hybrid Airships" (Cambridge Core, 2024)
4. LTA Research Pathfinder 1 development (carbon fiber/titanium, electric propulsion)
5. Sceye stratospheric platform trans-Pacific flight (2026)
6. NASA airship feasibility study (Boeing-Vertol/Goodyear collaboration)
7. Kelluu small airship hydrogen fuel-cell approach
8. MMPDS (Metals) and CMH-17 (composites) material standards

### Routine Commands (Hermes)
- **Weekly research digest (manual agent run)** — follow `research/README.md`: produce `research/YYYY-Www.md`, append to `research/seen.jsonl`, human fills `Your notes:`. Sources/endpoints tested in `research/sources.md`. First run: `research/2026-W50.md` (2026-12-13). This supersedes the `web_search` keyword review below.
- `web_search` — weekly keyword review: "airship design progress", "hybrid airship", "lighter-than-air technology"
- `terminal` — bi-weekly Git repo check: `git -C ~/OpenAirship pull` (if repo exists locally)
- `web_extract` — monthly deep-dive: extract key papers (NASA TM, ScienceDirect review, IEEE Spectrum)
- `terminal` — quarterly materials check: update composites/catalogue with new supplier data