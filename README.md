# Open Airship — Freee Open Source Airship Tools for Future Airship Development

This repository will contain everything needed in order to desgin a new atmospheric
airship (dirigible). For motivating new Airship Design, we develop **Open Airship Lab**, a browser-based design game built on
the engineering notes from this repo. The documents below cover first principles through a
plan for first commercial flight; the game turns those notes into a playable
design, test, and rating sandbox.

**Status:** Planning / concept phase. No vehicle has been built. The engineering
documents are notes and a project checklist, not a certified design. The game is a
reduced-order simulation, not CFD or a certification tool.

---

## Playable design game: Open Airship Lab

[`game/`](game/) is a browser-based airship design sandbox built on the same
engineering notes. Design an envelope, choose materials and propulsion, test the
result in a wind tunnel with reduced-order physics, fly contracts, and compare
your design with historical airships. It runs locally with no backend; saves use
the browser's local storage.

```bash
cd game
npm install
npm run dev      # local dev server
npm test         # physics and scoring tests
npm run build    # production build in game/dist
```

The game is a reduced-order model, not CFD or a structural certification tool.
Historical specifications are rounded public figures with sources listed in the
Compare screen and in [`game/src/data.ts`](game/src/data.ts). See
[`game/README.md`](game/README.md) for controls, scoring, and model limits.

> **Agents:** read [`game/GAME.md`](game/GAME.md) before changing the game — it
> defines how to work here and the step-by-step roadmap to a preliminary-design
> engineering dashboard.

---

## Documents

| Document | Purpose |
| --- | --- |
| [`airship-equation.md`](airship-equation.md) | First-order buoyancy and scaling relations, worked example, and the structural/altitude limits that turn the scaling law into an engineering constraint. |
| [`checklist.md`](checklist.md) | Phased design, build, test, and certification checklist with acceptance criteria, risks, and open questions. |
| [`materials_catalogue/README.md`](materials_catalogue/README.md) | Envelope, structural, propulsion, energy, electronics, and adhesive materials with typical properties, example suppliers, and selection notes. |
| [`game/GAME.md`](game/GAME.md) | Agent instructions and phased roadmap for growing Open Airship Lab (`game/`) step by step into a preliminary-design engineering dashboard. |
| [`AGENTS.md`](AGENTS.md) | Collaboration and engineering-conduct guidelines for AI agents working in this repository. |

### Examples

| Example | Purpose |
| --- | --- |
| [`examples/LZ127GrafZeppelin/`](examples/LZ127GrafZeppelin/README.md) | Procedural Blender reconstruction of LZ 127 “Graf Zeppelin” with `.blend`, `.glb`, CFD `.stl`, manifest and preview renders. |
| [`examples/OpenAirshipConceptA/`](examples/OpenAirshipConceptA/README.md) | Parametric Blender artist's rendition of this project's own Scope-(A) concept airship (OA-01), with preview renders, `.glb`, CFD `.stl` and manifest. Concept only — not built, not mass-closed. |

---

## Key assumptions and scope decision

All airships will be hybrid airships, using Helium, Hydrogen and hot air techniques
for buoyancy. Hydrogen will also be used as fuel gas for internal combustion engines
(propellers or jet turbines), with a redundant solar-electric propulsion system.

The curated facts and formulas in this repo will be applicable to every scope: from
the indoors flying toys to actual gigantic luxury cruis liners.

Other baseline assumptions:

- **Lift gas:** helium is the safe baseline. Hydrogen gives about 8 % more lift
  but requires a rigorous safety case.
- **Lift margin:** 20 % minimum, 25 % design target.
- **Primary lift:** buoyancy, not aerodynamic lift. Wing-like surfaces are
  optional and must justify their added mass and drag.
- **“L/D”:** fineness ratio (length/diameter) unless explicitly called
  lift-to-drag.
- **Certification:** national authority (FAA, EASA, etc.). ICAO publishes
  standards but does not issue airworthiness certificates.

---

## Important caveats

- All material properties and costs are **typical estimates for concept
  studies**, not design allowables. Use MMPDS for metals, CMH-17 for composites,
  and measured supplier data for films, fabrics, and seams.
- No regulatory approval, flight test, or supplier quote has been obtained yet.
- The repository is under Git; the game and the engineering notes are versioned
  together.

---

## Suggested next steps

1. Make the scope decision in `checklist.md` §1.1 (A or B).
2. Complete Phase 1: ConOps, mission brief, lift/propulsion concept, geometry,
   materials shortlist, buoyancy calculation, and mass budget.
3. Resolve the open questions in `checklist.md` §9 and
   `materials_catalogue/README.md` §9.
4. Start certification planning early with the chosen national authority.

---

*Last revised: 2026-12-09 — added the Open Airship Lab browser game.*
