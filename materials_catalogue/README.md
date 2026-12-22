# Materials Catalogue — New Atmospheric Airship (Dirigible)

**Subdirectory:** `materials_catalogue`  
**Purpose:** Compile materials useful for airship construction, with material
properties and possible suppliers / pricing information.  
**Scope:** Materials relevant to a dirigible/airship envelope, frame, fins,
gondola, propulsion, energy storage, electronics, and ground support.

> **Data-quality warning.** The values below are typical handbook or
> supplier-data estimates for concept studies. They are **not** design
> allowables. Use MMPDS for metallic allowables, CMH-17 for composites, and
> measured supplier data for films, fabrics, and seams. Costs are
> order-of-magnitude only and vary strongly with grade, volume, certification,
> and region.

---

## 0. Design-concept assumptions

The material choice depends on the structural concept, which is still an open
question in the project:

- **Non-rigid (blimp):** the envelope is the primary structure. It is a flexible
  gas-barrier laminate (fabric + film + coating), reinforced with load tapes and
  catenary curtains. CFRP is **not** used as the envelope skin.
- **Semi-rigid:** a keel or partial frame carries loads; the envelope remains a
  flexible laminate.
- **Rigid:** a CFRP/aluminium frame carries loads, with a fabric outer cover and
  separate gas cells. CFRP is used for the frame, fins, and gondola, not as the
  gas barrier.

The original catalogue listed CFRP as an “outer hull skin.” That is only
plausible for a rigid airship’s structural shell, and even then the gas barrier
is a separate membrane. This revision separates **envelope/gas-barrier
materials** from **structural materials**.

---

## Table of Contents

1. [Envelope and Gas-Barrier Materials](#1-envelope-and-gas-barrier-materials)
2. [Hull Frame, Fins, and Lifting Surfaces](#2-hull-frame-fins-and-lifting-surfaces)
3. [Internal Structure](#3-internal-structure)
4. [Propulsion and Energy Storage](#4-propulsion-and-energy-storage)
5. [Electronics and Controls](#5-electronics-and-controls)
6. [Fasteners and Adhesives](#6-fasteners-and-adhesives)
7. [Summary Tables](#7-summary-tables)
8. [Selection and Compatibility Notes](#8-selection-and-compatibility-notes)
9. [Open Questions](#9-open-questions)

---

## 1. Envelope and Gas-Barrier Materials

The envelope must combine four functions: carry loads, contain the lifting gas,
resist UV/weather, and survive handling and seams. No single material does all
four well; practical envelopes are laminates.

| # | Material | Typical areal density | Key properties | Typical use | Example suppliers |
|---|----------|----------------------|----------------|-------------|-------------------|
| 1.1 | **Polyester (Dacron) fabric** | 100–300 g/m² | High tenacity, good flex fatigue, moderate cost; needs a gas-barrier coating or laminate; UV-sensitive unless coated. | Main envelope fabric for non-rigid and semi-rigid airships. | DuPont, Teijin, Hyosung |
| 1.2 | **Vectran (LCP) fabric** | 100–250 g/m² | Very high strength, low creep, good dimensional stability; expensive; poor UV unless coated. | High-performance envelopes and load paths. | Kuraray |
| 1.3 | **Zylon (PBO) fabric** | 80–200 g/m² | Highest tensile strength of common fibres; degrades under UV and moisture unless well coated; expensive. | Weight-critical, high-stress envelopes. | Toyobo |
| 1.4 | **Nylon 6,6 ripstop** | 40–150 g/m² | High strength and abrasion resistance; absorbs moisture; UV-sensitive; inexpensive. | Balloons, low-altitude envelopes, test articles. | Invista, Hyosung |
| 1.5 | **HDPE film** | 20–100 g/m² | Good chemical resistance, moderate (thickness-dependent) helium barrier, low cost; low stiffness; creep under load. | High-altitude balloon film, bladders, liners. | Dow, ExxonMobil |
| 1.6 | **PET (Mylar) film** | 12–50 g/m² | High strength-to-weight, good barrier when metallized or coated; brittle; poor tear resistance. | Balloon films, laminates, gas barriers. | DuPont Teijin Films, Toray |
| 1.7 | **PVF (Tedlar) film** | 25–50 g/m² | Excellent UV/weather resistance, moderate barrier, weldable; moderate cost. | Outer UV/weather layer of envelope laminates. | DuPont |
| 1.8 | **TPU film** | 50–200 g/m² | Flexible, weldable, good gas barrier, good low-temperature flexibility; moderate strength. | Bladders, coatings, ballonets, seams. | BASF, Covestro, Lubrizol |
| 1.9 | **PVC-coated polyester** | 200–500 g/m² | Inexpensive, easy to weld, moderate strength; heavy; plasticiser migration and UV aging. | Low-altitude, cost-sensitive envelopes. | Generic industrial suppliers |
| 1.10 | **Metallized/coated PET** | 12–50 g/m² | Aluminised or SiOx-coated; reduces radiation and gas permeation; can crack under flex. | High-altitude balloons, thermal/barrier layers. | DuPont Teijin Films, Toray |
| 1.11 | **Load tapes / webbing** | 20–100 g/m | High-strength polyester, Vectran, or aramid; carries concentrated loads; needs compatible sewing/welding. | Envelope load paths, fin attachments, gondola suspension. | Kuraray, DuPont, Teijin |
| 1.12 | **Ballonet film** | 50–200 g/m² | Air-tight, flexible, weldable; must resist repeated flexing. | Internal air bags for altitude/trim control. | BASF, Covestro, generic |

**Key point:** helium is a small atom and permeates polymers. The gas-barrier
layer (metallised PET, PVF, TPU, or a thin inorganic coating) and the seam
quality usually dominate the leakage budget. Measure permeability and seam
strength; do not rely on generic handbook values.

---

## 2. Hull Frame, Fins, and Lifting Surfaces

| # | Material | Density (kg/m³) | Yield / tensile strength | Modulus | Key notes | Example suppliers |
|---|----------|----------------:|-------------------------|---------|-----------|-------------------|
| 2.1 | **CFRP laminate** (carbon/epoxy) | 1,500–1,600 | Laminate tensile ≈ 600–1,500 MPa; fibre tensile ≈ 3,500–6,000 MPa | 70–150 GPa (laminate) | High stiffness-to-weight; anisotropic; needs lightning protection and galvanic isolation from aluminium. | Toray, Hexcel, Solvay, SGL Carbon, Teijin |
| 2.2 | **Aluminium 7075-T6** | 2,810 | Yield ≈ 505 MPa; UTS ≈ 570 MPa | 71 GPa | Very strong, but **poor corrosion resistance** and susceptible to stress-corrosion cracking; use 7075-T73 or 6061-T6 in corrosive areas. | Alcoa, Constellium |
| 2.3 | **Aluminium 6061-T6** | 2,700 | Yield ≈ 276 MPa; UTS ≈ 310 MPa | 69 GPa | Good corrosion resistance and weldability; lower strength than 7075; good general frame alloy. | Alcoa, Constellium |
| 2.4 | **Aluminium 2024-T3** | 2,780 | Yield ≈ 345 MPa; UTS ≈ 483 MPa | 73 GPa | Good fatigue resistance; **poor weldability**; use rivets/bonding; common aircraft skin alloy. | Alcoa, Constellium |
| 2.5 | **Titanium Ti-6Al-4V** | 4,430 | Yield ≈ 830–900 MPa; UTS ≈ 900–1,000 MPa | 114 GPa | Excellent strength-to-weight and corrosion resistance; expensive; poor galvanic compatibility with aluminium and CFRP (isolate). | TIMET, ATI, VSMPO-AVISMA |
| 2.6 | **Steel 4130** | 7,850 | Yield ≈ 435–1,500 MPa depending on heat treatment | 205 GPa | Strong and cheap but heavy; use for fittings, landing gear, and highly loaded joints, not for large airframe structures. | Generic alloy-steel suppliers |
| 2.7 | **Balsa / natural fibre** | 150–400 | Low | Low | Historical reference only; not recommended for a modern airship. | N/A |

**CFRP note:** the often-quoted “3,500–4,000 MPa” is the **fibre** strength, not
the laminate strength. A quasi-isotropic laminate is typically 600–900 MPa
tensile, and a unidirectional laminate can reach about 1,500 MPa. Design to
laminate allowables, not fibre data.

---

## 3. Internal Structure

| # | Material | Key properties | Typical use | Example suppliers |
|---|----------|----------------|-------------|-------------------|
| 3.1 | **Aluminium 6061-T6 / 2024-T3** | See §2; weldable (6061) or fatigue-resistant (2024). | Frame ribs, keel, gondola structure, fittings. | Alcoa, Constellium |
| 3.2 | **CFRP tubes and struts** | High stiffness-to-weight; corrosion-free; brittle failure; needs impact protection. | Frame members, fin spars, gondola trusses. | Toray, Hexcel, Solvay |
| 3.3 | **Titanium fittings** | High strength, corrosion resistant; expensive; isolate galvanically. | High-load joints, fin attachments, landing gear. | TIMET, ATI |
| 3.4 | **Aramid (Kevlar) cord/webbing** | Density ≈ 1,440 kg/m³; tensile ≈ 3,000 MPa; modulus ≈ 70–110 GPa; poor compression and UV resistance. | Tension members, load tapes, suspension lines. | DuPont |
| 3.5 | **Stainless-steel cables** | Corrosion resistant, high strength; heavy; fatigue and abrasion. | Rigging, control cables, emergency systems. | Generic wire-rope suppliers |

---

## 4. Propulsion and Energy Storage

| # | Material / component | Key properties | Notes | Example suppliers |
|---|----------------------|----------------|-------|-------------------|
| 4.1 | **Lithium-ion battery packs** | Cell energy density ≈ 250–350 Wh/kg; pack ≈ 150–250 Wh/kg; cycle life ≈ 1,000–3,000 cycles; thermal-runaway risk. | Good for take-off, gust response, and short endurance; heavy for long endurance. | LG Energy Solution, Samsung SDI, Panasonic, CATL |
| 4.2 | **Lithium-sulfur / solid-state** | Higher theoretical energy density; limited cycle life / maturity. | Emerging; monitor but do not baseline without test data. | Various |
| 4.3 | **PEM fuel cells** | ≈ 0.6–1.0 W/cm²; system efficiency ≈ 50–60 %; requires hydrogen and air management. | Good for long endurance; needs thermal and water management. | Ballard, Plug Power, Toyota, Honda |
| 4.4 | **Hydrogen storage** | Gas density ≈ 0.0899 kg/m³ at STP (0 °C) or 0.085 kg/m³ at ISA 15 °C; liquid ≈ 70.8 kg/m³; LHV ≈ 120 MJ/kg. | Store as compressed gas (350–700 bar) or liquid; boil-off and permeation are major issues. | Air Liquide, Linde, Hexagon Purus, Worthington |
| 4.5 | **Solar cells** | ≈ 150–300 W/m² at altitude depending on cell efficiency and packing. | Thin-film/flexible options; diurnal and latitude dependence. | SunPower, Panasonic, Ascent Solar (examples) |
| 4.6 | **Electric motors** | ≈ 5–10 kW/kg for aerospace-grade machines. | Need redundancy and thermal management. | Siemens, Rolls-Royce, magniX, H3X |
| 4.7 | **Propellers / fans** | Composite blades; variable pitch improves efficiency. | Ducted fans add safety but also drag and mass. | MT-Propeller, Hartzell (examples) |

**Hydrogen-density correction:** the original catalogue said “hydrogen density
~70 kg/m³ at STP.” That is the density of **liquid** hydrogen, not the gas. At
STP the gas is about 0.0899 kg/m³. This distinction matters for tank sizing.

---

## 5. Electronics and Controls

| # | Material / component | Key properties | Notes | Example suppliers |
|---|----------------------|----------------|-------|-------------------|
| 5.1 | **Copper wiring** | Density ≈ 8,960 kg/m³; excellent conductivity; ductile. | Standard conductor; heavier than aluminium. | Aurubis, Prysmian, Nexans |
| 5.2 | **Aluminium wiring** | Density ≈ 2,700 kg/m³; lower conductivity than copper; lighter per unit conductance. | Use where weight matters and space allows larger cross-section. | Prysmian, Nexans |
| 5.3 | **FR-4 / polyimide PCB substrates** | Good dielectric and mechanical properties; flame-retardant (FR-4). | Standard electronics substrate; polyimide for high temperature. | Isola, Rogers |
| 5.4 | **Fibre optics** | Low attenuation **within the fibre**; immune to EMI; lightweight. | Telemetry and data links; not a wireless link. | Corning, Fujikura, Prysmian |
| 5.5 | **MEMS IMU (silicon)** | Gyroscopes and accelerometers; low power, small size; bias drift and vibration sensitivity. | Navigation and control; usually redundant. | STMicroelectronics, Bosch, Infineon, Analog Devices |
| 5.6 | **GNSS receivers** | GPS, GLONASS, Galileo, BeiDou; position/velocity/time. | Use multi-constellation and redundancy; not sufficient alone for attitude. | u-blox, Trimble, Septentrio |
| 5.7 | **Connectors and harness** | EMI shielding, strain relief, environmental sealing. | Often a reliability weak point; specify aerospace-grade parts. | TE Connectivity, Amphenol |

---

## 6. Fasteners and Adhesives

| # | Material | Key properties | Notes | Example suppliers |
|---|----------|----------------|-------|-------------------|
| 6.1 | **Epoxy resin (two-part structural)** | High bond strength to CFRP and metals; low outgassing grades available; service temperature limited. | Primary structural bonding; requires surface preparation and controlled cure. | Hexcel, Toray, Huntsman, 3M, Sika |
| 6.2 | **Polyurethane adhesive** | Flexible, impact-resistant, good for dissimilar materials. | Secondary structure and flexible joints; not a primary load path. | 3M, Sika, Henkel |
| 6.3 | **Hot-melt adhesive / structural tape** | Easy to apply; low creep resistance; temperature limited. | Non-structural and temporary assembly only. | 3M, Henkel |
| 6.4 | **Rivets, bolts, and inserts** | Aluminium, titanium, or stainless; galvanic isolation required. | Primary joints; use interference-fit or lockbolts where appropriate. | Cherry Aerospace, Howmet, LISI Aerospace |
| 6.5 | **Sealants** | Polysulfide, silicone, or polyurethane; gas/water resistant. | Seam sealing and pressure-boundary joints. | 3M, Sika, PPG |

**Adhesive note:** the original catalogue described epoxy as having “good
outgassing.” For a sealed or high-altitude envelope the requirement is **low**
outgassing; specify low-volatile grades and verify with ASTM E595 if the
application requires it.

---

## 7. Summary Tables

### 7.1 Structural materials

| Material | Density (kg/m³) | Yield / UTS (MPa) | Modulus (GPa) | Indicative cost | Primary use |
|----------|----------------:|-------------------|---------------|-----------------|-------------|
| CFRP laminate | 1,500–1,600 | 600–1,500 (laminate) | 70–150 | $50–$300/kg prepreg; $500–$2,000/kg finished part | Frame, fins, gondola, lifting surfaces |
| Aluminium 7075-T6 | 2,810 | 505 / 570 | 71 | $3–$30/kg | High-strength fittings; use T73 or 6061 in corrosive areas |
| Aluminium 6061-T6 | 2,700 | 276 / 310 | 69 | $3–$20/kg | Frame, fittings, welded structure |
| Aluminium 2024-T3 | 2,780 | 345 / 483 | 73 | $5–$30/kg | Fatigue-critical skins and ribs |
| Titanium Ti-6Al-4V | 4,430 | 830–900 / 900–1,000 | 114 | $30–$150/kg | High-load fittings, fin attachments |
| Steel 4130 | 7,850 | 435–1,500 / 560–1,800 | 205 | $2–$10/kg | Fittings, landing gear, highly loaded joints |
| Aramid (Kevlar 49) | 1,440 | 3,000 (fibre) | 70–110 | $30–$100/kg | Tension members, load tapes |
| Epoxy resin | 1,200 | 50–80 | 3–4 | $5–$20/kg | Adhesive and matrix |

### 7.2 Envelope materials

| Material | Areal density | Strength / barrier | UV / thermal | Primary use |
|----------|---------------|--------------------|--------------|-------------|
| Polyester fabric | 100–300 g/m² | High tenacity; needs coating | UV-sensitive; coat or laminate | Main envelope |
| Vectran fabric | 100–250 g/m² | Very high strength, low creep | Poor UV unless coated | High-performance envelope |
| Zylon fabric | 80–200 g/m² | Highest strength | Degrades under UV/moisture | Weight-critical envelope |
| Nylon 6,6 ripstop | 40–150 g/m² | High strength, abrasion-resistant | UV-sensitive; absorbs moisture | Balloons, test articles |
| HDPE film | 20–100 g/m² | Moderate helium barrier | Good chemical resistance; low stiffness | Balloon film, bladders |
| PET (Mylar) film | 12–50 g/m² | Good barrier when metallised | Brittle; moderate temperature | Balloon film, laminates |
| PVF (Tedlar) film | 25–50 g/m² | Moderate barrier; weldable | Excellent UV/weather | Outer layer |
| TPU film | 50–200 g/m² | Good gas barrier; flexible | Good low-temperature flexibility | Bladders, coatings |
| PVC-coated polyester | 200–500 g/m² | Moderate strength; heavy | Plasticiser migration; UV aging | Low-altitude envelope |
| Metallised PET | 12–50 g/m² | Radiation/barrier layer | Can crack under flex | High-altitude balloon |

> **Cost note.** The original cost figures ($8,000–$25,000/kg for CFRP,
> $3,000–$7,000/kg for aluminium, $12,000–$30,000/kg for titanium) were off by
> roughly two to three orders of magnitude. The ranges above are indicative
> material costs, not finished certified aerospace hardware. Always obtain
> quotes.

---

## 8. Selection and Compatibility Notes

### 8.1 Gas compatibility

- **Helium** permeates polymers; the barrier layer and seams dominate leakage.
  Metallised films and thin inorganic coatings reduce permeation, but flex
  cracking must be tested.
- **Hydrogen** also permeates polymers and can embrittle high-strength steels
  and some titanium alloys. Helium is usually the faster permeator because its
  atom is smaller; both require a good barrier, leak testing, and compatible
  materials.
- **Gas purity** matters: water vapour and oxygen in the lifting gas can corrode
  fittings and affect lift.

### 8.2 Environmental durability

- **UV:** use a PVF/Tedlar outer layer or UV-stabilised coating. Unprotected
  Zylon and nylon degrade quickly.
- **Temperature:** low temperatures at altitude make films brittle; test cold
  flexibility. High temperatures during ground exposure can soften coatings and
  increase creep.
- **Moisture:** nylon absorbs water (mass and strength penalty); polyester is
  better; HDPE/PET are low-absorption.
- **Ozone and pollution:** test elastomers and coatings.

### 8.3 Mechanical and structural

- **Creep:** HDPE and nylon creep under sustained load; Vectran has low creep.
- **Tear propagation:** films need ripstop or reinforcement; test damaged
  specimens.
- **Seams:** welded TPU/PVC seams are usually stronger and more gas-tight than
  sewn seams; sewn seams need sealant.
- **Galvanic corrosion:** isolate CFRP from aluminium with glass-fibre or
  insulating layers; use compatible fasteners and sealants.
- **Lightning:** CFRP is conductive but anisotropic; add lightning-protection
  mesh or diverter strips and bond all metallic parts.

### 8.4 Flammability and static

- Hydrogen systems need ventilation, leak detection, grounding, and
  static-dissipative materials.
- Avoid accumulating static charge on the envelope; use dissipative coatings and
  grounding during ground handling.
- Fire suppression must be compatible with the chosen gas and materials.

### 8.5 Certification and data

- Use MMPDS for metallic allowables and CMH-17 for composite allowables.
- Apply environmental knockdowns (temperature, moisture, UV, fatigue).
- For envelope materials, obtain supplier data and run coupon tests for
  permeability, seam strength, tear, UV aging, and cold flexibility.
- Keep traceability: batch, supplier, test report, and acceptance criteria.

---

## 9. Open Questions

- Rigid, semi-rigid, or non-rigid? This determines whether CFRP is a primary
  structure or only a local reinforcement.
- Helium or hydrogen? Helium is the safe baseline; hydrogen needs a safety case.
- Operating altitude band: commercial (1–4 km) or stratospheric (20–30 km)?
- Which envelope laminate and supplier? What are the measured helium leak rate,
  UV life, and seam strength?
- What are the actual quoted costs and lead times for the selected grades?
- Is a pressurised gondola required? If so, add pressure-vessel materials and
  certification.
- What are the fire, lightning, and static-dissipation requirements?
- End-of-life: repairability, recycling, and disposal of the envelope and
  batteries?

---

*Compiled: 2026-12-07*  
*Revised: 2026-12-07 — corrected material properties, densities, cost ranges,
and supplier examples; separated envelope/gas-barrier materials from structural
materials; added compatibility and certification notes.*
