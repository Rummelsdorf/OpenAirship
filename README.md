# Open Airship — Concept Project

A concept-stage study for a new atmospheric airship (dirigible), from first
principles through a plan for first commercial flight.

**Status:** Planning / concept phase. No vehicle has been built. The documents
below are engineering notes and a project checklist, not a certified design.

---

## Documents

| Document | Purpose |
| --- | --- |
| [`airship-equation.md`](airship-equation.md) | First-order buoyancy and scaling relations, worked example, and the structural/altitude limits that turn the scaling law into an engineering constraint. |
| [`checklist.md`](checklist.md) | Phased design, build, test, and certification checklist with acceptance criteria, risks, and open questions. |
| [`materials_catalogue/README.md`](materials_catalogue/README.md) | Envelope, structural, propulsion, energy, electronics, and adhesive materials with typical properties, example suppliers, and selection notes. |
| [`AGENTS.md`](AGENTS.md) | Collaboration and engineering-conduct guidelines for AI agents working in this repository. |

### Examples

| Example | Purpose |
| --- | --- |
| [`examples/LZ127GrafZeppelin/`](examples/LZ127GrafZeppelin/README.md) | Procedural Blender reconstruction of LZ 127 “Graf Zeppelin” with `.blend`, `.glb`, CFD `.stl`, manifest and preview renders. |

---

## Key assumptions and scope decision

The original mission brief mixed two different vehicle classes: a conventional
commercial airship and a 30 km stratospheric platform. The checklist now records
the conflict and asks for an explicit choice:

- **(A) Conventional commercial airship (baseline):** cruise 1–4 km, design
  payload 500 kg, range 2,000 km, cruise speed 30–40 m/s.
- **(B) Stratospheric demonstrator:** 20–30 km, smaller payload, low speed, long
  endurance, superpressure or venting strategy.

Most tasks in `checklist.md` assume **(A)**. Option **(B)** needs a separate
volume, ballonet/venting, power, and thermal budget.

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
- The 30 km target is not compatible with a conventional single-envelope
  airship; it implies roughly a 65:1 volume expansion from sea level or a
  venting/superpressure strategy.
- No regulatory approval, flight test, or supplier quote has been obtained yet.
- The directory is not currently a Git repository, so no commit history exists.

---

## Suggested next steps

1. Make the scope decision in `checklist.md` §1.1 (A or B).
2. Complete Phase 1: ConOps, mission brief, lift/propulsion concept, geometry,
   materials shortlist, buoyancy calculation, and mass budget.
3. Resolve the open questions in `checklist.md` §9 and
   `materials_catalogue/README.md` §9.
4. Start certification planning early with the chosen national authority.

---

*Last revised: 2026-12-08 — added the LZ 127 Blender example.*
