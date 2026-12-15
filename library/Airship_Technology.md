# Airship Technology (Khoury & Gillett, 1999) — Agent-readable extraction

> **Source:** `library/Airship_Technology.txt` — OCR of *Airship Technology*,
> G. A. Khoury & J. D. Gillett (eds.), Cambridge Aerospace Series 10, Cambridge
> University Press, 1999 (ISBN 0-521-43074-7 hb / 0-521-60753-? pb; OCR header
> lists archive.org/details/airshiptechnologoOO0Ounse). 18 chapters, 14+ authors
> (academia + industry). 1,032,864 chars / 33,248 lines OCR.
>
> **Nature of this file:** paraphrased extraction/summary for this repo's agents.
> No large verbatim passages. Facts, formulas and tables below are restated in
> this repo's notation. Where the OCR is garbled the entry is flagged.
>
> **How to use:** start with §2 (design rules) and §15 (repo action backlog).
> For anything marked ⚠ OCR or DERIVED, do not treat as book-quoted — verify
> against the printed book or a primary source before sizing hardware.
>
> **Offset key:** `@123456` = character offset in `Airship_Technology.txt`
> where the claim was verified in context.

Reliability tags used throughout:

- **[verified]** — clear in OCR context, internally consistent or cross-checked.
- **[derived]** — computed here from [verified] inputs (ISA etc.); reproducible.
- **⚠ OCR** — tables/equations garbled or image-only in the scan; do not use numerically.
- **[dated]** — true for 1999 state of the art; re-check before use in 2026.

---

## 1. Book map

| Ch | Title | Author | Offset ≈ | One-line takeaway |
|---:|---|---|---:|---|
| 1 | Introduction | Khoury & Gillett | 13,000 | Modern airship = composites + FEA/CAD + fly-by-light + modern stability/control; book integrates 18 disciplines incl. Ch.18 synthesis. |
| 2 | Basic Principles | Mowforth | 26,527 | Lift definitions, pressure height, ballonets, superheat, drag preview. |
| 3 | Aerodynamics | I. Cheeseman | 50566* | CdVol vs wetted Cd, optimum fineness 4.6–5.5, slender-body/Munk/added mass, Jones–DeLaurier method. |
| 4 | Stability & Control | Cook | 136,237 | Linearised 6-DOF + buoyancy + virtual mass; modes, pendular stability, vectored thrust control. |
| 5 | Propulsion | J. Cheeseman | 188,793 | Actuator-disc/propeller theory, prime movers, SFC, fuel-burn lightening. |
| 6 | Materials | Bradley | 241,010 | Envelope laminates (areal density, strength, He permeation, weathering life), fibre limits. |
| 7 | Structures | Luffman | 298,191 | Rigid / semi-rigid / non-rigid taxonomy; pressure rigidity, hoop tension, kink pressure. |
| 8 | Aerostatics | Craig | 402,568 | ISA formulas, contained-gas/purity, superheat, pressure height operations. |
| 9 | Weight Estimates & Control | Craig | 441,974 | Component mass allowances (no statistical regressions — explicit), MEW/BEW definitions, ballast budget. |
| 10 | Systems | Mayer | ~483,000 | Ballonet/pressure, ballast, water recovery, fuel, electrical sizing factors, vectored thrust mass. |
| 11 | Ground Handling & Mooring | Howe | 565,000 | Nose-mast weathercocking, gust-driven design loads, size scaling that penalises big ships on the ground. |
| 12 | Piloting | Burns | 612,000 | Static heaviness/lightness, superheat/rain effects, vectored-thrust piloting, free ballooning. |
| 13 | Performance | Hunt | ~669,000 | Sizing cross-plot (fuel available vs required), usable-fuel = heaviness+lightness, wind/range. |
| 14 | Improvements | Mowforth | 692,691 | Mostly negative verdicts: gas pressurisation, compressed-air ballast, whole-hull BLC; stern propulsion, lenticular penalties. |
| 15 | Unconventional Designs | Khoury | 737,060 | Taxonomy (shape/lift/power/structure/gas/control); dynastat/rotastat/HALROP; small solar craft data. |
| 16 | Solar Power | Khoury | 826,273 | Flux/air-mass formulas, Sunship worked sizing (22,000 m³, 101 km/h at 1999 efficiencies). |
| 17 | Roles & Economic Considerations | Hillsdon | 880,091 | Viable only where airship-unique attributes are required; utilisation dominates DOC. |
| 18 | Design Synthesis | Wilson | 957,143 | Iterative sizing, thumbprint/carpet plots, sensitivity trades; no single numeric baseline (AEW example). |

*Ch.3 boundary per extractor slice @50566–136237.

---

## 2. Design rules — TL;DR for agents

1. **Size lift at altitude, not sea level.** Pure-He net lift falls
   1.056 kg/m³ (SL) → ~0.96 (1 km) → ~0.71 (4 km) → ~0.57 (6 km)
   [derived, §3]. Repo's 20% min / 25% target lift margin applies *at cruise
   and max altitude* (`checklist.md` T1.5).
2. **Ballonet fraction sets pressure height.** Required SL ballonet fraction
   ≈ `1 − ρ(h_ph)/ρ₀`: ~14% for 1.5 km, ~26% for 3 km, **~33% for 4 km,
   ~46% for 6 km** [derived]. Book's typical maximum is ~40% (→ PH ≈5,010 m
   [verified anchor]). **Repo conflict:** a 6,000 m max-altitude requirement
   exceeds the typical ballonet; it needs venting/lift-loss allowance or a
   different concept. Game default `ballonetFraction=0.25`
   (`game/src/data.ts:365`) ⇒ PH ≈2.9 km — too small for 4 km cruise.
3. **Design pressure height = cruise + ~305 m (1,000 ft)** [verified, Ch.13].
   Game already requires `maxAlt ≥ cruise+300 m` (`game/src/physics.ts:265`) — consistent.
4. **Superheat is a first-order lift variable:** ~+1% lift per 3 °C
   [verified, Ch.12]; He at SL +10 °C ⇒ +4% lift (+3.5% from volume alone)
   [verified, Ch.2]. Typical superheat 6–12 °C in sun, near-zero/negative at
   night. Size pressure height for the hot-day case; expect a diurnal
   heaviness/lightness swing.
5. **Fineness ratio 4–6 brackets both drag optima** (CdVol min at fineness
   5.5, wetted-Cd min at 4.6; the minimum is flat — fineness 3.9 costs little)
   [verified, Ch.3]. Repo target 4–6 (`checklist.md` T1.3) is book-consistent.
6. **CdVol ≤ 0.05 is a *system* budget, not a hull number.** Clean large hull
   CdVol ≈0.017, +tail ≈0.022, full ship measured ≈0.032 at high Re
   [verified examples, Ch.3]. Budget hull/tail/gondola (by frontal area)/
   propulsion/gear separately; add a low-Re penalty (~+55% Cd when Re drops
   by 10×, e.g. 10⁸→10⁷) [verified direction, ⚠ exponents reconstructed].
7. **Added (apparent) mass is not optional in flight dynamics.** Transverse
   added mass ≈ displaced air mass per unit length; for a buoyant vehicle
   (ρ_body≈ρ_air) apparent mass ≈ physical mass. Omitting it makes gust/
   turn response roughly 2× too twitchy [verified, Ch.3–4].
8. **Bare hull is directionally/pitch unstable** (Munk moment, no net force).
   Fins are usually made *slightly too small* for full weathercock stability
   and corrected by rudder/elevator; pendulum (CB above CG) helps at hover.
   No aerodynamic control at hover — thrust vectoring/differential thrust
   only; appreciable aero control only from ~2–3 kt [verified, Ch.3–4].
9. **Propeller efficiency ceiling for airship cruise: 65–70%** (geared, large,
   slow-turning); direct-drive HTA-style 50–55% [verified, Ch.13].
   **Repo conflict:** game default `propEfficiency=0.75` (`game/src/data.ts:368`)
   exceeds the book ceiling — cap/warn >0.70.
10. **Low disc loading wins:** large-diameter, slow propellers [verified, Ch.5].
    Power required scales as `P ∝ ρ·Cd·V³/ηp` — at the repo's 30–40 m/s
    cruise (vs book-typical 25–35 kt ≈13–18 m/s) this V³ term dominates
    fuel/electrical sizing. Do not extrapolate book cruise numbers to 30–40 m/s.
11. **Cruise at the SFC optimum, not max power.** Airships cruise at <20% of
    top power; catalogue SFC at max continuous power badly underestimates
    cruise burn, and turbines can be >4× worse at low power [verified, Ch.13].
    Get the full SFC-vs-power curve before engine selection.
12. **Usable fuel ≈ max takeoff heaviness + max landing lightness** (kg)
    [verified, Ch.13 — the book's central performance equation]. Endurance
    is often limited by this buoyancy budget, not by tank capacity or energy.
    Water recovery (piston engines only) extends it; He venting is emergency-only.
13. **Ballast capacity ~15% of gas lift** covers rain/superheat/fuel-burn/
    payload-change [verified, Ch.9]. Budget nose/tail counterweight up to
    **2.5% of gas lift** for CB/CG prediction error, or make gondola/tail
    position adjustable.
14. **Envelope areal density (installed, incl. seams/patches): 0.35–0.52 kg/m²,
    rising with volume** [verified, Ch.9]. Benchmark service laminates:
    370 g/m² (polyester/neoprene, GZ-20 class) to 440 g/m² trilaminate,
    5.25 kN/50 mm, He permeation ~1 L/m²/day/atm [verified, Ch.6]. PVF/Tedlar
    outer layer ⇒ 15–20 yr life vs ~3 yr (neoprene) / ~5 yr (PU).
15. **Pressure-stabilised (non-rigid) sizing:** hoop tension `p·D/2`;
    minimum superpressure to avoid kink `p_min ≈ 2M/(πr³) + T/(πr²)`,
    wrinkling moment `M_w ≈ ½πpr³` [⚠ OCR symbols reconstructed, Ch.7].
    Differential pressure is tiny (order 0.1 psi; top of a 30 m bag ≈335 Pa
    ≈1/300 atm) and envelope mass is a direct function of it — keep Δp at
    the minimum safe value; design form `Δp = A + B·V_max²` (coefficients
    design-specific).
16. **Ground handling limit ≈25 kt (12.9 m/s)** for modern small/medium
    airships (Airship Industries figure) [verified, Ch.12] — set by crew
    ability to manhandle to/from the mast, *not* by historical mast-survival
    stories (40–55 mph rigid-ship anecdotes are not operating limits).
    Nose-mast weathercocking removes steady side force; design handling
    loads for a probabilistic gust case. Bigger ships need disproportionate
    control thrust: restoring moment ∝ M^(5/3), response rate ∝ M^(−2/3) [Ch.11].
17. **Vectored thrust:** typical ranges +70°/−45° or +120°/−90°; >90°
    (ideally 120°) needed to arrest descent/retard without accelerating
    forward [verified, Ch.12]. Mass ≈4–6% of propulsion-system weight
    [verified, Ch.10]. Vectoring main propulsors beats separate aux thrusters.
18. **Whole-hull boundary-layer control does not pay below ~240 km/h**
    (Boeing Vertol 1975 study: breakeven ≈240 km/h; installation mass
    ≈½ gross lift) [verified numbers, [dated] hardware, Ch.14].
    Tail-only energisation: 15–25% power saving at aft-CG/structure cost.
    **Pressurising lift gas and compressed-air storage are net-negative**
    once system mass is charged [verified verdicts, Ch.14] — encode as
    game traps, not options.
19. **Solar-electric is feasible but storage-mass-dominated.** 1999 Sunship:
    22,000 m³ hull, 2,614 kW incident, 7.9% system efficiency
    (15% cells) ⇒ 205 kW propulsive ⇒ ~101 km/h in tropical noon sun;
    doubling power adds only +27% speed (cube law) [verified, Ch.16].
    [dated] Cell/battery numbers must be rerun with modern data (§11).
20. **Economics:** airships are viable only in roles requiring their unique
    attributes (endurance, low-speed station-keeping, low-infrastructure
    access) — not scheduled freight/passenger productivity. Direct
    operating cost is dominated by **utilisation**, ahead of flyaway price,
    crew, maintenance and helium [verified thesis, Ch.17–18]. Ground-handling/
    mooring infrastructure cost is first-order.

---

## 3. Aerostatics & lift (Ch.2, Ch.8) — for `airship-equation.md`

### 3.1 Terminology map (book vs repo — read before touching numbers)

| Book term | Definition | Repo equivalent |
|---|---|---|
| Gross lift `Lg = V(ρa−ρg)` | Gas contribution only; independent of shape | Repo "net lift" *before* subtracting structure (the `(ρa−ρg)V` term) |
| Disposable lift `Ld = Lg − W0` | After empty weight `W0` (envelope+attachments) | Repo payload capability *before* deducting fuel/crew/ballast/reserve |
| Unit lift | `ρa−ρg` per m³ | Net lift mass per m³ |
| Buoyancy `B=ρa·g·V`; net force `L=B−W` | Equation 2.2 form | `airship-equation.md` §1 (same physics, different symbols) |

"Useful lift" does not occur in Ch.2 — do not map repo terms onto it.

### 3.2 Lift-gas numbers [verified, ISA sea level, gas T = air T]

| Gas | Unit lift | Mass-equiv. | Note |
|---|---:|---:|---|
| Hydrogen | 11.183 N/m³ | 1.140 kgf/m³ | ~7–8% more than He (repo README's "~8%" ✓) |
| **Helium (repo baseline)** | **10.359 N/m³** | **1.056 kgf/m³** | `ρ_He=0.169 kg/m³` pure at SL [verified, Ch.8] |
| Hot air @100 °C | 3.1 N/m³ | 0.316 kgf/m³ | ≈30% of He ⇒ ~3.3× volume; sporting/small only — exclude for Scope-A |

Helium purity matters: `ρ_g = k·0.169 + (1−k)·1.225` (k = purity fraction);
98% He ⇒ 0.190 kg/m³ ⇒ net lift ~1.035 kg/m³ at SL [verified, Ch.8].
Ch.13 accepts 97.5% purity with modern films [verified].

### 3.3 ISA atmosphere (Ch.8) — implementable formulas

- SL: `T₀=288.15 K, p₀=101,325 Pa, ρ₀=1.225 kg/m³`; lapse −0.0065 K/m to 11 km;
  `g₀=9.80665 m/s², R=287.053 J/kg·K` [verified].
- `T(h) = 288.15 − 0.0065h`; `ρ ≈ ρ₀(T/T₀)^4.3`, `p ≈ p₀(T/T₀)^5.3`
  (book's rounded exponents; exact exponent from `g₀/(R·lapse)=5.256`,
  density exponent 4.256) [verified + derived].
- [derived] ρ: 1.112 @1 km · 1.007 @2 km · 0.909 @3 km · 0.819 @4 km ·
  0.660 @6 km · 0.413 @10 km kg/m³.
- [derived] Pure-He net lift (gas at air temperature): 1.056 @SL · 0.958 @1 km ·
  0.706 @4 km · 0.569 @6 km kg/m³.
- Off-ISA (hot day): pressure profile unchanged, T shifted by ΔT, density
  rescales inversely with T [verified, Ch.8]. Tropical +30 °C raises SL
  inflation fraction ~10% and lowers pressure height; arctic −30 °C the
  reverse [verified direction; ⚠ "10%" relative-vs-points ambiguous].

### 3.4 Pressure height, inflation fraction, ballonets (Ch.2, Ch.8, Ch.10, Ch.12)

- Inflation fraction `I = V_gas/V_bag,max`; SL value `I₀`. Below pressure
  height, gas expansion into shrinking ballonets keeps disposable lift
  constant (equal gas/air temperatures); above it, lift falls fast.
- **Pressure height** = altitude where `I=1` (ballonets empty), i.e.
  `ρa(PH)/ρa₀ = I₀`. SL ballonet fraction `f = 1−I₀`.
- [derived from ISA] **Required SL ballonet fraction for pressure height h:**

  | h_ph | 1 km | 1.5 km | 2 km | 3 km | 4 km | 5 km | 6 km |
  |---:|---:|---:|---:|---:|---:|---:|---:|
  | f_req | 9% | 14% | 18% | 26% | 33% | 40% | 46% |

  Inverse: f=0.08→PH 0.86 km; **f=0.25→2.9 km**; f=0.33→4.0 km; f=0.40→5.0 km
  (book anchor: 40% ballonets ⇒ PH 5,010 m, disposable lift −80% vs full
  inflation [verified] — matches derivation to 4 m).
- Book's typical shortcut assumes `W₀≈0.5·Lg₀`, giving
  `Ld/Ldmax = 2I₀−1` — *typical, not universal*; use the general form with
  the actual mass budget [verified, Ch.2].
- Ballonets (usually 2, fwd/aft for trim; centre pannier pair near CG for
  trim-free volume change): up to ~40% of envelope volume fully distended
  [verified]. Differential fwd/aft inflation shifts CB — a trim tool near
  the ground only (ballonets are near-empty aloft).
- Venting above PH permanently loses gas: on descent, ballonets may fill
  100% before reaching the ground (reserve pitfall) [verified, Ch.8].
  Design PH = cruise + ~305 m [verified, Ch.13].
- Rate sizing: ballonet fans/scoops must move the volume change within the
  climb/dive profile. Worked example [verified, Ch.10]: 10⁶ ft³ ship at
  2,500 ft/min climb discharges ~33,000 ft³ air in the first 1,000 ft (24 s).
  Superpressure order 0.1 psi; intake ≤50 ft³/s recommended. ⚠ Burgess
  Eq.10.1 itself is OCR-garbled — use the worked example as the test case.
- Internal Δp effect on lift is small: 2 in WG raises ρ_g by 0.5% (SL) to
  >0.7% (3,000 m), ≈50 kg on 10,000 m³ [verified, Ch.8] — include if cheap.

---

## 4. Aerodynamics (Ch.3) — for game `physics.ts` / CFD step

### 4.1 Drag bookkeeping

- Two reference conventions: wetted-area `D=q·CdS·S` and volume-based
  `D=q·CdVol·V^(2/3)`, `q=½ρU²`. Conversion (Young, R101 family):
  `CdVol/CdS = S/V^(2/3) ≈ 3.88·(l/d)^(1/3)` — factors ×6.16 @fineness 4,
  ×6.63 @5, ×7.05 @6 [verified Eq.3.3; derived factors].
  (Game currently works directly in CdVol — `physics.ts:130` — keep the
  conversion explicit if mixing textbook CdS values in.)
- **Optimum thickness:** CdVol minimum at `d/l=0.182` (fineness **5.5**);
  CdS minimum at `d/l=0.217` (fineness **4.6**); minimum is flat
  [verified]. Skin friction dominates for slender hulls; form-drag share
  rises with thickness; if the boundary layer separates well ahead of the
  tail the estimation equations are invalid [verified].
- ⚠ Tables 3.1/3.2 (Cd vs thickness grids) and Eq.3.4 skin/form split
  coefficients are **image/OCR-lost — do not implement**. Eq.3.8 tail
  regression conflicts with its own table fragments — unsafe; use the
  worked component example below instead.
- **Reynolds/finish penalty:** Cd rises ~55% when Re falls 10× (10⁸→10⁷)
  [⚠ exponents reconstructed]. Small/slow vehicles sit below large-ship Re
  (Skyship-class case Re≈10⁸ @31 m/s) — budget a penalty rather than
  copying large-ship Cd.

### 4.2 Component-drag worked example [verified, Skyship-500 class]

| Item | CdVol |
|---|---:|
| Bare hull (Eq.3.7 calc) | 0.017 |
| + tail (+29% of hull) | ≈0.022 |
| + control cabin (Cd,frontal 0.18 as-built ⇒ +0.0064) | 0.0283 subtotal |
| **Measured total in flight (Bailey)** | **0.032** |

Rules: bare hull ≈50% of total drag on large rigids [⚠ table garbled];
gondola/cabin drag by frontal area × local q (Hoerner smooth-model
Cd,frontal 0.09, "probably twice" as built ≈0.18). Fin–hull interference
raises local velocity, skin friction and form drag; fins immersed in the
thick forebody boundary layer/wake lose efficiency.

### 4.3 Added mass, Munk moment, slender-body (Ch.3)

- Added mass: transverse circular cylinder ≈ displaced mass per unit length;
  sphere = ½ displaced mass [verified]. Ellipsoid factors (Table 3.5) are
  ⚠ image-lost — compute from standard ellipsoid formulas externally and
  label as non-book.
- **Munk moment:** `M = ½ρU²·V·(k₂−k₁)·sin2α` — inviscid hull produces no
  net force but an unstable (nose-up) moment; tail lift at arm `lt` must
  counter it [verified]. Slender-body crossflow force/length
  `f = q₀·(dS/dx)·sin2α` (Eq.3.25); Allen–Perkins viscous crossflow term
  (Eq.3.26) ⚠ coefficients OCR-checked only partially.
- **Jones–DeLaurier (1981) estimation method:** hull sections (Allen–Perkins)
  summed nose→fin-start + finite-wing fin forces (Wardlaw blunt-leading-edge
  correction) × empirical interference factors `n_h, n_f`. Two fins separated
  by the body give **60% more lift** than a joined pair (Prandtl/Fuhrmann;
  Akron/R101 data lower) [verified]. Method is capable but data-starved —
  a meta-lesson for the repo's CFD step: validate against the sparse
  database you have, don't trust unanchored CFD.
- Unsteady treatment: quasi-steady slender-body with local turbulence
  incidence `w/U`. Gust loads are structural (Shenandoah motivation).

---

## 5. Stability & control (Ch.4) — for game flight model

- Axes: right-handed body frame, origin at centre of volume, Ox along
  envelope axis. Book assumptions: rigid body, constant mass, stationary
  atmosphere, symmetric, classical 4-fin + 2 vectoring thrust units
  [verified]. ⚠ The game violates constant-mass (fuel burn) and
  stationary-air (wind/gusts) — extend the model, don't inherit silently.
- Equations: standard stability-derivative form **plus buoyancy and
  virtual-mass terms**; apparent mass `mx=m−X_u̇` etc. added to physical
  mass/inertia. Linearised state form `ẋ=Ax+Bu`; stability = eigenvalues
  of A. Controls: elevator→`Z_δe,M_δe`, rudder→`Y_δr,N_δr` (symmetry
  `Y_δr=Z_δe, M_δe=N_δr`); X-configuration ruddervators: all-same =
  elevator, diagonal-opposite = rudder. Flap stall ~0.26–0.35 rad in the
  worked example [verified; OCR subscripts partly damaged].
- **Worked dynamic modes** (neutral buoyancy, 86,800 kg, 39 kt, SL,
  exact solution) [verified, ζ ≈ as printed ±0.02]:

  | Mode | Pole | Time const / freq |
  |---|---|---|
  | Surge | s+0.0226 | T≈44 s (drag) |
  | Heave/pitch subsidence | s+0.8634 | T≈1.16 s |
  | Longitudinal pendulum | s²+0.157s+0.0148 | ω≈0.12 rad/s, ζ≈0.65 |
  | Yaw subsidence | ≈s+0.89 | T≈1.1 s |
  | Sideslip subsidence | ≈s+0.128 | T≈7.8 s |
  | Oscillatory roll | s²+0.293s+0.543 | ω≈0.74 rad/s, ζ≈0.20 |

- Hover: aero derivatives →0, modes marginally stable (time constants of
  hours), pendulum/roll oscillations near-undamped (ω≈0.29 / 0.73 rad/s);
  effective control only by thrust vectoring/differential thrust.
- Response scale (large ship): 0.2 rad elevator step → settles in ~1 min,
  "low control power, sluggish"; rudder ~30 s [verified]. Smaller ships
  quicker. Fins are capped in size by low-speed demand vs fabric-supported
  structure/manoeuvre loads without envelope collapse; practical fins are
  low aspect ratio and wake-immersed.
- ⚠ **No fin-area sizing rule exists in Ch.3–4.** Game `finIndex`
  thresholds (`physics.ts:131-161`) are repo inventions — keep them labelled
  as such; derive fin sizing from Munk-vs-tail balance + damping instead.

---

## 6. Propulsion & performance (Ch.5, Ch.13) — for checklist T1.2/T3.1, game power model

### 6.1 Propulsor theory (Ch.5)

- Actuator disc: far-wake `V₂=2vᵢ`; disc loading `T/A=2ρ(V+vᵢ)vᵢ`; power to
  fluid `P/A=(T/A)(V+vᵢ)` (useful `TV` + wasted `Tvᵢ`). Froude efficiency
  `η_F=2/[1+√(1+2T/(ρAV²))]`. **Design rule: low disc loading → large,
  slow, efficient** (hover/static power ∝ √(T/A/ρ)) [verified; one exponent OCR].
- Blade bookkeeping: `C_T=T/(ρn²d⁴)`, `C_P=P/(ρn²d⁵)`, `η=C_T·J/C_P`,
  `J=V/(nd)`; activity factor typically 100–150; stall at high C_T/low J
  where strip theory diverges [verified]. Test anchors: 2.77 m 4-blade,
  J≈0.67–0.89 (RAE tunnel); 0.69 m 4-blade @49 m/s [verified].
- Ducted props: same momentum thrust at same Δp; Airship Industries used
  reversible-pitch ducted props rotating 90° up to ~120° down for vectored
  control [verified]. Stern/tail-cone prop ingests hull boundary layer
  (lower incident V ⇒ lower P/T; re-energises flow, delays separation)
  [verified theory; see §12 for quantified flank/wake velocities].
- Suction-slot BLC claims of 20–40% endurance gain: **speculative, not
  validated** [verified as claim, Ch.5].

### 6.2 Prime movers & fuel (Ch.5, Ch.13)

- SFC order (best→worst): **Diesel < Otto (petrol) < Joule/Brayton (turbine)**;
  peak thermal efficiency ~20% (small) to ~30% (large) [verified].
  Specific weight: turbine lightest, diesel heaviest (Fig.5.17 axis
  ~0–4 kg/SHP ⚠ OCR). **Optimise engine + mission-fuel weight, never bare
  engine weight** (repeated in Ch.9) [verified].
- CODAG lesson (YEZ-2A, 100,000 m³): diesel+turbine beats all-turbine on
  long station-keeping despite heavier install; crossover moves earlier
  with speed/days-on-station (numeric crossover ⚠ OCR-lost) [verified
  qualitatively]. Direct analogue for sizing a cruise-optimised unit +
  boost unit, and for judging solar-electric redundancy (book offers **no**
  solar/battery/fuel-cell propulsion data in Ch.5–9 — grep nil).
- **Fuel burn lightens the craft** → climbs unless trimmed (constant weight
  at fixed T,p). Remedies: ballast/water recovery (§7), or fuel of air-like
  density displaced by air (Graf Zeppelin propane/H₂ fix) [verified].
  Exhaust-water reballasting: feasible for piston/diesel, penalises all
  engines, very hard with turbines.
- H₂ as fuel: lightest per unit heat but container heavy/large/expensive;
  Lockheed 1011/H₂ study (Table 5.1 ⚠ OCR-garbled): TOW and fuel weight
  down, fuel volume up, L/D down [verified qualitatively]. Book expects
  hydrocarbons to remain the norm. **Repo README's hydrogen-fuel concept is
  NOT endorsed by this source** — keep as a proposal needing its own safety
  case. (H₂ as *lift* gas: no density/permeation/safety treatment in Ch.5–9.)
- Auxiliaries (fans, actuators, cabin, sensors) can exceed propulsion power
  at loiter [verified]. Full energy balance over mission + wind spectrum
  required. Generator sizing factors [verified, Ch.10]: 2.3 kg/kVA at low
  power → 0.875 kg/kVA at 350+ kVA; cable 1.2–1.6 kg/kVA; gondola wiring
  ~5.5 kg/m; switchgear 90 kg (small)–350 kg (large). Military surveillance
  at low speed may devote **>65% of total power to electricity** [Ch.13].
  Civil worked example assumes 10 kW mission electrical load [Ch.13].

### 6.3 The performance sizing method (Ch.13) — implement this logic

```
usable_fuel ≈ max_takeoff_heaviness + max_landing_lightness   [kg, magnitudes]
```

- Takeoff heaviness limited by single-engine climb at the critical point,
  structural max heaviness, field length. Landing lightness = max still
  controllable by an average pilot. Water recovery (piston only) extends
  usable fuel 1:1 against burn; He dump is emergency-only.
- **Sizing cross-plot:** (a) volume vs fuel weight *available*
  (gas lift − fixed ship weight incl. mission/crew/consumables, at cruise
  altitude/climate) crossed with (b) fuel weight *required* (drag +
  ηp + SFC curves). Intersection = size; 3 points enough for a first
  estimate [verified]. Payload is set by gas lift at cruise altitude, not
  field length (except very short fields) — fix altitude/temperature/
  payload/profile *early*, changes drive volume strongly.
- If fuel is certified dumpable as ballast: `max takeoff heaviness ≤
  min(structural, 0.8×fuel onboard + other disposable ballast)`
  [verified, licensing-dependent — not a default].
- ⚠ Weight-growth pitfall: inexperienced builders' ships up to **30% over
  design empty weight**, wiping out fuel + payload [verified]. Repo's
  ≥20% contingency / 25% target is necessary but not sufficient without
  systems-weight discipline.
- Volumetric tolerance ≤+2%; manufacture +2% volume for lift guarantees
  [verified]. Fixed fill ⇒ gas lift constant up to pressure height
  (except purity/superheat).
- Wind: schedule on 90th-percentile headwinds for airlines; airships
  "cannot" — they operate opportunistically ("fly the isobars";
  racetrack patrol barely affected, passage-making strongly affected)
  [verified]. London 5,000 ft scalar winds (USWB TP41, 1961): median
  >26 kt winter / 19 kt summer; 90th percentile 48/33 kt [dated reference
  climatology]. ⚠ Fig.13.6 axes and Table 13.1 kg-lift values are OCR-lost.
- No Breguet equation (0 hits). Range/endurance must be **integrated**
  step-by-step: `P_shaft = D·V/ηp + P_offtake`, `ṁf = SFC(P)·P_shaft`,
  heaviness evolves with burn minus recovered water, `V_ground = TAS −
  headwind`, until fuel/heaviness-lightness/pressure-height limits bind.
  ⚠ Game endurance is currently energy-only (`physics.ts:150-154`) — add
  the heaviness/lightness budget as a second, often binding, limit.

---

## 7. Materials (Ch.6) — for `materials_catalogue/`

Laminate concept [verified]: tailored stack of load-bearing scrim/fabric +
gas-barrier film + weathering film, bonded (e.g. Hytrel). Coated fabrics are
the alternative; behaviour is system-level (not derivable from constituents
alone). Desirable skin: strength-to-weight, tear resistance, low He
permeability, UV/temp/humidity resistance, creep-resistant joints.
Uniaxial strength alone is a poor predictor — biaxial, nonlinear,
anisotropic data required [verified caution].

### 7.1 Verified service/prototype laminates

| Material | Areal density | Breaking strength (uniaxial) | Notes |
|---|---:|---:|---|
| Cotton/rubber 3-ply (historical) | 650 g/m² | ~0.7 kN/50 mm | Short life; limited non-rigids to ~8,500 m³ |
| Polyester/neoprene 2-ply (GZ-20) | **370 g/m²** | ~1.45 kN/50 mm ⚠ ("145kKN" OCR) | Lightest then-service fabric |
| Polyester/neoprene 2-ply (ZPG-3W, 42,500 m³) | ≤560 g/m² | 2.8 kN/50 mm warp | Moderate weatherability, repainting |
| Polyester + PU spread-coat + PVDC (Saran) barrier | 370–400 g/m² | 1.85 kN/50 mm | PU degrades in hot/humid tropics |
| **Dacron + Mylar (PET) + Tedlar (PVF) trilaminate, Hytrel bond (YEZ-2A, 70,800 m³)** | **440 g/m²** | **5.25 kN/50 mm** | Benchmark laminate |
| Derivative laminate [projection, not service] | ~1,000 g/m² | ~14 kN/50 mm | Claimed to enable 1.1M m³ non-rigid (Munk) — do not cite as data |

### 7.2 Barrier, life, fibres [verified]

- **Helium permeation:** Tedlar/Mylar/Dacron/Hytrel trilaminate measured
  **0.99 L/m²/day/atm** (1.14 predicted). 411,000 ft³ aerostat: lift loss
  12 lb/day calc. vs 14–16 lb/day measured ⇒ modern He loss ≈ permeation,
  not hardware leaks. Use as catalogue anchor (~5–7 kg lift/day at that
  size; scales with area × Δp). Ch.13's "<2 L/m²/day" style rule-of-thumb
  framing is consistent.
- **Weathering life (life-cycle driver):** neoprene ~3 yr (frequent
  repaint), polyurethane ~5 yr, **PVF/Tedlar laminate 15–20 yr,
  ~zero maintenance**. Tedlar ≈ inert to acids/alkalis/solvents, best
  actinic resistance.
- Films/coatings (Tables 6.3–6.4 ⚠ partly OCR): Hypalon (CSPE) SG 1.12–1.28,
  excellent weathering; Hytrel SG 1.17–1.25 excellent; PU SG 1.05–1.30 good
  (with additives); PVC SG 1.20–1.35; natural rubber poor. **Film
  tensile/permeability columns are garbled — do not populate the catalogue
  from Table 6.4 OCR.**
- Fibres (Table 6.1): tensile GPa — cotton 0.4–0.55, nylon 0.8, polyester
  (Dacron/Terylene) 1.0. Polyester preferred (higher modulus; nylon absorbs
  ~4% water by weight). **Aramids (Kevlar 29/49): stiff, UV-sensitive, and
  cannot redistribute stress concentrations ⇒ catastrophic tear risk** —
  book verdict: viable only once that is solved [verified]. HPPE
  (Spectra/Dyneema): "too new" in 1999, no long-term data [dated].
  **Vectran: absent from the book** (grep nil) — catalogue entries for
  Vectran/modern UHMWPE need external datasheets + biaxial/tear testing.
- Ballonet skin: flex/abrasion-proof without permeability rise, low weight.

---

## 8. Structures (Ch.7) & weight estimates (Ch.9)

### 8.1 Taxonomy [verified]

- **Rigid:** skeletal frame carries bending; separate gas cells inside;
  doped outer cover.
- **Non-rigid (blimp):** pressure-stabilised membrane only.
- **Semi-rigid:** pressurised envelope + full-length keel lattice sharing
  bending/shape. (Metal-clad ZMC-2 noted as rigid exception; hybrids
  explicitly not covered in Ch.7.)

### 8.2 Pressure rigidity (non-rigid/semi-rigid sizing)

- Fabric "stress" is tension per unit width `f·t` (thickness idealised).
  Hoop tension: **`f_θ·t = p·r = pD/2`** [verified]. Longitudinal membrane
  tension must stay ≥0 under max bending moment (+ thrust penalty).
- Min superpressure (avoid kink): `p_min ≈ 2M/(πr³) + T/(πr²)`;
  wrinkling moment `M_w ≈ ½πpr³` [**⚠ OCR symbols reconstructed**].
  A kinked envelope usually pops back undamaged on unload — forgiving.
- **No numeric superpressure-vs-speed chart in the book** — only the
  qualitative rule that the nose needs reinforcement if internal pressure
  can't resist flight aerodynamic pressure, else fabric is oversized/heavy
  [verified]. Game/design rule (ours, labelled as reconstruction):
  `p_super ≥ max(p_min,bending, Δp_nose ~ q_flight) + margin`.
- Superpressure defined at the lowest element of the largest section,
  maintained by ballonet air varying with altitude/temperature.
- Load factors are low: max incremental ~**0.75 g vertical, 0.5 g
  side/longitudinal** (gust/manoeuvre) [verified]. Shear into the envelope
  ≲10% of tensile strength to avoid wrinkling. Ballonet slosh in a dive
  shifts gas aft → CB aft → deepens dive (fore/aft transfer trims CB but
  only near ground). Nose/bow cap typically 10–15% of envelope diameter.

### 8.3 Weight definitions & allowances (Ch.9)

Ch.9 **explicitly gives no statistical sizing regressions** — component
allowances only [verified]. Definitions: MEW/MSEW (structure+powerplant+
systems; fluids in closed systems only), BEW/BSEW (+ standard items incl.
unusable fuel, fixed ballast). Gross weight includes enclosed gases.

| Item | Allowance |
|---|---:|
| Envelope fabric, net (incl. seams/patches) | **0.35–0.52 kg/m²**, rising with volume |
| Ballonet fabric | 0.275–0.305 kg/m² (larger ⇒ lighter) |
| Ballonet airlines | 2–3% of envelope-fabric weight |
| Catenary curtains | 9–14% |
| Patches/reinforcement | 2–5% |
| Suspension system | 10–13 kg per 1,000 m³ |
| Nose group | 17–21 kg per 1,000 m³ (higher for small) |
| "Others" + contingency | 5% of hull subtotal + 3–5% contingency |
| Access | 10–15 kg (<1% hull, small civil) to ~300 kg (~3%, large military) |
| Tail/fin structure | survey 4.9–5.4 kg/m²; guidance 4.9 (small low-perf) / 5.9 (5,000–20,000 m³ higher-perf) / 5.6 (large) kg/m² |
| Cabin/gondola structure | ~10.5–11 kg/m² of cabin cross-section (roughly constant, <30 to >350 m³) |

Sensitivity example [verified]: +0.5 kg/m² on a 10,000 m³ ship ⇒ +70 kg
tail, +1,700 kg·m, **~125 kg total with nose ballast** (tail errors roughly
double). ⚠ Tables 9.1–9.3 (10,000 & 70,800 m³ breakdowns, % splits) and the
area Eq.9.1 exponent are **OCR-lost — do not cite fractions from them**.
Classic trap [verified]: integrate envelope area with arc length `ds`, not
axial `dx` (underestimates).

Balance: gondola CG below CB; variable masses (fuel/ballast/crew) in the
gondola. CB/CG prediction error may force counterweight **up to 2.5% of gas
lift** [verified]. Compensating ballast ~**15% of gas lift** [verified].
Prefer statically heavy for control; emergency = dump water ballast, last
resort vent He. Book's endurance aphorism: endurance = takeoff heaviness −
landing lightness budget (see §6.3).

---

## 9. Systems, ground handling, piloting (Ch.10–12)

### 9.1 Systems (Ch.10)

- **Ballonet/pressure:** capacity from density ratio SL→max PH (§3.4);
  size/rate from PH + climb/dive rate. ≥2 ballonets (fwd/aft trim) or centre
  pannier pair near CG (trim-free). Single ballonet only on small ships.
  Emergency power must include ballonet fans. Superpressure is the primary
  sensed parameter (manometers in inches of water).
- **Ballast — three jobs:** (1) offset as-built imbalance (worked example:
  50 kg tail-overweight @30 m ⇒ ~55 kg nose ballast @27 m — dead weight);
  (2) hold required heaviness instead of venting He (example 700 kg light);
  (3) **emergency heaviness reduction** (e.g. engine loss) — jettisonable
  ballast required if fuel dump unacceptable. Prefer **water** for routine
  jettison, shot only for emergency. Budget tanks, sensors, freeze heaters,
  transfer, jettison trajectory; stow near payload/CG. ⚠ Electric
  actuation carries cable mass + lightning-braiding penalty.
- **Water recovery:** exhaust condensation ≈ fuel burned (piston/diesel).
  Sentinel 5000 point: 5,000 ft, 77 °F, 30% RH, diesel fuel:air 35:1,
  exhaust 680 °F ⇒ water ≈ fuel mass [verified]. Varies with fuel
  H-content, altitude, humidity. ⚠ **Turbines: insufficient recovery** —
  piston-engine feature only. In-flight refuelling releases water ballast
  1:1 as fuel is taken on.
- **Vectored thrust mass:** 4–6% of propulsion-system weight; 0.12–0.16 kg
  per kg of vectored propulsor. Transmission 0.14–0.20 kg/hp simple,
  0.25–0.30 kg/hp with accessories [verified]. Most successful arrangement
  = vector the main propulsors (swivel duct+prop, or rotate whole
  engine+prop). Separate low-speed control thrusters proposed but unproven
  (thrust needed ≫ cruise thrust).
- Electrical: see §6.2 factors. ⚠ Table 10.1 (Sentinel kVA) OCR-garbled.

### 9.2 Ground handling & mooring (Ch.11)

- Loads = inertia (controllable) + steady wind (predictable) + turbulence/
  gusts (dominant, random). Design to a probabilistic severe case, not
  "every conceivable gust". ⚠ Eq.11.2–11.8 symbols OCR-garbled — use
  standard ΣF=0, ΣM_CG=0 in the game, don't transcribe book symbols.
- **Single-point nose mooring:** weathercocks into wind (steady side force
  eliminated); gust cross-components during re-alignment still peak; needs
  near-zero lift at the mast. Multi-point/two-tether: large gust loads.
  High mast prevents ground strike but is substantial and hampers loading;
  low/mobile masts suit small non-rigids.
- **Operating limit 25 kt (12.9 m/s)** [Ch.12, Airship Industries]. Twin
  single-engine max speed should exceed max operating wind unless losing
  the ship on one failure downwind is accepted. ⚠ **No handling-crew
  numbers in the book** (grep nil) — source crew sizing elsewhere; do not
  invent from this source for `checklist.md` T3.5.
- Historical survival ≠ limit: floating-mast "Mayfly" >40 mph; R33 at
  Pulham rode 55 mph gusts over 96 days (crew aboard) [verified anecdotes,
  rigid-ship mast survival — not modern handling limits].
- Size scaling [verified]: mass ∝L³, aero force ∝L², disturbing moment
  ∝mass; response rate ∝M^(−2/3); restoring moment ∝M^(5/3), restoring
  force ∝M^(4/3); cruise power at fixed speed ∝M^(2/3). Include virtual
  mass in inertia. Future: automated mast capture at near-zero relative
  speed; book dismisses many proposals as impractical.

### 9.3 Piloting (Ch.12)

- **Static heaviness/lightness** = deviation from neutral buoyancy (kg).
  Normally flown slightly heavy (easier landing). Equilibrium gives best
  headway; off-equilibrium needs incidence ⇒ drag. Sources: requested
  ballast, disposable payload/fuel, weather (moisture, superheat loss).
- **Superheat:** ~+1% lift per 3 °C; typical 6–8 °C (N. Europe), 10–12 °C
  (N. America); falls 6–10 °C when cloud crosses the sun or breeze springs
  up; slightly negative at night [verified]. Plan superheat at takeoff/
  en-route/landing; overnight trips may need He valving to land within
  lightness limits.
- **Rain (scale with area — do not copy kg):** Skyship 600 heavy rain at
  mast +600 kg → 400 kg after rain stops → 150 kg after blow-off; in flight
  +250 kg heavy / +100–150 kg moderate [verified example]. Mechanisms:
  water mass, evaporative cooling killing superheat, drop impact.
- **Vectored-thrust piloting:** ranges +70°/−45° or +120°/−90° (up
  positive). >90°, ideally 120°, needed at calm/extreme heaviness to
  retard or arrest descent without forward acceleration. Takeoff trade:
  <45° ⇒ nose-up on power, slow liftoff, sinks on single-engine failure;
  >45° ⇒ clean liftoff but nose drops; return to horizontal ~22 kt
  (Airship Industries). Ground manoeuvring: vectoring generally *not* used;
  gust recovery = ~15° up-vector + downwind power. Incorrect vectoring
  *increases* workload.
- **Pressure height operations:** beyond PH, He vents on ascent; no
  ballonet trim available ⇒ higher workload, strict altitude-keeping.
- **Free ballooning** (total propulsion failure): preserve envelope
  pressure, dump ballast/gas to near-neutral, attempt restart, select
  altitude for wind/terrain, plan drift landing (drifts side-on).
  Superheat initially *rises* (no airflow cooling) then fluctuates.
  Game failure mode: TAS→wind drift, heaviness→neutral via ballast dump.
- Book-typical cruise ~35 kt; a 2–3 kt wind-component change can
  double/halve ground speed. ⚠ Tables 12.1/12.2 OCR-garbled.

---

## 10. Improvements & unconventional designs (Ch.14–15)

### 10.1 Improvement verdicts (Ch.14) — mostly "no", with numbers

- **Buoyancy by gas pressurisation:** strengthening the envelope for even a
  small differential eats the gain — weight penalty "prohibits any
  significant degree" of control (assumptions: disposable lift ≈0.3·L₀,
  normal Δp ≈0.01 atm) [verified verdict].
- **Heating ballonet air** with exhaust heat: needs air ≥2× gas superheat;
  effectiveness falls as ballonet volume shrinks with altitude and at low
  speed [verified]. **Compressed-air storage:** bare tubing 5,356 kg →
  ≥6 t installed ≈30–40% of disposable lift; volumes enormous (≈700 m of
  1 m-dia tubing in one case) [verified example; ⚠ Table 14.2 subscripts lost].
- **Boundary-layer control:** transition near nose; thickness grows aft of
  ~40% length. Whole-hull laminar suction (Boeing Vertol 1975, 85,000 m³):
  bare-hull drag −85%, total −65%, but installed-power ratio 6.56 @93 km/h,
  1.59 @186 km/h, 0.55 @372 km/h ⇒ **breakeven ≈240 km/h**; mass ≈½ gross
  lift [verified numbers, 1975 hardware]. Tail-only energisation: 15–25%
  power saving, aft-structure/CG penalties.
- **Stern propulsion:** flank flow up to ~10% faster than V; wake mean flow
  10–15% less. Model assumptions: flank effective 1.05V, stern ≈0.9V at
  ⅔ radius, disc loading 40 N/m², wake dia ≈0.2·Q^(1/3) ⚠ exponent OCR,
  stern prop = 80% wake dia. Real but diameter-constrained gain.
- **Lenticular:** bare hull pitch-unstable above a very low critical speed
  (CP near leading edge); stabiliser fixes cost structure/gust loads (worked
  case: 10° gust ⇒ ~28 t wing load, ~2.8 g total vs ~⅓ for conventional hull
  of equal volume); drag higher (surface/volume 1.3–1.5× conventional +
  separation mechanism) [verified example; ⚠ t/D garbled].

### 10.2 Unconventional taxonomy (Ch.15)

Shape (ellipsoidal, dart, deltoid, flat-body, lenticular, multi-balloon/
multi-hull, spherical, toroidal, winged-hull) × lift (aerostatic /
lift-augmented / hybrid) × power (petroleum, electrical, human, H₂,
microwave, nuclear, solar) × structure (non-rigid, rigid, metal-clad,
pressurised tube, monocoque, semi-rigid) × gas (He, H₂ mainly pre-WWII,
hot air, methane) × manned/unmanned, low/high altitude [verified Table 15.1].

Rules [verified]: sphere minimises surface per volume but the streamlined
hull beats lenticular/multi-hull on area-for-volume; non-spherical shapes
should use circular-arc sections to limit membrane stress; drag ∝V² keeps
most studies <40 m/s (144 km/h) — low power demand is what makes
solar/human/microwave conceivable at all.

- **Dynastat** = STOL aeroplane+airship hybrid (transport); **rotastat** =
  VTOL helicopter+airship hybrid (slow/short-range flying crane). Both
  eliminate ballast exchange, improve ground handling/load exchange, smaller
  for same payload — at the price of powered-lift complexity. Flat-body/
  winged/deltoid variants buy aero lift and easier crosswind mooring/lower
  hangars but are structurally less efficient.
- **HALROP dart** (Onda): long tail boom optimising high-wind stratospheric
  station-keeping at the expense of manoeuvrability/circling — the book's
  stratospheric answer is a *different shape*, not a scaled blimp.
  Lenticular big-studies (CNRS Pegasus 300 m dia, 21 km unmanned; Titan
  235 m) and rotating-hull (Magnus) craft noted; rotating hull converts
  axial gusts into vertical lift fluctuations [verified].
- Small solar craft data [verified]: LOTTE-3 — 15.6 m, 109 m³, ≤20 kg
  payload, 45 km/h max, Si cells 15% over 6×1.17 m², ≈10% of incident
  direct irradiation to propulsive output, 800 W motor (1.5 kW short-term),
  NiCd 6×180 Wh. HALROP-20 — 20 m, 181 m³, 36 panels, NiZn; full-scale
  HALROP >200 m, 20 t buoyancy, regenerative fuel cells ≈5 t for night.

---

## 11. Solar power (Ch.16) — [dated] numbers, durable physics

Flux [verified]: top-of-atmosphere ≈1,353 W/m² (modern 1,361 — immaterial);
clear-sky sea-level direct peak ≈956 W/m² @ air mass 1 (≈800 polluted);
~30% atmospheric attenuation; ~1,000 W/m² assumed at 1,000 m solar noon in
the worked example. Diffuse >200 W/m² common in summer broken cloud (to
400); ≈60% of UK annual radiation is diffuse. Albedo: desert sand 0.4,
cloud to 0.9.

Formulas [verified forms; ⚠ Meinel/exponent details OCR-partial — do not
implement blind]: air mass `m=1/sin A` (solar altitude A ≳20°); clear-sky
direct flux exponential in air mass (D₀=1.353 kW/m²); altitude correction
≈0.14/km first few km; projected-area ratio `f_min=1/n` (n=L/D);
`g=A_p/A_w` (for n=3.48, g ranges 8.8–30.8%); direct energy `E_p=D·A_p`;
total `E_t=E_p+E_s`; efficiency chain
`η_t=η_pack·η_cell·η_elec·η_drive·η_prop`; `P=E_t·η_t`; cube law
`P∝C_D·ρ·A_w·V³` ⇒ `V∝(P/(C_DρA_w))^(1/3)`. Onboard computer continuously
splits power between propulsion and storage [architecture still sound].

**Worked Sunship [verified]:** 80 m × 23 m (n=3.48), V≈22,000 m³, wetted
4,677 m². Max direct `E_p`=1,445 kW; max scattered `E_s`=1,169 kW;
`E_t`=2,614 kW. 15% cells, chain 85%×90%×98%×70% ⇒ `η_t=7.9%` ⇒
P_max=205 kW ⇒ **V≈101 km/h** (direct-only 83 km/h). Theoretical 66% cells
⇒ η_t=47.5% ⇒ 184 km/h (direct-only 151). Sensitivity: doubling power
⇒ +27% speed; halving ⇒ −20%.

[dated] 1999 cell/storage state: mono-Si 10–16% (theoretical ≈25%); a-Si
≈7%/11%/3% layered; multi-layer theoretical 66% (still theoretical).
Batteries 40 Wh/kg (lead-acid) to 500 Wh/kg (Al-air prospective), ≤80%
round-trip. Table 16.5 per 200 kWh: fuel cell 133 kg vs NaS battery
1,333 kg vs Kevlar flywheel 2,632 kg (⚠ one fuel-cell unit prints
"Wh/cm³" — corrupted). **Rerun all Ch.16 sizing with current flexible-cell
(~20–24% production) and Li-ion-class storage data before any repo use**;
the qualitative lesson (night/cloud storage mass drives the design;
cube-law forgives transients) stands.

Implication for Scope-B (stratospheric, `checklist.md` §1.1): flux gain to
~1,353 W/m² aloft is real but bought with volume (Ch.17: −25% lift volume
@10,000 ft, −50% @20,000 ft sea-level takeoff), weak aero control, and
night-storage mass. The book's stratospheric shapes are HALROP-dart /
lenticular studies, and its realistic solar speed (~101 km/h) sits far
below the repo's discarded "30 km + 50 m/s" combination — consistent with
the checklist's own Scope-A/B split.

---

## 12. Roles, economics & design synthesis (Ch.17–18)

- **Thesis [verified]:** airships are viable only in roles that *require*
  their unique attributes and are uneconomic for fixed-wing aircraft.
  Lift-augmentation categories: A = none (pure aerostatic; ground-interface
  accidents dominate; civil certification likely ≲25 kt wind; manual-handling
  economics suggest ≲5,000 m³), B = partial (vectored thrust; modest
  complexity, preserves extreme patrol endurance, largely removes Cat-A
  accident mode; ballast exchange still needed outside the design
  heaviness/lightness band), C = total powered lift (gas carries empty
  weight only; complexity justified only for crane-lift roles).
- Attributes [verified]: endurance 24 h normal / 50 h favourable (Coastal
  class, Skyship 600); cruise 25–35 kt, max 55–80 kt size-dependent.
  Altitude penalty: SL takeoff operating at 10,000 ft loses ≈25% of lift
  volume; at 20,000 ft ≈50%. Flight DOC is very low but escalates rapidly
  with manual/mobile ground handling. Scheduled passenger/freight undermined
  by mooring infrastructure cost per ship, "downwind pile-up", and one-way
  freight ballast problems; viable niches are low-infrastructure regions
  (tundra, archipelagos) where endurance can "wait out" weather. Roles:
  passenger, freight, crane, promotional/camera/sightseeing, survey,
  police/customs.
- **Design synthesis method [verified, Ch.18]:** requirements → thumbprint
  plot → baseline layout → carpet plots (parameters vs takeoff gross
  weight/lift, read at constant performance/weight/cost) → sensitivities →
  operational (off-design) trades → iteration. Weight/drag/power/propeller
  sizing is explicitly iterative; disciplines interdepend cyclically.
  **No single numeric baseline airship is documented** — the worked example
  is an AEW radar trade (frequency UHF vs L/S driven by power/aperture;
  low-RCS overland detection/ECM; prime power/weight/cost/complexity) with
  ⚠ figure axes unreliable. DOC dominated by **utilisation** ahead of
  flyaway price, crew, maintenance, helium.
- Technology trends [verified, NASA 1970s comparisons]: 1930s→1970s SOTA at
  50 kt cruise: empty weight −20 to −30% for given volume (envelope
  materials); at 100 kt: ≈+30% from higher aerodynamic loading. [dated —
  pre-Zeppelin NT, pre-modern hybrids.]

---

## 13. ⚠ OCR-unreliable — do NOT use numerically without the printed book

Tables 2.1 (pressure-height rows), 3.1/3.2 (Cd grids), 3.4 (tail drag),
3.5 (ellipsoid added-mass factors), 5.1 (Lockheed H₂ study), Fig.5.17
(engine kg/SHP axis), Fig.5.18/5.19 (CODAG crossover, H₂ fuel chart),
6.2 (fibre table), 6.4 (film tensile/permeability), 9.1/9.2/9.3 (weight
breakdowns/splits), Eq.9.1 (envelope area exponent), Table 10.1 (Sentinel
kVA), Eq.10.1 (Burgess ballonet rate), Eqs.11.2–11.8 symbols, Tables
12.1/12.2 (wind/fuel), Table 13.1 (kg lift/1,000 m³ values), Fig.13.6
(range vs ground speed axes), Table 14.2 subscripts, Ch.16 Meinel-formula
constants/altitude-correction detail, Fig.18.x axes (AEW trade, trends
beyond the two verified percentages). Also garbled: Eq.3.4 skin/form
coefficients, Eq.3.6/3.7 roughness exponents, Eq.7.4/7.5 symbols
(reconstructed in §8.2 — treat as ours), Ch.5 hover exponent (Eq.5.15).

**Missing from the book entirely** (grep nil — source elsewhere, don't
attribute): fin-area sizing rule; handling-crew numbers; propeller
advance-ratio charts (only C_T/C_P/J definitions + two test anchors);
Breguet-type range equation; explicit ballonet-% rule (derived in §3.4);
H₂ lift-gas density/permeation/safety data; Vectran data; any
solar/battery/fuel-cell propulsion sizing in Ch.5–9.

---

## 14. Conflicts / tensions with current repo assumptions

| # | Repo assumption | Book evidence | Suggested resolution |
|---:|---|---|---|
| 1 | Cruise 30–40 m/s (Scope-A) | Book-typical cruise 25–35 kt (13–18 m/s); power ∝V³ (Ch.12–13, 15) | Keep 30–40 m/s only as an explicit, sized requirement — it is ~2× book cruise speed ⇒ ~8× power at equal Cd/size. Call the cost out in the mission brief. |
| 2 | `propEfficiency=0.75` default (`game/src/data.ts:368`) | Ceiling 65–70% geared cruise prop (Ch.13) | Cap default at 0.65, warn >0.70. |
| 3 | `ballonetFraction=0.25` default; `<0.08` warning (`physics.ts:215`) | f=0.25 ⇒ PH≈2.9 km; f_req(4 km)≈33%, f_req(6 km)≈46% > typical max 40% | Compute `f_req(cruise+305 m)` and `f_req(maxAlt)`; warn when slider < required. Reconcile 6 km max-altitude with venting allowance. |
| 4 | Cd base 0.021 + flat penalties (`physics.ts:130-134`) | Hull-only ~0.017, full ship ~0.032 high-Re; gondola by frontal area (×local q) | Split into component budget; scale gondola term by frontal-area ratio; add low-Re/finish rise. Current numbers are the right order as a *total*, not as hull+penalties. |
| 5 | Fineness penalty quadratic about 5 (`physics.ts:130`) | Flat optimum 4.6 (CdS) – 5.5 (CdVol); 3.9 costs little | Broaden/flatten the penalty; centre ~5 is fine, curvature is too tight. |
| 6 | Hydrogen as engine fuel (README scope) | H₂ fuel: container penalties, hydrocarbons expected to remain norm; turbines can't do water recovery (Ch.5, 10, 13) | Keep as proposal only; requires own safety/volume case + prime-mover choice (piston if water recovery is claimed). Not book-endorsed. |
| 7 | Lift margin 20% min / 25% target (checklist) | Builders' empty-weight growth up to 30% observed (Ch.13) | Keep margin, add explicit empty-weight-growth sensitivity (e.g. +30% case) to mass-budget review. |
| 8 | Endurance = energy/fuel only (game) | Usable fuel = heaviness+lightness; ballast ~15% of lift (Ch.9, 13) | Add heaviness/lightness state to flight model (§15). |
| 9 | Solar-electric redundancy (README) | Architecture endorsed (Ch.16), all 1999 numbers [dated] (§11) | Rerun Sunship sizing with modern cell/storage data before quoting speeds/masses. |

---

## 15. Action backlog for this repo (agent tasks, in dependency order)

### `airship-equation.md`
- [ ] Add terminology map (§3.1) and ISA formulas (§3.3); add `I₀`/PH sizing
  with the *general* Eq.2.6 form (remove any hard-coded `W₀=0.5·Lg₀`).
- [ ] Add superheat sensitivity (+1%/3 °C), hot-day PH reduction, and the
  6 km ballonet conflict (46% > 40% typical).
- [ ] Add Δp mass driver (`Δp=A+B·V²`, hoop `pD/2`) as the envelope-mass
  limiter that caps the L³-vs-L² scaling argument (already gestured at in §4).

### `checklist.md`
- [ ] **T1.5:** size gas volume at cruise density with chosen `I₀`; require
  ballonet % derived from max cruise altitude + hot-day margin; PH =
  cruise + 305 m.
- [ ] **T1.6:** add fuel-burn buoyancy management for the 2,000 km leg
  (ballast / water recovery if piston / trim); add CB/CG counterweight
  allowance ≤2.5% of lift; add +30% empty-growth sensitivity case.
- [ ] **T1.3/T2.2:** split CdVol≤0.05 into component budget (hull/tail/
  gondola-by-frontal-area/propulsion/gear) with Reynolds correction.
- [ ] **T3.5:** use 25 kt (12.9 m/s) handling limit + nose-mast
  weathercocking; crew numbers from a non-book source (flagged gap).
- [ ] **T3.1/T5.4:** add heaviness/lightness budget, vector ranges
  (+70/−45 or +120/−90), superheat/rain scenarios, free-ballooning
  failure case.

### `game/` (`src/physics.ts`, `src/data.ts`, `src/types.ts`)
- [ ] Ballonet: replace flat `<0.08` warning with computed
  `f_req(cruise+300 m)` / `f_req(maxAlt)` (`types.ts:22` field exists).
- [ ] Propulsion: cap `propEfficiency` default 0.65, warn >0.70
  (`data.ts:368`); add `electricalLoadKw` (start 10 kW civil example) with
  its own SFC/energy budget; longer-term: part-power SFC curve, C_T/C_P/J
  prop map with low-J stall.
- [ ] Drag: flatten fineness penalty (flat optimum 4.6–5.5); scale gondola
  penalty by frontal area (0.18 as-built anchor); add Re/finish rise.
- [ ] Flight model: add transverse added mass (`m+k₂ρV`, k₂≈0.8–1 slender;
  axial k₁≪k₂ — compute ellipsoid factors externally, Table 3.5 is
  image-lost); replace monotonic fin score with separate static
  (fin vs Munk hull), damping, control-power terms capped at flap stall
  ~0.3 rad; hover = thrust-vector only.
- [ ] Mission/endurance: integrate step-by-step (no Breguet) with
  heaviness/lightness limits (`maxHeavinessKg`, `maxLightnessKg`,
  `disposableBallastKg` — new fields), superheat diurnal modifier,
  rain heaviness (scaled by area, not Skyship kg), wind ≥12.9 m/s
  handling fail gate, free-balloon drift on total power loss.
- [ ] Design traps as scored negatives: gas pressurisation, compressed-air
  ballast, whole-hull BLC below ~240 km/h (§10.1); lenticular drag/
  pitch-instability/gust penalties; stern-prop ~10% inflow benefit with
  diameter cap.

### `materials_catalogue/`
- [ ] Seed envelope entries from §7.1 (370–440 g/m² class, 5.25 kN/50 mm
      trilaminate anchor, He permeation ~1 L/m²/day/atm, PVF 15–20 yr life);
      installed areal density 0.35–0.52 kg/m² by volume (Ch.9).
- [ ] Store **finished** areal density at design Δp (film+fabric+coatings+
  seams+load tapes) and Δp capability — Ch.2–4 give no material numbers;
  catalogue values must come from suppliers.
- [ ] Mark Kevlar/Vectran/UHMWPE **[not book-verified]** pending
      datasheets + biaxial/tear/stress-concentration testing (aramid
      tear warning, §7.2).

### Pitch/economics (`PITCHDECK.md`)
- [ ] Lead with Hillsdon's niche thesis + Wilson's utilisation-dominated
  DOC: sell endurance, remote/low-infrastructure operation, station-keeping
  — not scheduled freight/passenger productivity. Model ground-handling/
  mooring cost as first-order.

---

## 16. Provenance & limits of this extraction

- Extracted by keyword-context grep over `library/Airship_Technology.txt`
  (chapter slices Ch.1–4 @13k–188k, Ch.5–9 @188k–483k, Ch.10–13 @483k–692k,
  Ch.14–18 @692k–end), cross-checked anchors (5,010 m PH ↔ ISA derivation;
  Sunship power chain; Skyship-500 drag build-up).
- OCR loses subscripts/superscripts and many tables are image-only (§13).
  Every number above is tagged [verified]/[derived]/⚠/[dated] accordingly;
  [derived] values were recomputed from [verified] inputs (ISA exponent
  `g₀/(R·lapse)=5.256`; ballonet table; lift-at-altitude; Cd conversion
  factors) and are reproducible from §3.3.
- The book is a 1999 state-of-the-art survey (Wilson's trends stop at
  1970s NASA comparisons; solar/storage and materials data predate modern
  cells, Li-ion, Vectran/UHMWPE service experience, Zeppelin NT and modern
  hybrids). Use its physics and method; re-verify its component data.
- This file summarises a copyrighted work for internal project use; it does
  not reproduce the text. For design-critical values, consult the printed
  book (Cambridge UP, ISBN 0-521-43074-7) directly.
