# LZ 127 "Graf Zeppelin" — Rigid Airship Modelcard

This directory lists notable **rigid airships** (airships with a rigid framework/carrier frame) and stores known facts for each model under `./examples/<MODELNAME>/Modelcard`.

## LZ 127 Graf Zeppelin

- **Modelname:** LZ-127 Graf Zeppelin (Deutsches Luftschiff Zeppelin 127)
- **Registration:** D-LZ 127
- **Type:** German rigid airship, passenger-carrying hydrogen-filled dirigible — flew from 1928 to 1937.
- **Manufacturer:** Luftschiffbau Zeppelin (DELAG), Friedrichshafen, Lake Constance.
- **Design / Builder:** Ludwig Dürr; built 1926–1928.
- **First flight:** 18 September 1928.
- **Retired:** 18 June 1937.
- **Key dimensions:**
  - Length: 236.6 m (776 ft)
  - Maximum diameter (span): 30.5 m
  - Overall height (with keel/fin): ~33.5 m
  - Gondola length: 30.0 m; width: 6.0 m
  - Propeller diameter: 3.4 m (two-bladed wooden)
  - Engine count: 5 × Maybach VL II, each ~410 kW (550 PS)
- **Gas:**
  - Primary lifting gas: Hydrogen (~68% more gross lift than air; net lift ~71.05 lbs/1,000 cu ft vs air 76.36 lbs).
  - Fuel gas (Blau): ~60% of hydrogen burned.
  - Alternative helium: ~65.82 net lift per 1,000 cu ft (10.54 lbs) — reduces payload by ~88%.
- **Envelope:** Semi-ellipsoidal hull with 17 lifting cells for hydrogen + 12 fuel cells for Blau gas; Vectran/Dacron envelope fabric with gas-barrier coating.
- **Structure:**
  - Frame/structural: Aluminium 6061-T6 / 2024-T3 or CFRP laminate — Alcoa, Constellium; Toray, Hexcel.
  - Fins & lifting surfaces: CFRP tubes/struts, aramid (Kevlar) cord/webbing — Toray, DuPont.
- **Propulsion:** Five Maybach VL II 12-cylinder engines, 410 kW each; two-bladed wooden pusher propellers, 3.4 m diameter.
- **Gondola / Deck:** Length 30 m × width 6 m.
- **Materials (from catalogue):**
  - Envelope fabric: Polyester (Dacron) or Vectran (LCP), high-performance, UV-coated.
  - Frame/structural: Aluminium 6061-T6 / 2024-T3 or CFRP.
  - Propeller: Wooden two-bladed.
  - Paint/flag colors: Schwarz-Weiß-Rot bands on hull.
- **Key specs (from Wikipedia/Airships.net):**
  - Built at Friedrichshafen on Lake Constance.
  - First commercial transatlantic passenger service from 1928.
  - 590 flights, ~1.7 million km total distance.
  - Top speed: 128 km/h (36 m/s); cruising altitude: 200 m.
- **Supplier / material references:** Kuraray, High-performance envelopes; Alcoa, Constellium; Toray, DuPont.

## Geometry Summary
- Hull envelope: smooth body of revolution with 240 profile points and 128 circumference segments; 18 ring-shaped frame seams.
- Fin outline (four fixed + rudder/elevator plates) defined by root radius at u=0.700 etc.
- Gondola lofted from rings, window band, rail sections.
- Engine cars at stations: side pairs at fractions 0.38 and 0.51 of length, centre at 0.70; each car 8 m × 2.0 m × 2.05 m with beveled edges.

## Build / Model
- Procedural Blender reconstruction (`build_lz127.py`) using bpy + bmesh + numpy.
- Files in folder:
  - `lz127_graf_zeppelin.json` — metadata (dimensions, engine stations, etc.)
  - `LZ127_GrafZeppelin.blend`, `.glb`, `.stl`
  - `model_manifest.json`
  - `renders/01_hero.png` … `07_rear_quarter.png`
- Limitations: hull is a smooth body of revolution; internal structure, gas cells and wiring not modelled; colors/markings based on period photos (approximate); not a certified engineering or aerodynamic dataset.

## Sources
- Wikipedia "Airship" — classification of rigid airships, first flown by Count Ferdinand von Zeppelin (1838–1917), built by Luftschiffbau Zeppelin.
- Patent US5110070A — "Rigid airship having ribs and long beams forming a carrier frame".
- Patent US5285986A — "Rigid airship with a carrier frame of ribs and longitudinal beams".
- Patent US9266597B1 — "Aerostructure for rigid body airship".
- Patent US20130277496A1 — "Super-rigid hybrid airship, its structural...".
- Britannica — three main types of airships: nonrigids (blimps), semirigids, and rigids.
- Airships.net "LZ 127 Graf Zeppelin" page.
- LZ127GrafZeppelin/README.md (procedural Blender model).
- LZ127GrafZeppelin/build_lz127.py (build script).
