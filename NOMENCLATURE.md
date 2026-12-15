# Nomenclature — terms, symbols and definitions

> **Source:** `library/Airship_Technology.md` (agent-readable extraction of
> Khoury & Gillett (eds.), *Airship Technology*, Cambridge UP, 1999).
> Section references like `AT §3.4` point into that file. Definitions here are
> paraphrased from it in this repo's notation; they are not quotations.
>
> **How to use:** §1 is the symbol/unit table (engineering "nomenclature").
> §2 is the A–Z term glossary. §3–§5 collect types, materials and
> abbreviations. §6 warns about terms whose meaning differs between the book
> and this repo (or between book chapters) — check it before using a number.
> §7 lists terms that occur in the source extraction without a usable
> definition, and important terms the book does **not** define.
>
> Reliability tags inherited from the source: **[verified]** clear in source,
> **[derived]** computed from verified inputs, **⚠ OCR** garbled in the scan,
> **[dated]** 1999 state of the art. Units are SI unless stated.

---

## 1. Symbols and units

> ⚠ **Symbols are overloaded between chapters.** The same letter means
> different things in Ch.2 (aerostatics), Ch.3 (aerodynamics), Ch.5
> (propulsion), Ch.7 (structures) and Ch.16 (solar). The chapter/section
> column is therefore part of the definition — always read it.

### 1.1 Latin symbols

| Symbol | Meaning | Unit | Source |
|---|---|---:|---|
| `A` | Solar altitude (angle of sun above horizon) — **not** area in Ch.16 formulas | rad / ° | AT §11 |
| `A_p` | Projected (sun-facing) area of hull | m² | AT §11 |
| `A_w` | Wetted (total outer surface) area of hull | m² | AT §11, §4 |
| `A` (design Δp form) | Empirical constant in `Δp = A + B·V_max²` (coefficients design-specific) | varies | AT §2.15 |
| `B` | Buoyancy force, `B = ρa·g·V` | N | AT §3.1 (Ch.2) |
| `B` (coefficient) | Empirical coefficient in `Δp = A + B·V_max²` | varies | AT §2.15 |
| `CdS` | Drag coefficient referenced to wetted surface area, `D = q·CdS·S` | — | AT §4.1 (Ch.3) |
| `CdVol` | Drag coefficient referenced to volume, `D = q·CdVol·V^(2/3)` | — | AT §4.1 (Ch.3) |
| `C_T` | Propeller/propulsor thrust coefficient, `T/(ρn²d⁴)` | — | AT §6.1 (Ch.5) |
| `C_P` | Propeller power coefficient, `P/(ρn²d⁵)` | — | AT §6.1 (Ch.5) |
| `D` | Drag force | N | AT §4.1, §6.3 |
| `D` (in `pD/2`) | Hull diameter | m | AT §8.2 (Ch.7) |
| `D` (solar flux) | Direct solar flux density (Ch.16 notation, `D₀` = 1.353 kW/m² top-of-atmosphere) | W/m² | AT §11 |
| `d` | Propeller diameter; also hull diameter in thickness ratio `d/l` | m | AT §6.1, §4.1 |
| `d/l` | Hull thickness ratio = 1/fineness (`d`=diameter, `l`=length). CdVol min at 0.182, CdS min at 0.217 | — | AT §4.1 (Ch.3) |
| `ds`, `dx` | Arc-length / axial-length increments for integrating envelope surface area (use `ds`, not `dx`) | m | AT §8.3 (Ch.9) |
| `E_p` | Maximum direct solar energy intercepted, `D·A_p` | W / kW in worked example | AT §11 (Ch.16) |
| `E_s` | Scattered solar energy term (sky + ground-reflected) | W / kW | AT §11 |
| `E_t` | Total incident solar power, `E_p + E_s` | W / kW | AT §11 |
| `f` | Sea-level ballonet fraction, `f = 1 − I₀` | — | AT §3.4 (Ch.2) |
| `f·t`, `f_θ·t` | Fabric membrane tension per unit width (thickness `t` idealised); hoop tension `f_θ·t = p·r = pD/2`. **Not** the ballonet fraction | N/m | AT §8.2 (Ch.7) |
| `f_min` | Minimum projected-area ratio, `= 1/n` where `n` = fineness | — | AT §11 (Ch.16) |
| `g` | Gravity (in buoyancy `ρ·g·V`) | m/s² | AT §3 |
| `g` (solar ratio) | Projected-to-wetted area ratio `A_p/A_w` (Ch.16) — **not** gravity there | — | AT §11 |
| `g` (ratio in worked example) | For fineness 3.48, ranges 8.8–30.8% | — | AT §11 |
| `h_ph` | Pressure-height altitude | m | AT §3.4 |
| `I` | Inflation fraction, `V_gas / V_bag,max` | — | AT §3.4 (Ch.2) |
| `I₀` | Sea-level inflation fraction (`I₀ = 1 − f`) | — | AT §3.4 |
| `J` | Propeller advance ratio, `V/(n·d)` (`V` airspeed, `n` rev/s, `d` diameter) | — | AT §6.1 (Ch.5) |
| `k` | Helium purity fraction in `ρ_g = k·0.169 + (1−k)·1.225` | — | AT §3.2 (Ch.8) |
| `k₁`, `k₂`, `k′` | Ellipsoid added-mass factors (axial / transverse / yaw). Table values ⚠ image-lost in scan | — | AT §4.3 (Ch.3) |
| `l` | Hull length | m | AT §4.1 |
| `lt` | Tail moment arm (hull centre to fin centre of lift) | m | AT §4.3 |
| `l/d` | Fineness ratio (length/diameter) | — | AT §4.1 |
| `L` | Net upward force, `L = B − W` (Ch.2 form) | N | AT §3.1 |
| `Lg` | Gross lift, `V(ρa − ρg)` (book term — see §6) | N (or kgf/m³ as unit lift) | AT §3.1 |
| `Ld` | Disposable lift, `Ld = Lg − W₀` (book term — see §6) | N | AT §3.1 |
| `L₀` | Reference/disposable-lift scale in Ch.14 pressurisation example (assumed disposable ≈0.3·L₀) | N | AT §10.1 |
| `m` | Solar air mass, `m = 1/sin A` (valid solar altitude A ≳20°) | — | AT §11 (Ch.16) |
| `m` | Mass (general; also in apparent-mass `mx`) | kg | AT §5 |
| `M` (`p_min`) | Hull bending moment in kink-avoidance pressure `p_min ≈ 2M/(πr³) + T/(πr²)` ⚠ symbols reconstructed | N·m | AT §8.2 (Ch.7) |
| `M` (Munk) | Munk moment, `½ρU²·V·(k₂−k₁)·sin2α` | N·m | AT §4.3 (Ch.3) |
| `M′` | Added (apparent) mass terms (e.g. `mx = m − X_u̇`) | kg | AT §4.3, §5 |
| `M_w` | Wrinkling moment, `≈ ½πpr³` ⚠ OCR-reconstructed | N·m | AT §8.2 (Ch.7) |
| `ṁf` | Fuel mass flow rate, `SFC(P)·P_shaft` | kg/s (or lb/h in sources) | AT §6.3 (Ch.13) |
| `n` | Propeller rotational speed | rev/s | AT §6.1 (Ch.5) |
| `n` (solar) | Fineness ratio in `f_min = 1/n` (Ch.16) — **not** rev/s there | — | AT §11 |
| `n_h`, `n_f` | Empirical hull/fin interference efficiency factors in Jones–DeLaurier method | — | AT §4.3 (Ch.3) |
| `P` | Power (shaft or propulsive depending on context); `P/A=(T/A)(V+vᵢ)` actuator disc | W / kW / hp in sources | AT §6.1, §11 |
| `P_offtake` | Electrical/auxiliary power taken from engines | W / kW | AT §6.3 (Ch.13) |
| `P_shaft` | Shaft power required, `D·V/ηp + P_offtake` | W / kW | AT §6.3 |
| `p` | Pressure (ambient, internal, or differential Δp) | Pa | AT §3.3, §8 |
| `p₀` | Sea-level ISA pressure, 101,325 Pa | Pa | AT §3.3 (Ch.8) |
| `p_min` | Minimum superpressure to avoid envelope kink ⚠ formula OCR-reconstructed | Pa | AT §8.2 (Ch.7) |
| `q` | Dynamic pressure, `½ρU²` | Pa | AT §4.1 (Ch.3) |
| `q₀` | Free-stream dynamic pressure in slender-body crossflow `f = q₀·(dS/dx)·sin2α` | Pa | AT §4.3 |
| `q_flight` | Flight dynamic pressure in repo reconstruction `Δp_nose ~ q_flight` (**ours**, not a book chart) | Pa | AT §8.2 |
| `r` | Hull radius (`p·r`; also `πr³` terms) | m | AT §8.2 (Ch.7) |
| `R` | Specific gas constant of air, 287.053 J/kg·K | J/kg·K | AT §3.3 (Ch.8) |
| `S` | Wetted surface area (`CdS` reference) | m² | AT §4.1 |
| `S_sky`, `S_ground` | Scattered solar flux components (sky diffuse + ground albedo) in `E_s` ⚠ subscripts OCR-partial | W/m² | AT §11 |
| `T` | Thrust (propulsor) | N | AT §6.1 (Ch.5) |
| `T` (in `p_min`) | Axial thrust term in kink pressure ⚠ OCR-reconstructed | N | AT §8.2 (Ch.7) |
| `T₀` | Sea-level ISA temperature, 288.15 K | K | AT §3.3 (Ch.8) |
| `t` | Envelope thickness (idealised in membrane tension `f·t`) | m | AT §8.2 (Ch.7) |
| `U` | Airspeed / flow speed (free-stream) | m/s | AT §4.1, §4.3 |
| `u,v,w` | Velocity perturbations (axial, lateral, vertical) | m/s | AT §5 (Ch.4) |
| `V` | Gas/hull volume (context: lifting-gas volume or envelope volume) | m³ | AT §3 |
| `V_bag,max` | Maximum envelope (bag) volume at `I=1` | m³ | AT §3.4 |
| `V_gas`, `V_n` | Contained gas volume / nominal gas volume in lift equations | m³ | AT §3.4 |
| `V_ground` | Ground speed = TAS − headwind component | m/s (kt in sources) | AT §6.3 (Ch.13) |
| `V_max` | Maximum speed (in design-Δp form `Δp=A+B·V_max²`) | m/s | AT §2.15 |
| `V₂` | Far-wake velocity behind actuator disc, `=2vᵢ` | m/s | AT §6.1 (Ch.5) |
| `vᵢ` | Induced velocity at disc | m/s | AT §6.1 |
| `W` | Total weight (force or mass-equivalent in Ch.2/8 equations) | N / kg | AT §3.1 |
| `W₀` | Empty weight in Ch.2 lift definitions: envelope + attachments, before disposable load. **Not** identical to MEW/BEW (Ch.9) — see §6 | kg / N | AT §3.1, §8.3 |
| `w` | Vertical gust velocity used in quasi-steady unsteady model (`w/U` local incidence) | m/s | AT §4.3 |
| `X_u̇` etc. | Stability derivatives w.r.t. accelerations (virtual-mass derivatives; typically negative) | varies | AT §5 (Ch.4) |
| `X,Y,Z` / `L,M,N` | Force / moment stability derivatives w.r.t. perturbations and controls | varies | AT §5 (Ch.4) |
| `ẋ=Ax+Bu` | Linearised state-space equations of motion (`x` state, `u` control input) | — | AT §5 (Ch.4) |
| `Z_δe, M_δe` | Elevator control derivatives (heave force, pitch moment per elevator angle) | varies | AT §5 (Ch.4) |
| `Y_δr, N_δr` | Rudder control derivatives (side force, yaw moment per rudder angle) | varies | AT §5 (Ch.4) |
| `δe`, `δr` | Elevator / rudder deflection angles. Flap stall ~0.26–0.35 rad in worked example | rad | AT §5 (Ch.4) |

### 1.2 Greek symbols and factors

| Symbol | Meaning | Unit | Source |
|---|---|---:|---|
| `α` | Incidence / angle of attack of hull axis to flow (sin 2α in Munk/crossflow formulas) | rad / ° | AT §4.3 (Ch.3) |
| `Δp` | Differential (super)pressure inside envelope above ambient | Pa (in WG in sources) | AT §2.15, §9.1 |
| `ΔT` | Off-ISA temperature shift (pressure profile unchanged, density rescales ∝1/T) | K / °C | AT §3.3 (Ch.8) |
| `η` | Propeller efficiency, `η = C_T·J / C_P` | — | AT §6.1 (Ch.5) |
| `η_F` | Froude (ideal actuator-disc) efficiency, `2/[1+√(1+2T/(ρAV²))]` | — | AT §6.1 (Ch.5) |
| `η_p` / `η_prop` | Propeller (propulsive) efficiency in power-required `P∝ρCdV³/η_p` | — | AT §6.3, §11 |
| `η_t` | Total solar-to-propulsive efficiency chain `η_pack·η_cell·η_elec·η_drive·η_prop` | — | AT §11 (Ch.16) |
| `η_cell` | Solar cell efficiency (current production-class cells ~20–24% [dated note]; book era 10–16% mono-Si) | — | AT §11 |
| `η_drive`, `η_elec`, `η_pack` | Drive / electrical / packing efficiencies in solar chain (worked Sunship example: chain factors multiply with 15% cells to give `η_t`=7.9%; individual factor order as printed in AT §11) | — | AT §11 |
| `λ`, `L` (scaling) | Linear scale factor in repo `airship-equation.md` scaling law (**repo notation, not book**) | m / — | repo doc, not AT |
| `ρ` | Air density (general) | kg/m³ | AT §3.3 |
| `ρ₀` | Sea-level ISA air density, 1.225 kg/m³ | kg/m³ | AT §3.3 (Ch.8) |
| `ρa` | Ambient air density at altitude/conditions | kg/m³ | AT §3.1–3.3 |
| `ρg` | Lifting-gas density (purity-corrected: `ρ_g = k·0.169+(1−k)·1.225`) | kg/m³ | AT §3.2 (Ch.8) |
| `ρ_He` | Pure helium density at SL, 0.169 kg/m³ | kg/m³ | AT §3.2 (Ch.8) |
| `ρ_n` | Net lift density, `ρa − ρg` | kg/m³ | AT §3.2 |
| `σ` | ISA density ratio (relative density) in scaling lift with altitude | — | AT §3.2 (Ch.8) |
| `σ` (areal) | **Repo** `airship-equation.md` finished envelope areal density — book uses kg/m² allowances (AT §8.3), not symbol σ_areal; do not confuse with ISA σ above | kg/m² | repo doc, not AT |
| `ω`, `ζ`, `T` (modes) | Modal frequency, damping ratio, time constant in Ch.4 worked modes (e.g. pendulum ω≈0.12 rad/s, ζ≈0.65) | rad/s, —, s | AT §5 (Ch.4) ⚠ ζ ±0.02 |

### 1.3 Constants used in the extraction

| Constant | Value | Source |
|---|---:|---|
| ISA sea level | `T₀=288.15 K, p₀=101,325 Pa, ρ₀=1.225 kg/m³`, lapse −0.0065 K/m to 11 km | AT §3.3 (Ch.8) |
| `g₀`, `R` | 9.80665 m/s², 287.053 J/kg·K (ISA exponent `g₀/(R·lapse)=5.256`) | AT §3.3 |
| Pure He / H₂ density (SL) | 0.169 / ~0.085 kg/m³; unit lift 1.056 / 1.140 kgf/m³ | AT §3.2 |
| He purity acceptability | 97.5% with modern films (98% ⇒ ρg=0.190 kg/m³) | AT §3.2, §6.3 |
| Cd conversion (Young) | `CdVol/CdS ≈ 3.88·(l/d)^(1/3)`; ×6.16 @4, ×6.63 @5, ×7.05 @6 | AT §4.1 |
| Solar constant (book) | 1,353 W/m² (modern 1,361 — immaterial) | AT §11 (Ch.16) |
| Air-mass formula | `m = 1/sin A` for solar altitude A ≳20° | AT §11 |

---

## 2. Terms A–Z

Definitions are compressed to one or two lines. "(AT §x)" gives the section of
`library/Airship_Technology.md` where the term is defined/used in context.

### A

- **Actuator disc** — Momentum-theory model of a propulsor as a disc imparting velocity `vᵢ` to the flow; far wake `V₂=2vᵢ`, power to fluid `P/A=(T/A)(V+vᵢ)`. Basis of Froude efficiency and the "low disc loading" rule (AT §6.1, Ch.5).
- **Added mass / apparent mass / virtual mass** — Inertia of the air a body accelerates with itself; force terms ∝(M+M′)·dU/dt. Transverse cylinder ≈ displaced mass per unit length, sphere = ½ displaced mass. For a buoyant vehicle apparent mass ≈ physical mass, so it cannot be omitted from gust/turn response (AT §4.3, §5).
- **Activity factor (propeller)** — Total blade area / disc area ratio, typically 100–150 (AT §6.1, Ch.5).
- **AEW** — Airborne early warning (role used for the Ch.18 design-synthesis trade study: radar frequency vs power/aperture). ⚠ Figure axes OCR-unreliable (AT §12, Ch.18).
- **Air mass (solar)** — Optical path length of sunlight through the atmosphere relative to vertical, `m=1/sin A`; governs clear-sky direct flux (AT §11, Ch.16).
- **Airship** — Fundamentally a balloon (aerostat) with a means of propulsion, ballonet pressure control and fins for (dynamic) stability; the conventional form is a streamline hull of revolution with appendages (AT §1, Ch.1–2). *Repo scope note:* this repo's baseline is a helium hybrid (buoyancy primary) — see `README.md`.
- **Albedo** — Fraction of incident solar radiation reflected by a surface (desert sand 0.4, cloud up to 0.9 in book values) (AT §11, Ch.16).
- **Allen–Perkins (method)** — Viscous slender-body extension adding a crossflow (cylinder-drag) force at `U·sinα`; component of the Jones–DeLaurier estimation method (AT §4.3, Ch.3).
- **Airscoop** — Forward-facing intake collecting ram air to feed ballonets/pressure system (AT §9.1, Ch.10).
- **Appendages** — Fins, gondola/cabin, propulsion units and other excrescences on the bare hull; bare hull is ~50% of total drag on large rigids, the rest is largely appendages (AT §4.2, Ch.3).
- **APU (auxiliary power unit)** — Small engine/generator for base electrical load at constant optimum speed; book notes small-turbine APUs have poor SFC, piston APU/engine-driven generators preferred (AT §6.2, Ch.5/13).
- **Areal density (finished/installed)** — Envelope mass per area including film, fabric, coatings, seams, patches and load tapes. Installed allowance 0.35–0.52 kg/m² rising with volume; service laminates 370–560 g/m² (AT §7.1, §8.3). *Use finished, never bare-film, density.*
- **Aramid fibre** — High-strength/stiff fibre family (Kevlar 29/49). Book verdict: only viable once stress-concentration/tear behaviour is solved — aramids cannot redistribute manufacturing stress concentrations ⇒ catastrophic tear-initiation risk; UV-sensitive (AT §7.2, Ch.6). **[not book-verified for Vectran/UHMWPE]**
- **Aspect ratio (fin)** — Fin span²/area; practical airship fins are low aspect ratio and immersed in the hull wake, hence low efficiency (AT §5, Ch.4).
- **Auxiliaries / power off-take** — Electrical and mechanical loads besides propulsion (ballonet fans, actuators, cabin, sensors). Can exceed propulsion power at loiter; military surveillance studies >65% of total power (AT §6.2, §6.3).

### B

- **Ballonet** — Air-filled bag(s) inside the (non-rigid/semi-rigid) envelope. As the ship climbs, lifting gas expands and ballonet air is discharged; on descent the reverse. Maintains envelope shape/differential pressure and trims CB by fore/aft differential inflation. Usually 2 (fwd/aft) or a centre pannier pair near CG; up to ~40% of envelope volume fully distended [verified typical max] (AT §3.4, §9.1).
- **Ballonet fraction `f`** — Sea-level ballonet volume / envelope volume `=1−I₀`. Sets pressure height: `f_req(h)≈1−ρ(h)/ρ₀` (AT §3.4).
- **Ballast** — Dead/releasable mass carried to hold heaviness or fix balance. Three jobs: (1) offset as-built imbalance, (2) hold required heaviness instead of venting helium, (3) emergency heaviness reduction (jettison). Prefer water for routine jettison, shot only for emergency (AT §9.1, Ch.10).
- **Compensating ballast** — Ballast capacity sized to absorb rain, superheat, fuel burn and payload change; ~15% of gas lift (AT §8.3, Ch.9).
- **Counterweight (nose/tail)** — Fixed ballast for CB/CG prediction error; budget up to 2.5% of gas lift, or provide adjustable gondola/tail position instead (AT §8.3, Ch.9).
- **BEW / BSEW** — Basic empty weight (with/without structure-plus-systems subtotal variants per Ch.9): MEW/MSEW plus standard items incl. unusable fuel and fixed ballast. Definitions per AT §8.3 (Ch.9); exact subtotals OCR-partial — check printed book before mass-close [verify].
- **Boundary-layer control (BLC)** — Suction/blowing/energisation to delay transition/separation. Whole-hull laminar suction: breakeven ≈240 km/h, install mass ≈½ gross lift (Boeing Vertol 1975, [dated] hardware); tail-only energisation: 15–25% power saving at aft-CG/structure cost. Suction-slot claims 20–40% endurance gain are speculative (AT §6.1, §10.1, Ch.5/14).
- **Bow / nose cap** — Reinforced nose structure (typically 10–15% of envelope diameter) carrying mooring loads; nose must be reinforced if internal pressure cannot resist flight aerodynamic pressure (AT §8.2, Ch.7).
- **Breguet equation** — **Not in the book for airships (0 hits).** Range/endurance must be integrated step-by-step (AT §6.3, §13). Do not attribute a Breguet form to this source.
- **Buoyancy `B`** — Archimedean upthrust `ρa·g·V`; net vertical force is `B−W` (AT §3.1, Ch.2). Neutral buoyancy = `B=W`.

### C

- **Carpet plot** — Ch.18 synthesis chart family: design parameters plotted against takeoff gross weight/lift, read at constant performance, weight or cost (AT §12, Ch.18).
- **Catenary curtain** — Internal load-distribution curtain system in rigid/semi-rigid envelopes; allowance 9–14% of hull structure weight (AT §8.3, Ch.9).
- **Centre of buoyancy (CB)** — Centroid of displaced volume; buoyancy acts here. Fore/aft ballonet differential inflation moves CB (trim tool near ground only). Stable pendulum requires CG below CB (AT §3.4, §5, §8.3).
- **Centre of gravity (CG)** — Mass centroid; gondola CG lies roughly below CB, variable masses (fuel, ballast, crew) concentrated in gondola to limit trim change (AT §8.3, Ch.7/9).
- **CODAG** — Combined diesel-and-gas (turbine) propulsion: cruise on diesels, boost on turbine. YEZ-2A lesson: heavier install repaid by fuel burn on long station missions; crossover moves earlier with speed (AT §6.2, Ch.5).
- **Compressed-air storage (buoyancy control)** — Storing compressed air to offset fuel burn/superheat/rain. Book verdict: net-negative — example ≥6 t installed ≈30–40% of disposable lift for bare tubing of 5,356 kg (AT §10.1, Ch.14).
- **Control derivatives** — Partial derivatives of forces/moments w.r.t. perturbations and control deflections (`Z_δe, M_δe, Y_δr, N_δr`…), the core of linearised stability analysis (AT §5, Ch.4).
- **Cross-plot (sizing)** — Hunt's method: plot (a) fuel available vs volume (gas lift − fixed weight at cruise altitude/climate) and (b) fuel required vs volume (drag, ηp, SFC); intersection sizes the ship. Three points suffice for a first estimate (AT §6.3, Ch.13).
- **Crossflow (cylinder) drag** — Viscous side force on a hull section moving sideways (`U·sinα`), the Allen–Perkins correction to inviscid slender-body theory (AT §4.3, Ch.3).
- **Cube law** — Required power ∝ `ρ·Cd·V³/ηp`; solar speed ∝ `P^(1/3)` (doubling power ⇒ +27% speed) (AT §6.2, §11).

### D

- **Dart (hull form)** — Long-tail-boom unconventional shape (Onda HALROP) optimised for high-wind stratospheric station-keeping at the expense of manoeuvrability (AT §10.2, Ch.15).
- **Deltoid / delta planform** — Triangular-planform unconventional hull (AT §10.2, Ch.15 taxonomy).
- **Differential thrust** — Yaw/pitch moments from asymmetric propulsor thrust (paired with thrust vectoring for hover/low-speed control) (AT §5, Ch.4).
- **Disposable lift `Ld`** — Book term: gross lift minus empty weight `W₀`; what remains for crew, fuel, payload, ballast, supplies. Repo mapping in §6 (AT §3.1, Ch.2).
- **Disc loading `T/A`** — Thrust per propeller disc area, `2ρ(V+vᵢ)vᵢ`. Low disc loading (large, slow props) is the efficiency rule for slow airships (AT §6.1, Ch.5).
- **DOC (direct operating cost)** — Flight operating cost excluding ground-handling escalation; dominated by utilisation ahead of flyaway price, crew, maintenance and helium. Escalates rapidly with manual/mobile ground handling (AT §12, Ch.17–18).
- **Drag (form / pressure)** — Drag from pressure distribution/separation; rises with hull thickness and ahead-of-tail separation (AT §4.1, Ch.3).
- **Drag (skin-friction)** — Drag from surface shear; dominant for slender hulls — airships' huge wetted area makes skin friction predominant (AT §4.1, Ch.3).
- **Drag (interference)** — Extra drag at fin–hull, gondola–hull junctions (local velocity rise, thick forebody boundary layer/wake immersion) (AT §4.2, Ch.3).
- **Dynastat** — STOL aeroplane+airship hybrid (transport role): powered lift replaces ballast exchange; smaller for same payload at cost of complexity (AT §10.2, Ch.15). Lift category B/C boundary — see §6.

### E

- **Elevator (`δe`)** — Pitch control surface (or ruddervator pair in X-config, all-same deflection); derivatives `Z_δe, M_δe` (AT §5, Ch.4).
- **Empty weight** — See `W₀`, MEW/MSEW, BEW/BSEW (§6, AT §8.3). Builders' growth pitfall: up to 30% over design empty weight observed (AT §6.3, Ch.13).
- **Envelope** — Outer gas-retaining hull (membrane/laminate in non-rigid; doped cover over frame+gas cells in rigid). "Bag" = maximum envelope volume `V_bag,max` (AT §3.4).
- **Equilibrium altitude** — Altitude at which a free balloon's lift = weight and it (in theory) stays (AT §3.4, Ch.2 figure context).

### F

- **Fin** — Stabilising/control surface at hull tail (cruciform ± or X-config). Provides weathercock/pitch restoring moment against the Munk moment and damping (`Mq`, `Nr` growing with speed); usually sized slightly small for full weathercock stability and corrected with rudder/elevator. Practical fins: low aspect ratio, wake-immersed, size-capped by structure/manoeuvre loads (AT §4.2–4.3, §5).
- **finIndex (repo)** — Game metric Sfin/V^(2/3) (`game/src/physics.ts`). **Repo invention, not a book rule** — no fin-area sizing rule exists in Ch.3–4 (AT §5, §13).
- **Fineness ratio `l/d`** — Hull length/diameter. Repo's "L/D" unless "lift-to-drag" is written (repo convention, `README.md`). Optima: CdVol min at 5.5, CdS min at 4.6, flat minimum (AT §4.1; repo target 4–6).
- **Flap stall** — Control-surface stall at large deflection (~0.26–0.35 rad in worked example); caps usable control power (AT §5, Ch.4).
- **Form drag** — See Drag (form).
- **Free ballooning** — Total-propulsion-failure procedure: preserve envelope pressure, dump ballast/gas to near-neutral, attempt restart, select wind/terrain altitude, drift-land side-on. Game failure mode: TAS→wind drift (AT §9.3, Ch.12).
- **Froude efficiency `η_F`** — Ideal actuator-disc efficiency `2/[1+√(1+2T/(ρAV²))]`; real blade-element efficiency is lower (AT §6.1, Ch.5).
- **Fuel-burn lightening** — As fuel burns, weight falls and a constant-lift ship climbs unless trimmed/reballasted; central endurance constraint over long legs (AT §6.2, §6.3).

### G

- **Gondola / control cabin** — Suspended car/crew cabin below hull; CG of variable masses. Cabin drag by frontal area × local q (as-built Cd,frontal ≈0.18 example). Structure allowance ~10.5–11 kg/m² of cabin cross-section (AT §4.2, §8.3).
- **Gross lift `Lg`** — Book term: `V(ρa−ρg)`, gas contribution only, shape-independent. ⚠ Repo calls `(ρa−ρg)V` "net lift" — see §6 (AT §3.1, Ch.2).
- **Ground handling** — Manhandling/mooring operations at the mast; limit ≈25 kt (12.9 m/s) for modern small/medium ships (crew-limited, not structure-limited). Probabilistic gust design case; response rate ∝M^(−2/3) penalises size (AT §2.16, §9.2).
- **Gust load** — Turbulence-driven structural/control load, dominant in handling and a sizing case in flight (Shenandoah motivation for unsteady theory) (AT §4.3, §9.2).

### H

- **HALROP** — Onda's high-altitude long-endurance dart concept (HALROP-20 model: 20 m, 181 m³; full-scale >200 m, 20 t buoyancy, regenerative fuel cells ≈5 t for night) (AT §10.2, Ch.15).
- **Heaviness / lightness (static)** — Signed deviation from neutral buoyancy in kg (positive = heavy). Normally flown slightly heavy. Maximum takeoff heaviness (single-engine climb, structure, field length) + maximum landing lightness (controllability) = usable fuel budget (AT §6.3, §9.3).
- **Hoop tension** — Circumferential membrane tension `p·r = pD/2` in a pressure vessel/envelope (AT §8.2, Ch.7).
- **HTA (heavier-than-air)** — Aeroplane baseline for SFC/power comparisons (catalogue SFC quoted at ≥80% top power; airships cruise <20% top power) (AT §6.3, Ch.13).
- **Hybrid (lift)** — Partial powered lift supplementing buoyancy. Book categories: A none, B partial (vectored thrust), C total powered lift (§6). **Repo scope:** helium buoyant primary, aero lift optional/justified (`README.md`).

### I

- **Inflation fraction `I`** — `V_gas/V_bag,max`; sea-level value `I₀=1−f`. Below pressure height disposable lift is constant (equal gas/air T); above it, lift falls fast (AT §3.4, Ch.2).
- **Interference factors `n_h, n_f`** — Empirical hull↔fin efficiency multipliers in Jones–DeLaurier method; fins separated by the body give 60% more lift than a joined pair (AT §4.3, Ch.3).
- **ISA (International Standard Atmosphere)** — Reference atmosphere: SL 288.15 K / 101,325 Pa / 1.225 kg/m³, lapse −0.0065 K/m to 11 km; `ρ≈ρ₀(T/T₀)^4.3`, `p≈p₀(T/T₀)^5.3` (book rounded exponents) (AT §3.3, Ch.8).
- **Incidence** — Angle between hull axis and local flow (`α`); turbulence creates local incidence `w/U` in unsteady treatment (AT §4.3).

### J

- **Jones–DeLaurier method (1981)** — Empirical aero estimation: Allen–Perkins hull sections summed nose→fin-start + finite-wing fin forces (Wardlaw blunt-leading-edge correction) × interference factors. Capable but data-starved (AT §4.3, Ch.3).
- **Joule / Brayton cycle** — Gas-turbine cycle; worst SFC of the three prime-mover cycles in Ch.5 ordering (AT §6.2).

### K

- **Keel** — Full-length lattice in semi-rigid ships sharing bending/shape with the pressurised envelope (AT §8.1, Ch.7).
- **Kink (envelope)** — Local buckle/wrinkle when bending moment overwhelms superpressure; usually pops back undamaged on unload. Avoidance pressure `p_min` (AT §8.2, Ch.7) ⚠ formula reconstructed.
- **k₁/k₂ added-mass factors** — Ellipsoid axial/transverse factors in Munk moment; numeric Table 3.5 values image-lost (AT §4.3) ⚠.

### L

- **Laminate (envelope)** — Tailored multi-layer skin: load-bearing scrim/fabric + gas-barrier film + weathering film, bonded (e.g. Hytrel). System behaviour, not derivable from constituents alone. Alternative: coated fabric (single textile + coating) (AT §7, Ch.6).
- **Lenticular (hull)** — Disc/oblate spheroid shape. Book verdict: pitch-unstable bare hull, high gust loads, drag higher (surface/volume 1.3–1.5× conventional + separation); stabiliser fixes cost structure mass (AT §10.1–10.2, Ch.14–15).
- **Lift-augmentation categories A/B/C** — A: none (pure aerostatic, ≲25 kt civil certification likely, ≲5,000 m³ manual-handling economics); B: partial (vectored thrust, extreme patrol endurance preserved); C: total powered lift (gas carries empty weight only, crane-lift justification) (AT §12, Ch.17).
- **Lift gas** — He (repo baseline, safe), H₂ (+~8% lift, flammability/safety case), hot air (~30% of He lift — small/sporting only), methane (taxonomy only) (AT §3.2, §10.2). *Book gives no H₂ lift-gas density/permeation/safety data in Ch.5–9 extract (§13).*
- **Lift-to-drag (repo "L/D" when so written)** — Aerodynamic lift/drag of wing-like surfaces. ⚠ Distinct from fineness ratio; repo convention requires spelling out which is meant (`README.md`, `checklist.md` §1.2). Book's Ch.14 lenticular discussion uses dynamic lift loads.
- **Load factor** — Incremental acceleration capability; book maxima ~0.75 g vertical, 0.5 g side/longitudinal (gust/manoeuvre) (AT §8.2, Ch.7).

### M

- **Magnus / rotating-hull craft** — Spinning hull converting axial gusts into vertical lift fluctuations (unconventional taxonomy) (AT §10.2, Ch.15).
- **MCP (max continuous power)** — Rating at which HTA SFC is usually quoted (≥80% top power); misleading for airship cruise (<20% top power) (AT §6.3, Ch.13).
- **MEW / MSEW** — Manufacturer's empty weight (structure+powerplant+systems; fluids in closed systems only), with (MSEW) / without standard items variants per Ch.9. See BEW above; verify subtotal definitions in printed book (AT §8.3) [verify].
- **Membrane tension `f·t`** — Fabric stress expressed as tension per unit width (thickness idealised) (AT §8.2, Ch.7).
- **Mooring (nose-mast / single-point)** — Coupling nose to a fixed mast; ship weathercocks into wind, steady side force eliminated, near-zero lift required at mast; castoring wheel under gondola (AT §9.2, Ch.11). Multi-point/two-tether: large gust loads.
- **Munk moment** — Inviscid hull pitching moment `½ρU²V(k₂−k₁)sin2α`: no net force, nose-up (unstable) sense; tail lift at arm `lt` must counter it. Bare hull is directionally unstable (turns broadside) (AT §4.3, Ch.3).
- **Munk slice method** — Section-by-section equivalent-ellipsoid integration (factor `n=πc²/4S`, =1 circular) for added-mass/Munk calculations (AT §4.3, Ch.3).
- **Multi-balloon / multi-hull** — Unconventional shapes in Ch.15 taxonomy; streamlined hull beats them on area-for-volume (AT §10.2).

### N

- **Net lift** — ⚠ Ambiguous term — see §6. Book: net force `L=B−W`, unit lift `ρa−ρg`. Repo (`airship-equation.md`): `(ρa−ρg)V` before structure. Always state which subtraction you mean.
- **Neutral buoyancy** — `B=W` (zero static heaviness); reference state for Cook's worked modes (AT §5, Ch.4).
- **Non-rigid airship (blimp)** — Pressure-stabilised membrane only; shape held by superpressure from ballonets (AT §8.1, Ch.7).
- **Nose group** — Nose structure/mooring fittings; allowance 17–21 kg/1,000 m³ (AT §8.3, Ch.9).
- **Nose mooring / weathercocking** — See Mooring. Weathercock = passive wind alignment about the mast.

### O

- **Off-ISA (off-standard day)** — Temperature-shifted atmosphere: pressure profile unchanged, T shifted by ΔT, density ∝1/T (AT §3.3, Ch.8).
- **Off-design trades** — Operational (non-sizing-point) evaluations in Ch.18 synthesis loop (AT §12, Ch.18).
- **Otto cycle** — Spark-ignition (petrol) cycle; middle SFC of Diesel < Otto < Joule ordering (AT §6.2, Ch.5).
- **Offtake (power)** — Auxiliary electrical/mechanical power from engines; see Auxiliaries.

### P

- **Pannier ballonet** — Centre ballonet pair near CG giving volume change with no trim effect; suits automatic pressure control (AT §9.1, Ch.10).
- **Passage-making** — Point-to-point transit flight (strongly wind-affected), contrasted with racetrack patrol (barely affected) (AT §6.3, Ch.13).
- **Pendulum (mode/stability)** — Longitudinal oscillation from CB-above-CG restoring (metacentric) effect; ω≈0.12 rad/s, ζ≈0.65 in worked example; near-undamped at hover (AT §5, Ch.4). Pendulum also aids fin pitch stability sense at low speed.
- **Permeation (helium)** — Diffusion loss through envelope film; modern loss ≈ permeation, not leaks. Anchor: 0.99 L/m²/day/atm trilaminate (AT §7.2, Ch.6). Scales with area × Δp.
- **Pressure height** — Altitude where ballonets are empty (`I=1`), envelope full; above it gas vents on ascent and lift falls. Design value = cruise + ~305 m (AT §3.4, §9.3).
- **Pressure rigidity** — Shape stiffness of a pressurised envelope against bending/aero pressure; sets minimum superpressure and nose reinforcement need (AT §8.2, Ch.7).
- **Prime mover** — Engine cycle unit (Otto / Diesel / Joule-Brayton turbine / electric motor in repo extension). Optimise engine+fuel weight, and cruise at SFC optimum — max power ≠ min SFC (AT §6.2).
- **Propeller coefficients `C_T, C_P, J`** — Thrust/power coefficients and advance ratio; efficiency `η=C_T·J/C_P`; stall at high `C_T`/low `J`. Book gives definitions + two test anchors only — no charts (AT §6.1, §13).
- **Propeller efficiency ceiling** — 65–70% geared large slow props at cruise; 50–55% direct-drive HTA-style (AT §2.9, Ch.13).
- **Propulsor ingesting boundary layer** — Stern/tail-cone prop in slower wake flow (flank ~1.05V, wake ~0.9V at ⅔ radius): lower incident V ⇒ lower P/T, re-energises flow; diameter-constrained gain (AT §6.1, §10.1).
- **PVDC (Saran) / PVF (Tedlar) / PET (Mylar)** — Barrier/weathering films in §7.1 laminates. PVF outer layer ⇒ 15–20 yr life, ~zero maintenance (AT §7.1–7.2). SG/mechanical film tables ⚠ OCR-partial.

### R

- **Racetrack patrol** — Closed-circuit station-keeping pattern; carves against wind with little range penalty, unlike passage-making (AT §6.3, Ch.13).
- **Reynolds number (Re)** — Flow-regime parameter; Cd rises ~55% per 10× Re drop (10⁸→10⁷ example, ⚠ exponents reconstructed). Small/slow ships need a Re penalty vs large-ship Cd (AT §4.1, Ch.3).
- **Rigid airship** — Skeletal frame carries bending, separate gas cells inside, doped outer cover (AT §8.1, Ch.7).
- **Rotastat** — VTOL helicopter+airship hybrid (slow/short-range flying crane); eliminates ballast exchange at powered-lift complexity cost (AT §10.2, Ch.15).
- **Rudder (`δr`)** — Yaw control surface; X-config diagonal-opposite ruddervators = rudder (AT §5, Ch.4).
- **Ruddervator** — Surface deflecting in both elevator and rudder senses (X-configuration: all-same = elevator, diagonal-opposite = rudder) (AT §5).
- **Range / endurance (integration)** — No closed form: step-integrate `P_shaft=D·V/ηp+P_offtake`, `ṁf=SFC·P_shaft`, heaviness evolution, `V_ground=TAS−headwind` until fuel, buoyancy-budget or pressure-height limits bind (AT §6.3, Ch.13).

### S

- **Semi-rigid airship** — Pressurised envelope + full-length keel lattice sharing bending/shape (AT §8.1, Ch.7).
- **SFC (specific fuel consumption)** — Fuel flow per unit power at the operating point. Catalogue MCP/top-power values **invalid** at airship cruise (<20% TOP; turbines >4× worse at low power). Get the full curve (AT §6.2–6.3).
- **Slender-body theory** — Inviscid section method: crossflow force/length `q₀(dS/dx)sin2α`, Munk moment by slice integration; Allen–Perkins adds viscous crossflow (AT §4.3, Ch.3).
- **Dynamic modes** — Eigenmode set of the linearised equations (AT §5): surge; heave/pitch subsidence; longitudinal pendulum; yaw subsidence; sideslip subsidence; oscillatory roll. Hover: marginally stable, oscillations near-undamped.
- **Specific weight (engine)** — Engine mass per power (turbine lightest, diesel heaviest; Fig.5.17 axis ~0–4 kg/SHP ⚠ OCR) (AT §6.2, Ch.5).
- **Stability derivatives** — Coefficients of force/moment equations w.r.t. perturbations, accelerations (virtual mass), and controls; eigenvalues of the linearised A-matrix give the modes (AT §5, Ch.4).
- **Static heaviness/lightness** — See Heaviness.
- **Stern propulsion** — Propeller(s) at/near tail cone ingesting hull wake/boundary layer (AT §10.1, Ch.14).
- **Superheat** — Gas temperature above ambient (solar greenhouse, rapid ascent). Lift gain ~+1% per 3 °C; He SL +10 °C ⇒ +4% lift. Typical 6–12 °C in sun, ~0/negative at night; falls 6–10 °C under cloud/breeze. Size PH for hot day (AT §2.4, §9.3).
- **Superpressure** — Internal minus external pressure at the lowest element of the largest section (order 0.1 psi; 2 in WG example negligible for lift). Maintained by ballonet air; sensed as primary pressure-system parameter (AT §8.2, §9.1).
- **Suction slot (BLC)** — Boundary-layer suction slot concept claiming 20–40% endurance gain in one study; speculative, unvalidated (AT §6.1, Ch.5).
- **Sunship** — Khoury's worked solar airship (Ch.16): 80×23 m, 22,000 m³, `E_t`=2,614 kW, 7.9% chain ⇒ 205 kW ⇒ ~101 km/h (15% cells, 1999). [dated] (AT §11).
- **Suspension system** — Load path gondola↔envelope; allowance 10–13 kg/1,000 m³ (AT §8.3, Ch.9).
- **Symmetry relations (control derivatives)** — `Y_δr=Z_δe`, `M_δe=N_δr` by cruciform symmetry; `X_δ` (drag increment) usually omitted (AT §5, Ch.4).

### T

- **Tail (fin structure)** — Allowance ~4.9–5.9 kg/m² by size/performance class; tail-weight errors roughly double via nose ballast (AT §8.3, Ch.9).
- **TAS (true airspeed)** — Airspeed relative to air mass; `V_ground = TAS − headwind` (AT §6.3).
- **Thumbprint plot** — Ch.18 requirements-summary plot opening the synthesis loop (AT §12).
- **TOP (take-off power)** — Maximum rating used ~30 s for takeoff; airship cruise <20% TOP. MCP ≥80% TOP is the usual SFC quote — do not use for cruise (AT §6.3, Ch.13).
- **Trilaminate** — Dacron + Mylar(PET) + Tedlar(PVF), Hytrel bond (YEZ-2A benchmark): 440 g/m², 5.25 kN/50 mm, 0.99 L/m²/day/atm (AT §7.1, Ch.6).
- **Trolley / bogie (stern)** — Ground tether restraining pitch while allowing yaw in multi-point mooring (AT §9.2, Ch.11).

### U

- **Unit lift** — `ρa−ρg` per m³ (1.056 kgf/m³ He, 1.140 H₂ at SL) (AT §3.2).
- **Unconventional designs** — Ch.15 taxonomy axes: shape × lift × power × structure × gas × control × payload. Most studies <40 m/s cruise (drag ∝V²) (AT §10.2, Ch.15).
- **Usable fuel** — `max takeoff heaviness + max landing lightness` (kg magnitudes); water recovery (piston only) extends it 1:1, He venting is emergency-only (AT §6.3, Ch.13).
- **Utilisation** — Annual flying hours per ship; dominant DOC driver ahead of purchase price, crew, maintenance, helium (AT §12, Ch.18).

### V

- **Vectored thrust** — Rotating propulsor thrust vector for pitch/heave/yaw control at hover/low speed. Typical ranges +70°/−45° or +120°/−90°; >90° (ideally 120°) to retard/arrest descent. Mass 4–6% of propulsion system. Vectoring main propulsors preferred over separate aux thrusters (AT §2.17, §9.1, §9.3).
- **Venting / valving** — Deliberate lifting-gas release above pressure height or for landing-lightness control; permanent gas loss (descent ballonet-reserve pitfall). Emergency-only under normal ops (AT §3.4, §9.3).
- **Virtual mass** — Synonym for added/apparent mass in equations of motion (AT §5).
- **Volume-based drag `CdVol`** — See §1.1; system budget ≤0.05 in repo checklist vs examples hull 0.017 / total ~0.032 (AT §4.1–4.2). Always state reference area.

### W

- **Wardlaw correction** — Blunt-leading-edge finite-wing correction for fin forces in Jones–DeLaurier (AT §4.3, Ch.3).
- **Water recovery (reballasting)** — Condensing exhaust water ≈ fuel burned to replace ballast mass. Piston/diesel feasible (Sentinel 5000 point: water≈fuel mass); turbines insufficient (AT §9.1, Ch.10/13).
- **Weathercocking** — Passive nose-into-wind alignment about a mooring mast; eliminates steady side force, gust cross-components remain during realignment (AT §9.2, Ch.11).
- **Wetted area `S` / `A_w`** — Total outer surface area (CdS reference; solar `A_w` is the same quantity) (AT §4.1, §11).
- **Winged-hull / flat-body / deltoid** — Lift-augmented unconventional shapes: easier crosswind mooring/lower hangars, structurally less efficient (AT §10.2, Ch.15).
- **Wrinkling moment `M_w`** — Bending moment at which pressurised envelope wrinkles ≈½πpr³ ⚠ reconstructed (AT §8.2, Ch.7).
- **W₀** — See §1.1 / §6. Do not conflate with MEW/BEW.

### X

- **X-configuration** — Four fins in X (ruddervators): all-same deflection = elevator, diagonal-opposite = rudder (AT §5, Ch.4).

### Z

- **ZTOL** — Term occurring once in the extraction (takeoff-heaviness context, AT §6.3) without a usable definition in `Airship_Technology.md`. **Do not expand from guesswork** — check the printed Ch.13 or another source before using. Listed here for completeness (§7).

---

## 3. Vehicle types and configurations (from §8.1, §10.2, §12)

| Term | Definition in one line |
|---|---|
| Airship (conventional) | Streamline hull of revolution + fins + gondola + propulsion; buoyancy primary, dynamic stability from fins, static (pendular) stability from CB-above-CG |
| Rigid | Frame carries bending; separate gas cells; doped outer cover |
| Non-rigid / pressure airship / blimp | Pressurised membrane only; ballonets hold shape and Δp |
| Semi-rigid | Pressurised envelope + full-length keel lattice sharing bending |
| Metal-clad (ZMC-2) | Metal-skinned pressure airship; noted as rigid exception |
| Hybrid — dynastat | STOL aeroplane+airship; powered lift replaces ballast exchange |
| Hybrid — rotastat | VTOL helicopter+airship flying crane; slow/short-range |
| HALROP (dart) | Long-tail-boom stratospheric station-keeper; sacrifices manoeuvrability |
| Lenticular | Disc hull; pitch-unstable bare, gust-sensitive, drag-expensive |
| Winged-hull / deltoid / flat-body | Aero-lift buy-down of ballast/handling at structural-efficiency cost |
| Multi-balloon / multi-hull / toroidal / spherical | Taxonomy entries; sphere minimises surface/volume but streamlined hull wins area-for-volume in practice |
| Rotating-hull (Magnus) | Spinning hull; axial gusts → vertical lift fluctuations |
| Sunship | Worked solar-electric conventional hull (Ch.16) — performance case, not a type |

Lift-augmentation categories (Ch.17): **A** none, **B** partial/vectored,
**C** total powered lift — see §2.L. Repo Scope-A/B (`checklist.md` §1.1)
is a **repo** split (conventional vs stratospheric), not book categories.

---

## 4. Materials and named laminates/fibres/films (AT §7, Ch.6)

| Term | Meaning / book data point |
|---|---|
| Laminate | Bonded stack: load scrim + barrier film + weathering film |
| Coated fabric | Single textile + coating (alternative construction) |
| Trilaminate (Dacron/Mylar/Tedlar) | 440 g/m², 5.25 kN/50 mm, He 0.99 L/m²/day/atm, 15–20 yr life — benchmark |
| Polyester/neoprene 2-ply | 370 g/m² (GZ-20) to ≤560 g/m² (ZPG-3W); neoprene life ~3 yr, repainting |
| Polyester/PU/PVDC (Saran barrier) | 370–400 g/m², 1.85 kN/50 mm; PU degrades hot/humid tropics; life ~5 yr |
| Cotton/rubber 3-ply | Historical: 650 g/m², ~0.7 kN/50 mm; limited non-rigids to ~8,500 m³ |
| Derivative laminate [projection] | ~1,000 g/m², ~14 kN/50 mm — claimed 1.1M m³ enabler; **not service data** |
| Dacron / Terylene | Polyester fibre/film (1.0 GPa fibre tensile in Table 6.1) |
| Mylar | PET (polyester) barrier film |
| Tedlar | PVF weathering film — inert, best actinic resistance, 15–20 yr |
| Hytrel | Bonding elastomer layer in trilaminate (SG 1.17–1.25, excellent weathering ⚠ table partial) |
| Hypalon (CSPE) | Coating, SG 1.12–1.28, excellent weathering ⚠ |
| Neoprene / PU / PVC | Coatings: SG 1.12–1.35 range ⚠; lives ~3 yr / ~5 yr / — |
| PVDC (Saran) | Barrier film in polyester/PU laminate |
| Kevlar 29/49 (aramid) | Stiff, UV-sensitive; tear/stress-concentration risk — see §2.A |
| Spectra / Dyneema (HPPE) | "Too new" in 1999, no long-term data [dated] |
| Vectran | **Absent from the book** — external datasheets required |
| Permeation | He diffusion through film; anchor 0.99 L/m²/day/atm (§2.P) |
| Weathering life | Service-life driver: neoprene ~3 yr, PU ~5 yr, PVF laminate 15–20 yr |

Installed-mass allowances (Ch.9, AT §8.3): envelope 0.35–0.52 kg/m²,
ballonet fabric 0.275–0.305 kg/m², airlines 2–3%, catenary curtains 9–14%,
patches 2–5%, suspension 10–13 kg/1,000 m³, nose group 17–21 kg/1,000 m³,
tail 4.9–5.9 kg/m², cabin structure ~10.5–11 kg/m² of cross-section.

---

## 5. Abbreviations

| Abbrev. | Expansion | Note |
|---|---|---|
| AEW | Airborne early warning | Ch.18 example role |
| BEW / BSEW | Basic empty weight family (Ch.9 pair with MEW/MSEW) | Heads defined in AT §8.3; exact subtotal itemisation ⚠ OCR-partial — verify in print [verify] |
| BLC | Boundary-layer control | AT §10.1 |
| CB | Centre of buoyancy | Do not confuse with CG |
| CG | Centre of gravity | |
| CODAG | Combined diesel and gas (turbine) | AT §6.2 |
| DOC | Direct operating cost | Utilisation-dominated |
| FEA | Finite element analysis | Modern-design enabler (Ch.1) |
| HTA | Heavier-than-air (aircraft) | SFC comparison baseline |
| ISA | International Standard Atmosphere | AT §3.3 |
| MCP | Max continuous power | SFC quote point — see §2.S |
| MEW / MSEW | Manufacturer's empty weight family (Ch.9 pair with BEW/BSEW) | Heads defined in AT §8.3; exact subtotals [verify in print] |
| STOL | Short take-off and landing | Dynastat class |
| TAS | True airspeed | `V_ground = TAS − headwind` |
| TOP | Take-off power | ~30 s use; cruise <20% TOP |
| VTOL | Vertical take-off and landing | Rotastat class |
| ZTOL | — not defined in extraction — | See §2.Z / §7 |

---

## 6. ⚠ Terminology collisions — book vs repo, chapter vs chapter

Read this before copying any number between documents.

| Collision | Book meaning | Repo / other meaning | Rule in this repo |
|---|---|---|---|
| **Gross lift** | `V(ρa−ρg)`, before empty weight (Ch.2) | — | In repo docs write "gross lift (book) = `(ρa−ρg)V` before structure" on first use |
| **Net lift** | Book Ch.2: net force `L=B−W`; unit lift `ρa−ρg` | Repo `airship-equation.md`: `(ρa−ρg)V` | State subtraction explicitly: "net of gas only" vs "net of structure" |
| **Disposable lift** | Book: after `W₀` (envelope+attachments) | Repo payload capability is after fuel/crew/ballast/reserve too | Book disposable > repo payload capability; never equate directly |
| **`W₀` vs MEW/BEW** | Ch.2 `W₀` = envelope+attachments only | Ch.9 MEW/BEW include powerplant/systems/standard items | Name which empty-weight definition a mass budget uses |
| **`L/D`** | Book: fineness `l/d` in aero formulas; lift/drag only spelled out | Repo `README.md`: fineness ratio unless "lift-to-drag" written | Always write "fineness ratio" or "lift-to-drag" in full |
| **`D`** | Drag (Ch.3/13) / diameter (`pD/2`, Ch.7) / solar flux (Ch.16) | — | Subscript or spell out in mixed documents |
| **`f`** | Ballonet fraction (Ch.2) / membrane tension `f·t` (Ch.7) / projected ratio `f_min` (Ch.16) | — | Use `f_bal` / `f_θ·t` / `f_min` when ambiguous |
| **`k`** | He purity (Ch.8) / added-mass factors `k₁,k₂` (Ch.3) | — | Subscript always |
| **`n`** | Propeller rev/s (Ch.5) / fineness (Ch.16) / interference `n_h,n_f` (Ch.3) | — | Spell out in solar sizing |
| **`g`** | Gravity vs solar `A_p/A_w` ratio (Ch.16) | — | Spell out in solar sections |
| **`σ`** | ISA density ratio (Ch.8) | Repo `airship-equation.md` areal density | Use `σ_areal` for repo areal density |
| **Hybrid** | Book Ch.17 categories A/B/C lift augmentation; Ch.15 dynastat/rotastat | Repo README: helium+H₂+hot-air buoyancy scope, H₂ fuel + solar-electric redundancy | State which hybrid axis (lift / fuel / energy) is meant |
| **`m`** | Solar air mass (Ch.16) / mass (Ch.4) | — | Context-check in solar chain |
| **Pressure height** | Ballonets-empty altitude | Design value = cruise+305 m (Ch.13) | Distinguish achieved PH from design PH |

---

## 7. Gaps — terms the source does not define (do not attribute)

From `library/Airship_Technology.md` §13 (grep-verified absences):

- **Fin-area sizing rule** — none in Ch.3–4. Game `finIndex` thresholds are repo inventions.
- **Handling-crew numbers** — none. (25 kt limit is crew-limited, but no crew size is given.)
- **Propeller advance-ratio charts** — only `C_T/C_P/J` definitions + two test anchors.
- **Breguet-type airship range equation** — none (0 hits); integrate step-by-step.
- **Explicit ballonet-% rule** — derived here from ISA (`f_req≈1−ρ(h)/ρ₀`), not quoted as a book formula. Burgess Eq.10.1 itself ⚠ OCR-garbled.
- **H₂ lift-gas data** (density/permeation/safety) — absent in Ch.5–9 extract.
- **Vectran data** — absent (grep nil).
- **Solar/battery/fuel-cell propulsion sizing in Ch.5–9** — absent; all solar sizing is Ch.16 [dated].
- **Numeric superpressure-vs-speed chart** — absent; only qualitative nose-reinforcement rule + reconstructed `p_min` (§1.1 ⚠).
- **ZTOL** — occurs once, undefined in the extraction (§2.Z).
- **BEW/BSEW, MEW/MSEW subtotal details** — heads defined, itemised subtotals ⚠ OCR-partial; verify in print before mass-close.

Tables/figures whose numbers must **not** be quoted from the scan
(AT §13): 2.1, 3.1, 3.2, 3.4, 3.5, 5.1, 6.2, 6.4, 9.1–9.3, 10.1, 12.1, 12.2,
13.1, 14.2 (subscripts), Figs. 5.17–5.19, 13.6, 18.x axes.

---

## 8. Provenance

- Compiled solely from `library/Airship_Technology.md` (§§1–16). Where that
  file flags a value ⚠ OCR / [derived] / [dated], this nomenclature inherits
  the flag.
- Symbol definitions follow the book's per-chapter usage as extracted; the
  collision table (§6) is this repo's editorial addition for agent safety.
- For design-critical values consult the printed book (Cambridge UP,
  ISBN 0-521-43074-7) or primary sources, not this glossary alone.
