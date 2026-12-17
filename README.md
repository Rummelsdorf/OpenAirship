# Open Airship — Free and Open Source Airship Tools for Future Airship Development

This repository will contain everything needed in order to design a new atmospheric
airship (dirigible). For motivating new Airship Design, we develop **Open Airship Lab**, a browser-based design game built on
the engineering notes from this repo. The documents below cover first principles through a
plan for first commercial flight; the game turns those notes into a playable
design, test, and rating sandbox.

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
| [`examples/OpenAirshipConceptA/`](examples/OpenAirshipConceptA/README.md) | Parametric Blender artist's rendition of this project's own Scope-(A) concept airship (OA-01), with preview renders, `.glb`, CFD `.stl` and manifest. Concept only — not built, not mass-closed. |

---

## Key assumptions and scope decision

All airships can be modeled using this repository, from the 100 liter toy/indoor drone towards large luxury cruisers with never imagined shapes and abilities.

---

## Important caveats

- All material properties and costs are **typical estimates for concept studies**, not design allowables. Use MMPDS for metals, CMH-17 for composites,
  and measured supplier data for films, fabrics, and seams.
- No regulatory approval, flight test, or supplier quote has been obtained yet.
- The repository is under Git; the game and the engineering notes are versioned
  together.

---

## Suggested next steps

1. Read through the repository, whatever interests you the most.
2. Do your own research that could help manifest better real airships.
3. Find the appropriate files and documents in this repository and improve them with your research. Always correct errors wherever you encounter them.
4. Take credit for every valuable commit.

---


