# Checklist: New Airship Design — From Concept to First Commercial Flight

**Project:** New Atmospheric Airship (dirigible)  
**Status:** Planning phase  
**Start date:** TBD  
**Deliverable:** First commercial flight of the new airship  
**Revision:** 2026-12-07 — plausibility review and technical corrections

---

## 1. Overview

This checklist documents every step required to design, build, and fly a
brand-new atmospheric airship (dirigible) from scratch — from initial concept
through its first commercial flight. It is organized into six phases with
acceptance checkpoints, parallelization notes, risks, and open questions.

**Key goal:** Deliver a fully certified, operational dirigible capable of
carrying payload, reaching its target altitude, and performing safe operations
under a national aviation authority (e.g., FAA or EASA).

### 1.1 Plausibility review (2026-12-07)

The original mission targets were not mutually consistent for a single vehicle.
The main issues, and the corrections applied below, are:

- **30 km altitude + 500 kg payload + 50 m/s cruise + 2,000 km range** describes
  a stratospheric platform, not a conventional commercial airship. At 30 km the
  air density is only about 1.5 % of sea level; aerodynamic control surfaces are
  weak, the envelope would need roughly a 65:1 volume expansion from sea level
  (or must vent gas), and propulsion/thermal management are dominated by the
  thin atmosphere. Commercial cargo and passenger airships normally cruise at
  about 1–4 km.
- **Hot air** cannot provide lift at 30 km. Helium is the baseline; hydrogen is
  possible only with a rigorous safety case (it gives about 8 % more lift but is
  flammable).
- **“Sea trials”** are a ship activity, not an airship activity. The correct
  activities are tethered tests, ground-handling trials, and flight tests.
- **“Rapid decompression”** applies only to a pressurized gondola, not to a
  conventional unpressurized envelope.
- **“L/D ≥ 15”** is ambiguous. For an airship, L/D usually means **fineness
  ratio** (length/diameter), not lift-to-drag. Buoyancy, not aerodynamic lift,
  supports the vehicle. The checklist now states which meaning is intended.
- **“FAA/ICAO”**: ICAO publishes standards but does not issue airworthiness
  certificates. Certification is national (FAA, EASA, etc.).
- **Margins** were quoted as 20 % in some places and 25 % in others. The
  convention now is **20 % minimum, 25 % design target**.
- **“Payload ≤ 500 kg”** is a constraint, not a capability target. It has been
  changed to **payload capability ≥ 500 kg**.

**Scope decision required before T1.1 is closed.** Choose one:

- **(A) Conventional commercial airship (baseline).** Cruise 1–4 km, design
  payload 500 kg, range 2,000 km, cruise speed 30–40 m/s. The tasks below assume
  this case.
- **(B) Stratospheric demonstrator.** 20–30 km, smaller payload, low speed, long
  endurance, superpressure or venting strategy. If (B) is chosen, revise T1.2,
  T1.3, T1.5, T2.2, T3.1, T3.4, and T5.4 before proceeding.

### 1.2 Conventions

- “L/D” means **fineness ratio** (length/diameter) unless explicitly written
  “lift-to-drag.”
- All masses are in kg, altitudes in metres above mean sea level, speeds in m/s,
  and volumes in m³.
- “Certifying authority” means the national regulator that issues the
  certificate (FAA, EASA, etc.), not ICAO.

---

## 2. Phase 1 — Conceptual Design

### Tasks

- [ ] **T1.0 Define concept of operations (ConOps).** Decide whether the vehicle
  is crewed or uncrewed, cargo or passenger, and what the operating base,
  altitude band, weather limits, and ground infrastructure look like.
  - *Acceptance criteria:* ConOps document approved; regulatory category
    identified; crewed/uncrewed and cargo/passenger decisions recorded.
  - *Verification:* Stakeholder review and sign-off.

- [ ] **T1.1 Define mission profile.** Choose design payload, destination,
  range, cruise altitude, maximum altitude, speed, endurance, and operational
  envelope. Draft a “Mission Brief.”
  - *Acceptance criteria (baseline A):* Mission brief completed; payload
    capability ≥ 500 kg; cruise altitude 1,000–4,000 m; maximum altitude
    ≥ 6,000 m (unpressurized) or a defined pressurized-gondola limit; cruise
    speed ≥ 30 m/s; range ≥ 2,000 km; endurance ≥ 20 h (2,000 km at 30 m/s needs
    about 18.5 h, so 20 h provides reserve); wind/gust limits stated. If crewed
    and unpressurized above about 3,800 m, supplemental oxygen is required.
  - *Acceptance criteria (option B):* A separate stratospheric mission case with
    its own volume, ballonet/venting, power, and thermal budget. Do not mix the
    two cases in one mass budget.
  - *Verification:* Review with stakeholder; sign off.

- [ ] **T1.2 Select propulsion and lift concept.** Decide on lift gas (helium
  baseline; hydrogen only with a safety case; hot air only for low-altitude
  demonstrations), primary power (solar + battery + fuel cell), and auxiliary
  propulsion.
  - *Acceptance criteria:* Lift gas selected with a safety case; energy storage
    sized for cruise, reserve, and night/endurance; electric thrusters sized for
    maximum wind and gust; hot air explicitly excluded for high-altitude
    operation.
  - *Verification:* Compare against T1.1; document trade-offs and rejected
    options.

- [ ] **T1.3 Choose hull geometry and shape.** Sketch a semi-ellipsoidal hull
  with fins for stability; define fineness ratio, reference area, and optional
  wing-like lifting surfaces.
  - *Acceptance criteria:* Geometry drawn in CAD; fineness ratio defined (target
    4–6); reference area and volume defined; target volume-based drag
    coefficient $C_d \le 0.05$. If lifting surfaces are used, their lift-to-drag
    ratio must be ≥ 15 **and** their added mass and drag must be included in the
    mass and power budgets.
  - *Verification:* Visual review plus CFD sanity check.

- [ ] **T1.4 Material selection and cost analysis.** Shortlist the envelope
  laminate (e.g. polyester/Vectran/TPU or Tedlar/Mylar laminate), frame material
  (CFRP or aluminium, if a frame is used), ballonet film, and helium supply.
  Estimate cost per kg and per m².
  - *Acceptance criteria:* Supplier quotes obtained; materials compatible with
    the selected gas and UV environment; cost sheet approved.
  - *Verification:* Cost sheet and material compatibility review.

- [ ] **T1.5 Preliminary buoyancy and lift calculations.** Compute the required
  gas volume at cruise altitude using altitude-dependent air density, size the
  ballonets for gas expansion, and include a lift margin.
  - *Acceptance criteria:* Net lift ≥ 1.20 × (structure + systems + payload +
    ballast) at cruise and maximum altitude; 1.25 × as design target at cruise;
    volume and ballonet sizing documented.
  - *Verification:* Spreadsheet shows the margin at sea level, cruise altitude,
    and maximum altitude.

- [ ] **T1.6 Preliminary mass budget.** Build a bottom-up mass budget with
  contingency and a weight-and-balance plan.
  - *Acceptance criteria:* Mass budget includes ≥ 20 % contingency on estimated
    masses; total mass (including contingency) ≤ net lift / 1.20 at maximum
    altitude; every line item has an owner and a basis of estimate; CG range is
    defined.
  - *Verification:* Mass budget review; independent check of the largest items.

**Mass budget template**

| Item | Mass (kg) | Basis / notes |
| --- | ---: | --- |
| Payload | 500 | design payload |
| Envelope | TBD | $\sigma \times A$ |
| Frame / fins / landing gear | TBD | concept-dependent |
| Gondola / payload bay | TBD | |
| Propulsion (thrusters, drives) | TBD | |
| Power / energy storage | TBD | battery + fuel cell + solar |
| Avionics / communications | TBD | |
| Ballast / trim | TBD | |
| Crew / consumables | TBD | if crewed |
| Contingency | TBD | ≥ 20 % of estimated masses |
| **Total** | **TBD** | must be ≤ net lift / 1.20 at maximum altitude |

### Checkpoint: Concept Complete

- [ ] ConOps and mission brief approved.
- [ ] Propulsion and lift concept selected and justified.
- [ ] Hull geometry defined; fineness ratio and drag target set.
- [ ] Materials shortlisted with cost estimates.
- [ ] Mass budget includes ≥ 20 % contingency and closes with the 20 % lift
  margin.
- [ ] Buoyancy margin ≥ 20 % at cruise and maximum altitude.

---

## 3. Phase 2 — Structural and Aerodynamic Analysis

### Tasks

- [ ] **T2.1 Finite element analysis (FEA) of hull and structure.** Model the
  envelope, frame, fins, and gondola; verify stresses under maximum load, gust,
  pressure, and landing cases.
  - *Acceptance criteria:* No stress above the applicable allowable with the
    required factors; no critical buckling; fatigue and damage-tolerance cases
    addressed.
  - *Verification:* Run simulation; independent review of boundary conditions
    and load cases.

- [ ] **T2.2 CFD and wind-tunnel simulation of aerodynamics.** Simulate drag,
  side force, control derivatives, and stability at the operating altitudes and
  wind conditions; validate with a scaled model where possible.
  - *Acceptance criteria:* Volume-based $C_d \le 0.05$ (or justified target);
    control derivatives within limits; positive pitch/yaw/roll stability
    margins; sufficient control authority at cruise altitude.
  - *Verification:* Compare with T1.3 geometry; document mesh and turbulence
    model.

- [ ] **T2.3 Buoyancy and lift verification.** Confirm that net lift exceeds the
  total mass at the maximum intended altitude, with the agreed margin.
  - *Acceptance criteria:* Net lift ≥ 1.20 × total mass at maximum altitude;
    ≥ 1.25 × at cruise as design target; ballast and venting rates adequate.
  - *Verification:* Calculation sheet reviewed independently.

- [ ] **T2.4 Stability and control analysis.** Determine the CG envelope, the
  centre of buoyancy, pitch/roll/yaw stability, and the design of fin and
  vectored-thrust control.
  - *Acceptance criteria:* CG within the allowable range and below the centre of
    buoyancy for pendulum stability; natural damping compatible with the
    autopilot; control surfaces and vectored thrust provide sufficient authority
    in crosswind and gust.
  - *Verification:* Simulation and, later, tethered flight tests.

- [ ] **T2.5 Drag reduction and surface finish specification.** Set a
  volume-based drag target and define surface roughness, seam design, and
  protuberance limits.
  - *Acceptance criteria:* CFD shows the target $C_d$; surface finish specified;
    if lifting surfaces are used, their lift-to-drag ratio is ≥ 15.
  - *Verification:* Review simulation outputs and manufacturing tolerances.

- [ ] **T2.6 Envelope pressure, ballonet, and venting analysis.** Analyse the
  pressure envelope, ballonet volume, pressure-relief valves, emergency venting,
  and ballast system over the full altitude band.
  - *Acceptance criteria:* Safe pressure/altitude envelope defined; venting and
    ballast rates sufficient for the worst-case ascent/descent; no overpressure
    or underpressure case.
  - *Verification:* Analysis review; bench tests of valves and ballonets.

- [ ] **T2.7 Aeroelasticity, gust response, lightning, and EMI.** Check fin
  flutter, gust response, lightning protection, and electromagnetic
  interference.
  - *Acceptance criteria:* No flutter within the flight envelope; gust loads
    within structural allowables; lightning and EMI protection plan approved.
  - *Verification:* Analysis and, where necessary, wind-tunnel or component
    tests.

### Checkpoint: Analysis Complete

- [ ] FEA passes (no critical stress or buckling).
- [ ] CFD meets drag, control, and stability targets.
- [ ] Buoyancy margin ≥ 20 % at maximum altitude.
- [ ] CG and control design approved.
- [ ] Pressure, ballonet, venting, and ballast analysis approved.

---

## 4. Phase 3 — Systems Integration

### Tasks

- [ ] **T3.1 Power system design (electric propulsion, batteries, fuel cells,
  solar).** Size batteries, solar panels, fuel cells, and electric thrusters;
  define the power budget.
  - *Acceptance criteria:* Thrusters sized for cruise and manoeuvring; power
    budget covers propulsion, avionics, thermal management, and payload with
    ≥ 20 % reserve; night/endurance energy defined. Wind-energy recovery is not
    baselined; any proposal must demonstrate a net benefit after its drag
    penalty.
  - *Verification:* Electrical schematics reviewed; sizing verified.

- [ ] **T3.2 Navigation and guidance integration.** IMU, GNSS
  (GPS/GLONASS/Galileo/BeiDou), autopilot software, and flight computer.
  - *Acceptance criteria:* Flight computer meets data-rate and redundancy
    requirements; navigation algorithms validated in simulation; failure modes
    defined.
  - *Verification:* Software architecture documented; tested in simulation.

- [ ] **T3.3 Communication and telemetry.** VHF/UHF radio, beyond-line-of-sight
  satellite link, data downlink, and emergency beacon.
  - *Acceptance criteria:* Link range covers the operational area; data rate
    ≥ 10 kbps for telemetry and payload; emergency beacon independent of the
    main power bus.
  - *Verification:* Signal path tested in simulation and on the ground.

- [ ] **T3.4 Safety systems.** Gas management (pressure relief, emergency
  venting, ballast drop), fire suppression (especially for hydrogen), emergency
  descent/ascent, and abort procedures.
  - *Acceptance criteria:* Emergency procedures documented; FMEA completed;
  fire suppression meets the applicable standard; rapid decompression is
  addressed **only** if a pressurized gondola is used.
  - *Verification:* Review with a safety engineer; bench tests of critical
    valves and ballast release.

- [ ] **T3.5 Ground support and infrastructure.** Define mooring mast, ground
  crew, helium supply, hangar, transport, and weather limits.
  - *Acceptance criteria:* Ground-support plan and equipment list approved;
  mooring and ground-handling loads calculated.
  - *Verification:* Site survey and procedure review.

- [ ] **T3.6 Thermal management.** Analyse gondola/payload thermal control,
  envelope superheat, and battery thermal management.
  - *Acceptance criteria:* Payload and crew stay within temperature limits;
  battery thermal runaway risk mitigated; superheat/aftercooling effects
  quantified.
  - *Verification:* Thermal model review; component tests.

### Checkpoint: Integration Complete

- [ ] Power subsystem integrated and tested.
- [ ] Navigation/guidance software validated.
- [ ] Communications link verified.
- [ ] Safety systems approved.
- [ ] Ground-support plan approved.

---

## 5. Phase 4 — Prototyping and Virtual Testing

### Tasks

- [ ] **T4.1 CAD modelling of hull and lifting surfaces.** Create parametric
  models in Fusion 360/SolidWorks or equivalent.
  - *Acceptance criteria:* Models exported; geometry matches T1.5 buoyancy
    calculations and T2.6 pressure/ballonet volumes.
  - *Verification:* Review model files and mass properties.

- [ ] **T4.2 Simulation of flight dynamics.** Run virtual flights against the
  mission brief and CFD data; verify lift, drag, control, and stability at the
  target altitudes.
  - *Acceptance criteria:* Virtual flight passes all scenario checks; no loss of
    control within the flight envelope; energy budget closes.
  - *Verification:* Run the simulation suite; log results.

- [ ] **T4.3 Supplier qualification and lead-time plan.** Convert the T1.4
  shortlist into qualified suppliers with lead times, prices, and inspection
  requirements.
  - *Acceptance criteria:* Supplier list with lead times and prices; critical
    single-source items identified; incoming-inspection plan defined.
  - *Verification:* Quotes collected; supplier audits scheduled.

- [ ] **T4.4 Scaled wind-tunnel and tethered tests.** Test a scaled model in a
  wind tunnel and perform tethered outdoor tests of the control and mooring
  concept.
  - *Acceptance criteria:* Updated models meet T2 targets; no critical issues;
    tethered tests validate ground handling and control authority.
  - *Verification:* Iteration documented; test data archived.

- [ ] **T4.5 Envelope coupon, leak, UV, and aging tests.** Test seams, film
  permeability, UV degradation, cold-temperature flexibility, and tear
  propagation.
  - *Acceptance criteria:* Coupon properties meet the design allowables;
    helium leak rate within budget; UV/aging tests show acceptable life.
  - *Verification:* Test reports reviewed by materials and structures engineers.

### Checkpoint: Prototype Ready

- [ ] CAD models finalized and reviewed.
- [ ] Simulation passes all scenarios.
- [ ] Suppliers qualified and material sourcing confirmed.
- [ ] Envelope coupon and leak tests pass.

---

## 6. Phase 5 — Build and Flight Testing

### Tasks

- [ ] **T5.1 Ground construction of the hull envelope.** Build the first
  prototype envelope section and install the internal structure and ballonets.
  - *Acceptance criteria:* Envelope assembled; internal structure and ballonets
    installed; seam and leak inspection passed.
  - *Verification:* Physical inspection; fit check; leak test.

- [ ] **T5.2 Subsystem integration tests.** Verify thrusters, battery management,
  fuel cell, navigation software, and communications in integrated form.
  - *Acceptance criteria:* All subsystems pass functional test; interfaces
    verified; failure modes tested.
  - *Verification:* Test logs and interface control documents.

- [ ] **T5.3 Ground, tethered, and low-altitude flight tests.** Verify control
  authority, stability, mooring, and ground handling.
  - *Acceptance criteria:* Low-altitude flight passes; no control failure;
    ground-handling limits validated.
  - *Verification:* Record data; review against simulation.

- [ ] **T5.4 Flight-test campaign.** Expand the envelope from low-altitude
  handling to cruise altitude, endurance, and (if applicable) the stratospheric
  mission case. Validate lift, handling, and emergency procedures.
  - *Acceptance criteria:* Successful low-altitude, cruise, and endurance
    flights; at least one altitude-envelope-expansion flight; emergency
    procedures demonstrated where safe.
  - *Verification:* Flight logs reviewed; safety checks passed.

- [ ] **T5.5 Certification preparation.** Compile airworthiness, flight data,
  safety records, and the certification basis.
  - *Acceptance criteria:* Certification package drafted; certification basis
    agreed with the FAA or EASA (ICAO standards referenced but not certifying);
    special conditions identified; pre-flight checklist ready.
  - *Verification:* Review with the regulatory liaison.

- [ ] **T5.6 Envelope proof, leak, and structural test.** Perform the final
  ground proof test of the flight envelope and gas system.
  - *Acceptance criteria:* No unacceptable leakage or structural damage; pressure
    relief and venting verified; ballast release verified.
  - *Verification:* Test report signed by structures and safety engineers.

### Checkpoint: Tested and Certified

- [ ] Ground, tethered, and flight tests pass.
- [ ] Envelope proof and leak tests pass.
- [ ] Regulatory documents compiled and reviewed.
- [ ] Pre-flight checklist approved.

---

## 7. Phase 6 — First Commercial Flight

### Tasks

- [ ] **T6.1 Launch-site selection and permit acquisition.** Choose an airfield
  with a hangar, mooring mast, helium supply, and clear airspace; obtain the
  required permits. A coastal or ocean site is needed only if the mission
  requires it.
  - *Acceptance criteria:* Site selected; permits obtained; ground-support
    equipment available.
  - *Verification:* Permit copies filed; site survey completed.

- [ ] **T6.2 Crew training and operations manual.** Pilot certification
  (FAA lighter-than-air airship type rating or EASA equivalent), ground-crew
  training, emergency procedures, and maintenance schedule.
  - *Acceptance criteria:* Crew trained and current; operations manual finalized;
    maintenance and inspection schedule approved.
  - *Verification:* Review with crew and regulator.

- [ ] **T6.3 Pre-flight checklist and go/no-go criteria.** Final verification
  before launch.
  - *Acceptance criteria:* Checklist complete; all systems green; weather within
    limits; ballast and gas quantities verified.
  - *Verification:* Dry run of the checklist.

- [ ] **T6.4 First commercial flight.** Execute the flight and record data.
  - *Acceptance criteria:* Flight successful; payload delivered or mission
    completed; no safety events.
  - *Verification:* Post-flight analysis; mission brief met.

- [ ] **T6.5 Post-flight analysis and commercial certification.** Review flight
  performance, update the design, and obtain the commercial licence.
  - *Acceptance criteria:* Commercial certificate issued or pending approval;
    corrective actions identified.
  - *Verification:* Regulatory submission filed; flight data reviewed.

### Checkpoint: First Flight Complete

- [ ] Flight executed and mission completed.
- [ ] Data logged (altitude profile, speed, weather, energy).
- [ ] Post-flight analysis shows performance meets the mission brief.
- [ ] Path to commercial certification identified.

---

## 8. Risks and Mitigations

| # | Risk | Impact | Mitigation |
|---|------|--------|------------|
| R1 | Gas-envelope failure (burst, leak, seam failure) | Catastrophic loss of lift; structural collapse | Use helium for crewed commercial operations; hydrogen only with a rigorous safety case (about 8 % more lift but flammable); compatible materials; leak, UV, and aging tests; pressure relief and emergency venting; redundant load paths. |
| R2 | Insufficient buoyancy margin | Cannot reach altitude or carry payload | 20 % minimum and 25 % design target; test at sea level, cruise, and maximum altitude; ballast and venting plan. |
| R3 | Propulsion failure | Loss of control or forced landing | Redundant electric thrusters and power paths; auxiliary power; ballast drop for emergency ascent; no hydrogen burner. |
| R4 | Regulatory delay | Delayed commercial launch | Early engagement with FAA/EASA; identify the certification basis and special conditions; parallel certification preparation. ICAO is not the certifying authority. |
| R5 | Material cost overruns | Budget overrun | Early supplier quotes; contingency; use CFRP only where the weight saving is justified; qualify multiple suppliers. |
| R6 | Weather and wind variability | Flight safety; ground-handling accidents | Autopilot; real-time weather monitoring; conservative wind/gust/lightning/icing limits; abort thresholds; trained ground crew. |
| R7 | Helium supply, purity, and cost | Operational constraint; reduced lift | Long-term supply contracts; helium recycling; purity specification; leak detection. |
| R8 | Hangar and ground infrastructure | Schedule and cost | Early site selection; hangar sizing; mooring mast; ground-crew training. |
| R9 | Envelope aging and permeability | Loss of lift over time | UV-resistant outer layer; permeability testing; inspection intervals; patch/repair procedures. |
| R10 | Certification uncertainty | Schedule risk | Pre-application meeting with the authority; define special conditions; use recognized design allowables (MMPDS, CMH-17). |
| R11 | Thermal and altitude control | Loss of altitude control; payload overheating | Superheat/aftercooling analysis; ballonet and venting design; ballast budget; thermal management. |
| R12 | Ground-handling accident | Damage or injury | Wind limits; mooring procedures; trained crew; emergency release. |

---

## 9. Open Questions

- Rigid, semi-rigid, or non-rigid (blimp) design? This choice drives the entire
  structural and materials concept.
- Commercial airship (1–4 km) or stratospheric demonstrator (20–30 km)? These
  are different vehicles and should not share one mass budget.
- Crewed or uncrewed? Pressurized gondola or not?
- Helium or hydrogen? Helium is the safe baseline; hydrogen needs a safety case.
- Target payload type and volume, not just mass?
- Certification authority and basis: FAA, EASA, or another national authority?
  What special conditions are expected?
- Ground infrastructure: existing hangar, mooring mast, helium supply?
- Budget ceiling for the prototype and for certification?
- Acceptable weather limits and operational availability?
- Helium supply and recycling strategy?

---

## 10. Parallelization Opportunities

- **Scaled wind-tunnel testing** can run while CAD modelling proceeds.
- **Material sourcing and CFD simulation** are independent.
- **Subsystem integration tests** (power, communications, avionics) can run in
  parallel with envelope construction.
- **Certification planning** should start in Phase 1 and run in parallel with
  design, not after the first flight.

---

## 11. Verification (requirements traceability)

The “TDD-style” idea is useful as a metaphor: define the test before the design
is accepted. In practice, use a requirements traceability matrix (RTM):

- [ ] Every requirement has a unique ID, an owner, and an acceptance criterion.
- [ ] Every acceptance criterion maps to a verification method (analysis, test,
  inspection, or demonstration).
- [ ] A test readiness review is held before each phase gate.
- [ ] Only proceed to the next phase when all acceptance criteria are met or
  formally waived with a documented risk acceptance.

---

## 12. Document history

- **2026-12-07:** Initial checklist created.
- **2026-12-07:** Plausibility review. Corrected the 30 km mission conflict,
  L/D terminology, “sea trials,” “rapid decompression,” FAA/ICAO wording, and
  margin inconsistency; added ConOps, mass budget, envelope pressure/ballonet,
  aeroelasticity, ground support, thermal management, coupon/leak testing, and
  additional risks.

*Next step: make the scope decision in §1.1, then begin Phase 1 with T1.0–T1.6.*
