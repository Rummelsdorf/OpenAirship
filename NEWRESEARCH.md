# NEWRESEARCH.md — Open Airship research extraction

Research notes extracted from [`library/txts/`](library/txts/) on 2026-12-20.

**Scope.** 58 OCR'd texts were present. The three copies of *Airship Technology*
(Khoury & Gillett 1999, the 2007 Chinese edition, and the duplicate
`Airship_Technology.txt`) were skipped because the repo already carries the
curated extraction in [`library/Airship_Technology.md`](library/Airship_Technology.md).
The remaining 55 papers, journals and reviews were read in six themed batches;
every finding below cites its exact source file. Two bionic-design entries were
byte-identical duplicates and are treated as one paper.

**Caveat.** The sources are OCR output with mangled tables and symbols. Numbers
are worth re-checking against the original scan before they enter `data.ts`,
the materials catalogue or any engineering document. Conflicts between sources
are recorded in §8 rather than silently resolved.

---

## 0. Highest-value takeaways for this repository (synthesis)

Grouped by where they could change something we do; details and sources are in
the numbered sections.

**Aerodynamics and the drag budget**
- The 1930 R 100 analysis splits total resistance into hull 69%, engine cars
  23%, fins 8%. The game's drag budget has hull + tail + gondola but **no
  separate engine-car term** (§5, Wallis 1930).
- A power egg tested alone is ~0.2% of resistance, but attached to the hull it
  adds 6–10% depending on position; the three R 100 cars added 18%. Fin drag
  changed by 81% when a fin was moved only 18 ft fore/aft (§5).
- Tail fins roughly **triple** the bare hull's lift at the same incidence
  (lift carry-over onto the hull). The bare hull is pitch-unstable; with
  tailplanes it is stable only above about 7° incidence; fin stall starts
  above 25° (§2, LOTTE).
- Towing-tank data: appendages add ~30% to bare-hull drag; laminar separation
  moves aft with Reynolds number; yaw moment is statically unstable at every
  measured yaw angle (§2).
- Historical hull resistance coefficients are ~0.007–0.012 (R 33 0.012,
  R 100 0.0068, R 101 bare hull 0.00725, total 0.01156) versus the game's
  `hullBaseCdVol` 0.0175 at the optimum. Reference-area conventions differ
  between eras, so this is a **flag to investigate**, not a correction (§5).

**Flight dynamics and control**
- Slender-body added mass with Lamb's factors `k1, k2, k3` is the standard 6-DOF
  formulation, and the added pitch inertia `m̄(l²+d²)/20` in Ashraf 2013 is
  algebraically the same as `m_added·a²/5` used in `game/src/flight.ts` (§1).
- A buoyancy-driven airship can be flown with **no fins or control surfaces**,
  using an internal moving mass plus an air bladder (Wu 2013) (§1).
- Finless hulls must actively cancel the Munk moment with thrusters; fins lose
  authority near zero airspeed (Liesk 2013) (§1).
- Stratospheric airships are extremely sluggish: 1–2 minutes to yaw from 0°
  to 60° (Chen 2019) (§1) — a sanity anchor for our very low yaw-rate feel.
- Rudder actuator limits of ±25° and ±20°/s, and propeller lag of ~5 s
  (Wang 2019), are concrete numbers our control model could adopt (§1).
- LOTTE operations were limited to wind < 4 m/s; the game's handling-wind
  gates and the new calm Level 1 are consistent with real practice (§2).

**Energy and solar**
- Average irradiance: 342/370 W/m² (equinox/solstice) at 4.5 km but
  397/440 W/m² at 20 km (§3).
- Cell option table: a-Si thin film 8% at 120 g/m², single junction 24% at
  253 g/m², triple junction 32% at 345 g/m²; thin-film is only competitive
  below ~14 m/s wind (§3, PV-SIZING-2018).
- The energy system can be 35–60% of total mass for a stratospheric airship;
  storage specific energy (Li-ion 250 Wh/kg, fuel cells 500–1200 Wh/kg)
  dominates the trade (§3).
- Counter-intuitive: going from 24% to 32% cells barely shrinks the airship,
  because the lower-efficiency cells are much lighter per m² (§3).
- "Position-potential" flight: when the battery is full, spend the day's
  surplus flying upwind, then drift back at night (P ∝ v³). It cut ESS mass by
  65% for a 200 km mission radius in the paper's case (§3, ENDURANCE-2020).
- Hybrid buoyancy ratio BR ≈ 0.6–0.7 is appropriate except in winter (§3).

**Materials and structures**
- A 1981 envelope spec for a 5,000 m³ ship: 295 g/m², 135/130 daN per 5 cm,
  He permeability < 5 L/m²/24 h; the 1980 spec: 360 g/m², 185/175 daN,
  1 L/m²/24 h (§4). These are directly comparable to our catalogue's
  bare-laminate areal densities.
- High-altitude laminate review: Zylon 42 g/den, Vectran 23 g/den; a
  Al-Tedlar/Zylon/PU laminate at 157 g/m² and 997 N/cm; strength falls ~14%
  (warp) and ~34% (weft) from −90 °C to +60 °C; humidity, not temperature, is
  the main long-term enemy (§4).
- TPU weathering: −49% breaking stress after 480 h xenon exposure while the
  modulus rose (embrittlement) (§4).
- Inflatable-beam deflection method validated at 7.35% against nonlinear FEM
  (§4).
- Poisson ratio has almost no effect at equal biaxial tension, but a large
  effect (36% displacement) in an inflatable beam (§4).

**Historical engineering practice**
- Engine and fuel economics: petrol engines ~2 lb/bhp vs R 101 diesels
  ~8 lb/bhp; petrol 0.5 vs diesel 0.38 lb/bhp/hr, which determines how much
  hydrogen must be vented per hour (§5, Teed 1929).
- R 101 (1929): 724 ft long, 5M cu ft, ~150 t gross lift, 2,340 hp ahead,
  internal pressure 0–5 lb/ft², a 40-in valve discharging 36,000 cu ft/min at
  2 mm water gauge (§5).
- R 100 (1930): 709 ft, 5.6M cu ft, 160 t gross lift, 4,020 hp, 15 gasbags,
  100 passengers (§5).
- USS Akron (1931): 6.5M cu ft, 180 t gross lift with helium, 99 t tare,
  81 t useful, 8 × 560 hp (§5).
- LZ 129 (1936): 245 m × 41.2 m, 190,000 m³, 16 gasbags, 4 × 800–900 hp
  diesels, ~90,000 L fuel (§5).
- ZMC-2 (1930): the all-metal riveted airship, 149 ft 5 in × 52 ft 8 in,
  empty 9,115 lb, gross lift 12,242 lb at 92% helium (§5).

**History and the R 101 investigation**
- R 101's disposable lift fell from a proposed 86 t to 38.7 t as completed;
  the five diesels delivered 585 bhp each against 650 promised (§6).
- The elevator cable evidence is contested: the inquiry blamed the post-crash
  hydrogen fire, while Lawton (2017) argues from a Mathcad reconstruction that
  the cable broke in flight at full-up elevator (§6).
- The sources disagree on the death toll (abstract "six survivors", text
  "all but eight", inquiry section "seven survivors"; the review says 47 died).
  Any repo statement about R 101 casualties should cite one primary source and
  state its count.

---

## 1. Flight dynamics and control

### wu2013
- 8-DOF model: rigid body (6 DOF) + internal moving mass (2 DOF in a plane below the hull). Actuation is a moving mass (attitude) plus an adjustable internal air bladder (net lift). The craft has **neither rudder nor elevator**; fins only increase aerodynamic force. This contradicts "you need control surfaces to control an airship".
- Added mass and inertia are kept diagonal: `Mf = diag{m11,m22,m33}`, `Jf = diag{m44,m55,m66}`; total `M = ms·I + Mf`, `J = Js + Jf`. This is justified because the inertia of an airship is much more significant than that of an airplane due to its large volume/mass ratio.
- Mass accounting: `m_v = m_s + m̄`, buoyancy `m = ρa∇`, net lift `m0 = m_v − m`; bladder mass is a state: `ṁb = u4`.
- Equations of motion (Newton–Euler): `v̇ = M⁻¹(M v×Ω + F_at + (m0−m̄)g R1ᵀk − u)`, `Ω̇ = J⁻¹(J Ω×Ω + M v×v + M_at − r_p×u)`.
- Aero force scales as `ρa∇^(2/3)V²` (e.g. `Xa = ½ρa∇^(2/3)V²(Cx0+Cxαα²)`, `Za = ½ρa∇^(2/3)V²(Cz0+Czαα)`); aero moments scale as `ρa∇V²` (e.g. `Ma = ½ρa∇V²(Cm0+Cmαα+CmΩ2Ω2)`).
- Table 1: `m̄ = 30 kg`, `ms = 269 kg`, `m1 = 400 kg`, `m3 = 500 kg`, `rp3 = 2 m`, `J = 8000 kg·m²`, `ρa = 1.29 kg/m³`, `∇ = 296 m³`.
- Aero coefficients: `Cx0 = 0.059`, `Cxα = 0.016`, `Cz0 = 0`, `Czα = 1.269`, `Cmα = 0.255`, `CmΩ2 = 0`, `Cm0 = 0`.
- Control: maximal feedback linearization with output `y = φ1 + k·φ2` (total angular momentum about O plus its integral). It is minimum-phase for any `k > 0`; zero dynamics `ζ̇ = −k/(J + (rp1²+rp3²)m̄)·ζ`.
- Tuning: `k = 50`, `λ2 = 2`, `λ1 = 2`, `λ0 = 1`; θ and rp1 settle in about 20 s with no pitch overshoot.
- Actuator demand: peak input rises from 175 N (simplest case) to 220 N (complete model), steady ≈150 N. Ascent/descent is bang-bang net buoyancy of ±340 N.
- Complete-model operating point: `θ = 30°`, `rp1 = −2.7 m`, `v1 = 10.4 m/s`, `v3 = −0.73 m/s`, `α = −4°`, flight-path angle `ξ = 34°`.

### ashraf2013
- 6-DOF non-rigid airship model adapted from an ROV model: `M·[u̇ v̇ ẇ ṗ q̇ ṙ]ᵀ = Fd + A + G + P`, with quaternion DCM.
- Added mass from Lamb's inertia ratios: `X_u̇ = −k1m̄`, `Y_v̇ = −k2m̄`, `M_q̇ = −k′Īy`, `Z_ẇ = Y_v̇`, `N_ṙ = M_q̇`, with `m̄ = B/g`, `Īy = m̄(l²+d²)/20`.
- Example airship: ellipsoid with 1.3 rear/front length ratio, `L = 129.5 m`, `d = 32 m`, "+" tail (2 rudders, 2 elevators), 2 propellers; integration step 0.1 s, 100 s runs.
- Geometry: `lf1 = 109.1`, `lf2 = 113.7`, `lf3 = 13.8`, `lh = 103.6`, `lgx = 45.3`, `lgz = 17.6`, `xcv = 63.47` (m); `Sh = 1689.3 m²`, `Sf = 709.7 m²`, `Sg = 24.7 m²`.
- Coefficients: `ηf = 0.3789`, `ηk = 1.0518`, `CDh0 = 0.0250`, `CDf0 = 0.006`, `CDg0 = 0.01`, `CDch = 0.50`, `CDcf = 1`, `CDcg = 1`, `Ctf = 0`, `(∂CL/∂α)f = 5.73`, `(∂CL/∂δ)f = 1.24`.
- Gravity/buoyancy vector: `W = B + Hg` (`H` = heaviness in kg, positive = heavy), `B = Vρg`.
- Validation against YEZ-2A wind-tunnel data (paper cites 600 h of scaled-model tests) at `β = −5°`: sea level, neutral buoyancy, 25 m/s, 5° rudder step. Agreement is good except magnitudes, attributed to full-scale assumptions vs. the scaled model.
- Propeller thrust per engine: `T = Pa·ηp / VTotal`.

### chen2019
- 6-DOF stratospheric airship with added-mass `M_A` and added-inertia `I_AO` matrices; CG directly below CV; products of inertia zero by symmetry; operating altitude about 20 km in buoyancy–weight balance.
- Dynamics are very slow: "it usually takes 1 or 2 minutes to increase the yaw angle from 0 to 60°"; altitude can float within about ±50 m without control.
- Guidance: error-constrained vector field (ECVF) using a log-type barrier Lyapunov function, then BLF adaptive backstepping for attitude and velocity with anti-windup compensators.
- Simulation state constraints: attitude error `ba = [0.3, 0.3, 0.3] rad`; angular-rate error `bc = [0.6, 0.6, 0.6] rad/s`; velocity error `bv = [1.2, 1, 2, 1.2] m/s`; virtual control `Ω̄c = [0.1, 0.1, 0.2] rad/s`.
- Input saturation bounds: `τv,max = 10⁴·[1, 0.5, 0.5]`, `τv,min = −10³·[0, 5, 5]`, `τω,max = 10⁵·[0.3, 2.4, 2.4]`, `τω,min = −10⁵·[0.3, 2.4, 2.4]`.
- Initial state `[x, y, h] = [2000, 180, 18900] m`, `Θ = [0, 0, −π/4]`, `v = [5, 0, 0] m/s`; desired velocity `vc = [9, 0, 0] m/s`.
- Asymmetric time-varying error constraints (as printed): `ka = 10 + 200e^(−0.005t) m`, `kb = −5 − 100e^(−0.01t) m`.
- Gains: `ψ∞ = π/5`, `kd0 = 0.002`, `κ = 0.001`, `K1 = diag{0.01, 0.01, 1}`, `K2 = 0.001·diag{0.15, 0.15, 2}`, `K3 = diag{0.003, 0.003, 0.003}`, `λ = 80`.
- Disturbance model: `f = −10⁻⁴·[10h̄1, 0.25h̄2, h̄2, 2.5h̄1, 2.5h̄1, 10h̄1]ᵀ`, `h̄1 = 1+0.1sin(t/60)+0.2cos(t/60)`, `h̄2 = sin(t/60)+2cos(t/60)`.
- The airship's physical parameters are not given here; the paper refers to its earlier paper [28].

### wang2019
- Planar (3-DOF) model with added mass from Lamb's inertia factors: `mu = m + ρ∇k1`, `mv = m + ρ∇k2`, `Ir = Iz + ρ∇k3`.
- Aero forces scale with `Q∇^(2/3)` (`Q = ½ρVa²`); moments with `Q∇^(2/3)L` plus a damping term `ρVa∇^(4/3)L²·Cnr·r`.
- Guidance: parameter-observer-based LOS (POBLOS). Wind and sideslip are lumped into an unknown `θ` containing `tanβ`, `wn/ua`, `we/ua`, estimated by an observer and injected into the classic integral LOS heading command.
- Tuning: lookahead `Δ = 150` (units not stated), `δψ = π/3`, control gains `kψ = 1.2`, `kr = 2.5`, `ku = 0.9`; observer `kye = 0.05`, `lθ = 0.1`; disturbance observers `kre = 10`, `lr = 20`, `kue = 6`, `lu = 10`.
- Actuator limits: rudder 2nd-order with `ωn = 40 rad/s`, `ξ = 0.75`, `±25°`, `±20°/s`; propeller 1st-order `ωn = 0.2 rad/s` (τ = 5 s), thrust `[0, 5000] N`, rate `±1000 N/s`; command filters `ωn = 0.7`, `[ψp−30°, ψp+30°]`, `±5°/s`.
- Simulation: desired speed 15 m/s; wind 5 m/s from the north, time-varying to 10 m/s after 115 s; path from (100, 0) to (100, 3000).
- Robustness test: aerodynamic coefficients +50%, mass/inertia −20% (gas leak). The modified observer (MNDO) keeps the rudder smooth where a plain NDO oscillates.
- Validation is simulation-only: POBLOS is compared with traditional LOS, adaptive LOS and ESO-LOS under identical control loops.

### saeed2021
- Finless airship: no control surfaces; lateral control comes from rotating outer propulsion arms mounted below the CV. The authors state roll control "is always given up" for such a design because of inherent stable oscillations and lack of effective actuation.
- Guidance: super-twisting SMC on the nonlinear surface `sg = η + c1·arctan(c2·ye)`, with `|c1| ≤ 1` to enforce `|η| ≤ π/2`; inner loop linear surface `sc = c3·ψE + ψ̇E`.
- Airship: `Lref = 4.0 m`, `D = 1.5 m`, `Vol = 4.71 m³`, `m = 4.5 kg`, CG `[0, 0, 0.2] m`, CV `[0, 0, 0]`, `Ixx, Iyy, Izz, Ixz = 1.683, 2.492, 2.66, 0.03 kg·m²`.
- Gains (Table 3; OCR pairing partly reconstructed): `c1 = 0.1`, `c2 = 0.001`, `k1 = 0.05`, `k2 = 0.1`, `c3 = 0.2`, `k3 = 175`, `k4 = 100`, `δ1 = 0.32`, `δ2 = 0.3`, `ε(t) = 0.0873`, `NPN = 3`, `K_LQR = [−43.49, 34.89, 59.16]`.
- Actuator model: `δ/δc = 729/(s² + 48s + 729)`; outer arm command limited to `±π/2`.
- Simulation: altitude 10 m, speed 4 m/s, waypoint switch at 100 m, wind 1 m/s north, 10% mass/inertia error, initial cross-track 500 m.
- Performance: circular path ST-SMC error within 1 m, PN-LQR up to 5 m; rectangular path both below 1 m.

### azinheira2001
- AS800 platform: non-rigid, `9 m` long, `2.25 m` diameter, `24 m³`. Four stern surfaces in an X arrangement give equivalent rudder/elevator (`±25°`), two side propellers are vectorable from −30° to +120°, plus an electric stern thruster for hovering.
- Lateral-directional model: 4th-order linear state space with states `[v, R, P, Φ]`, inputs rudder and aileron, Dryden turbulence disturbance; four linear models at 6, 8, 10 and 14 m/s.
- Guidance: outer PI on a look-ahead error `ηa = η + V0·Δt·ε` (horizon 2.5 s at 10 m/s), inner PD heading loop, plus a PD roll loop on the aileron.
- Gains (optimized by H2/H∞ min-max): heading `Kp = 1.13`, `Kd = 4.15 s`; roll `Kp = 0.398`, `Kd = 0.29 s`; path `Kp = 0.3 m⁻¹`, `Ki = 0.1 m/s`.
- Simulation: 300 m square path; 8 m/s ground speed, 1.5 m/s east wind, turbulence `σ = 2.3 m/s`. Design conditions were 10 m/s with `σ = 1 m/s` (storm case 7 m/s).
- Adding aileron roll control reduced roll-angle standard deviation from 2.998 to 1.078 (units not recovered from OCR) without degrading path tracking.
- A 60° yaw-reference step was used to test the heading controller.

### jia2008
- Tri-Turbofan RC airship: envelope 44 in long, 21 in max diameter, 25.5 in high, 5.88 ft³ helium (text says "approximately 6 ft³"). Three fans (two longitudinal, one vertical), **no thrust vectoring, no rudder/elevator**; control is purely propulsion.
- Weights: gross lift 0.4590 lb, net lift with ballast/reflector 0.0644 lb, empty 0.3065 lb, payload 0.1525 lb (0.0567 lb with ballast). Helium 0.0654 lb/ft³, air 0.7065 lb/ft³.
- Inertia: `Ix = 0.00073`, `Iy = 0.0017`, `Iz = 0.0016`, `Ixy = 0.0031`, `Ixz = 0.0038`, `Iyz = 0.0018 lb·ft²`; CV at `(22.1732, 10.5237, 12.8745) in`; thickness ratio 2.1.
- Control: PSO-tuned optimal controller (fitness `F = ∑(y2−yref)² + y3² + y4² + y5²`, control bound `M = 5`) applied to a linear longitudinal model and a neural-network model trained on real flight data.
- Discrete linear model: state `[x, u, w, q, θ]`; e.g. φ row 1 = `[1, 0.9798, −1.4397, −0.4404, −3.3327]`; `Γ = [0.0009, −0.0061, 0.0002, 0.0019, 0.0042]ᵀ`.
- PSO settings: 250 particles, 5 trials, horizon 9, search space `[0.5, 1]`.
- Propulsion model: forward thrust 4.49 g-force, reverse −1.92 g-force per fan (converted to lbf with 453.59237); `dz = 1.0729 ft`, `dy = 0.4583 ft`.
- Aerodynamic code values: `CDh0 = 0.024`, fin `0.006`, carriage `0.01`; `CDch = 0.5`, `CDcf = 1`, `CDcg = 1`; fin efficiency `nf = 0.29`, hull efficiency `nk = 0.25`; `∂CL/∂α = 5.73`; `ρ = 0.0765 lb/ft³`.
- Carriage weight is printed as `0.1479 [in]` in Table 3, which is almost certainly an OCR/typo for pounds.

### liesk2013
- Quanser MkII finless airship: four vectorable thrusters give 8 actuation DOF (tilt + force each), but only 2 body forces (x and z) and 3 moments are commanded; **no thrust in the body y direction**.
- Control: integral backstepping on quaternion attitude + integral Lyapunov velocity control + quadratic-programming thrust allocation (5 desired generalized forces vs. 8 actuator variables).
- The Munk moment is destabilizing for an elongated finless hull and must be actively cancelled by the thrusters. Fins are noted to lose authority at high angle of attack or near-zero airspeed, which is a key argument against fin-based control at hover.
- Constraints: max thrust `11 N`; tilt range from backward to forward thrust; servo tilt-rate limit. The numeric tilt limits and rate limit were lost in OCR.
- Thruster dynamics: first-order, time constants `0.05–0.21 s`; control-chain delay `50–80 ms` (80 ms thrusters, 50 ms servos).
- Simulation wind: 2 m/s average, von Kármán gust model.
- Flight tests: 15 flights over two days; controller at 33 Hz, GPS 10 Hz, IMU 60 Hz; forward speed 1.5–2 m/s in flight (sim supports up to 3 m/s forward, 1 m/s up, 20°/s rates); height setpoint 4 m, mostly within 1.5 m, occasionally beyond 2 m (faulty sonar).
- Tables I and II with the model and controller parameter values were not recoverable from the OCR text.

### malek2018
- Hybrid airship UAV (HAU): `5.0 m` height, `2.1 m` width, `1.4 m` length, `24.941 m²` surface, `8.296 m³` volume, 1.8 mm PVC hull, four tilt-rotor thrusters, Arduino Mega 2560 and a quadcopter PID flight controller.
- Attitude architecture: stick input → desired angle → P gain → rate PID inner loop → motor mixing; attitude error limited to 45° for safety.
- Flight-test issues: pitch oscillates by about ±20° and does not track well; roll cannot reach its setpoint (low gains, output scaling); yaw tracks best. The pendulum mode dominates roll and pitch, and a gondola that moves on the hull shifts the centre of buoyancy.
- The abstract says the prototype is "five meters in length", while Table 1 lists height 5.0 m and length 1.4 m (inconsistency as printed).
- No gain values or dynamic model parameters are given.

**Sources**
- wu2013 → `[Aerospace Science and Technology 2013-apr vol. 26 iss. 1] Full model of a buoyancy-driven airship and its control in the vertical plane{Wu, Xiaotao_ Moog, Claude H._ Marquez-Marti.txt`
- ashraf2013 → `[Aerospace Science and Technology 2013-mar vol. 25 iss. 1] Dynamic modeling of the airship with Matlab using geometrical aerodynamic parameters{Ashraf, M.Z._ Choudhry, M.A.}(2013)[.txt`
- chen2019 → `[Aerospace Science and Technology 2019-dec vol. 95] Adaptive path following control of a stratospheric airship with full-state constraint and actuato...{Chen, Tian_ Zhu, Ming_ Zhen.txt`
- wang2019 → `[Aerospace Science and Technology 2019-oct vol. 93] Path following of the autonomous airship with compensation of unknown wind and modeling uncertain...{Wang, Jie_ Meng, Xiuyun_ Wu.txt`
- saeed2021 → `[Aerospace Science and Technology 2021-jun vol. 113] Higher order sliding mode based lateral guidance and control of finless airship{Saeed, Amir (author)_Liu, Yang (author)_Shah, M.txt`
- azinheira2001 → `[Aircraft Engineering and Aerospace Technology 2001-oct vol. 73 iss. 5] Lateral_directional control for an autonomous, unmanned airship{Raul Azinheira, José_ Carneiro de Paiva, Ely.txt`
- jia2008 → `CONTROLLER DESIGN FOR A TRI-TURBOFAN AIRSHIP SYSTEM BASED ON PARTICLE SWARM OPTIMIZATION ALGORITHM & NEURAL NETWORK TECHNOLOGY APPROVED BY SUPERVISING COMMITTEE.txt`
- liesk2013 → `[IEEE Transactions on Control Systems Technology 2013-jan vol. 21 iss. 1] Design and Experimental Validation of a Nonlinear Low-Level Controller for an Unmanned Fin-Less A...{Liesk.txt`
- malek2018 → `[International Journal of Engineering and Technology 2018-oct 09 vol. 7 iss. 4.13] Development of attitude control system for hybrid airship vehicle{Malek, Azizi_ F Sedan, M_ S M H.txt`

---

## 2. Aerodynamics and experiments

### LOTTE-HF
- LOTTE reference geometry: V = 109 m³, L = 16 m, D = 4 m, fineness L/D = 4. Contour is r₁ = c·√x̄ for 0 < x̄ < 0.08 and a 5th-order polynomial beyond; coefficients c = 0.2277, c0 = 0.0197, c1 = 0.7184, c2 = −2.3751, c3 = 5.0166, c4 = −5.8339, c5 = 2.4551.
- Wind tunnels: Medium Wind Tunnel (Göttingen type, circular jet d = 1.75 m, U∞ max 24 m/s; turbulence grid raises Tu from 1% to 5% for fully turbulent flow). 1:20 model, L = 0.8 m → ReL = 1.3×10⁶, ReV = 3.9×10⁵.
- Gust Wind Tunnel (Eiffel type, d = 6.3 m, max 17 m/s): 1:8 model, L = 2 m, ReL = 2.1×10⁶, ReV = 6.8×10⁵; zigzag tape at x/L = 0.05 (hull), Scotch tape at x/c = 0.02 (fins).
- Coefficients are volume-based: reference area V^(2/3), reference length V^(1/3), pitching moment about the centre of volume.
- Drag polar cD,V–α is almost parabolic (near-constant friction drag + quadratic induced drag); at zero incidence the fins hardly contribute to total drag.
- Hull-fin configuration produces about triple the lift of the bare hull at the same α over the whole range investigated.
- Bare hull is statically unstable in pitch (positive moment slope); with tailplanes it is unstable only up to |α| ≈ 7°, stable above; fin stall begins at α > 25°.
- Hull pressure: strongest suction on the flanks at x/L ≈ 0.5; cp = 0.2 at the last measured station x/L = 0.89 for all configurations/meridians; fins alter hull pressure from x/L ≈ 0.6 (≈15% upstream of the hull-fin junction), decelerating flow on meridian φ = 45° and accelerating it at φ = 135°.
- Lift Carry Over (LCO): fins add lift to the hull itself; near the fin leading edge the suction-side junction shows cp = −2, with deceleration up to cp = 0.3. LCO is quantified as the integral difference between hull pressure distributions with and without fins.
- At α = 20° the horizontal-fin suction side is highly three-dimensional with side-edge separation; a corner-vortex pair forms at the hull-fin junction.

### LOTTE-INST
- LOTTE: L = 16 m, D = 4 m, V0 = 109 m³, ballonet VB0 = 19 m³, solar array max 4.8 m² (12 modules × 0.4 m²), 720 W at 1000 W/m² and ~15% efficiency, engine 1500 W, max speed 45 km/h, max altitude ~1000 m. Four identical rigid cross fins with rudders = 25% of chord; vectored stern propeller.
- Aerostatics: ballonet Δp = 2 mbar (κp = 1.002), κB = VB0/V0 = 0.174, launch site 460 m ASL; ballonet ceiling ΔH = −(RTb/g)·ln(1 − b·VB/V0); required fill b = (V0/VB0)(1 − e^(−gΔH/RTb)).
- Data acquisition over CAN bus (cable 18 g/m): CAN 2.0A (11-bit) addresses 2032 values; CAN 2.0B (29-bit) >500 million messages; self-built nodes digitize up to 8 analogue signals at 10 bit.
- Sensors (Table 3): GPS 1/15 m, 1 Hz; compass 0.1° res / 2° acc, 1 Hz; IMU strapdown 24-bit at 20 Hz (0.001 g acceleration, 0.003 °/s rate); ultrasonic anemometer 0.01 m/s res / 0.15 m/s acc at 10 Hz; PT100 0.01 °C; helium Δp gauge 10 bit.
- Four-hole probe (own design): 1.62 kg total (probe + outrigger + frame), good data above 3 m/s true airspeed. Ultrasonic anemometer (2.4 kg with outrigger/node): 0–40 m/s, ±1% rms speed, ±2° direction, ±2 °C sonic temperature.
- Autonomous flights (April 2002): circular path of 350 m radius with ~4% control error without wind estimation; altitude hold within ~4 m of the commanded 652 m.
- Flight operations allowed only at wind < 4 m/s, visibility ≥ 1 km, no precipitation.

### TANK-BEHESHTI
- ETH towing tank 40 m × 1 m × 1 m; carriage up to 5 m/s (≈ Re 1.5×10⁶), speed controlled to ±0.01 m/s; six-component KYOWA LAT-1010KA-2 load cell: Fx, Fy = 100 N, Fz = 200 N, moments = 20 N·m, all ±2% RO, sampled at ~300 Hz.
- Model: 1:3 ellipsoid, overall length 600 mm, two horizontal stabilizers (15° dihedral, 5° incidence), delta-wing gondola on NACA-section strut; blockage < 5%. Submergence depth / model diameter ≥ 2.0 makes free-surface effects negligible.
- Volume-based definitions: CDV = 2D/(ρu²V^(2/3)), ReV = uV^(1/3)/ν.
- Sphere validation (0.15 m sphere, k/ds = 20×10⁻⁵): critical Re = 8.0×10⁵ (smooth), 2.63×10⁵ (present), 8.5×10⁴ (fully rough, k/ds = 1250×10⁻⁵); Achenbach predicts ≈2.8×10⁵ for k/ds = 20×10⁻⁵.
- Drag uncertainty ~10% (dominated by sting tare subtraction); repeatability ≤ 3%.
- Appendages (tail fins + payload) increase overall drag by ~30% relative to the bare hull.
- Hoerner formula CDV = Cf(4λ^(1/3) + 6λ^(−7/6) + 24λ^(−8/3)), Cf ≈ 0.045·Re^(−1/6), slightly over-predicts measured drag (authors attribute this to a significant laminar portion).
- Boundary layer: transition onset at Re ≈ 200 000; fully turbulent separation at Re ≥ 400 000. Laminar separation at ~78% axial position (Re = 109 000), ~80% (Re = 176 000), postponed when transition precedes separation (Re = 353 000), ~97% at Re > 400 000; separation-position uncertainty ~5%.
- Yaw 0–6° (fully turbulent, Re = 4.7×10⁵): drag parabolic with minimum at β = 0; lateral force ∝ β; no separation indicated up to 6°; yaw moment about the hull centre of volume has positive slope, i.e. static instability at all measured yaw angles, though the control surfaces reduce the slope. Lateral force at 2° yaw is almost as large as the axial drag at zero yaw.
- Wake: horseshoe vortex → stretched hairpin vortex → secondary vortex, periodic coherent structure.

### PARAM-AERO
- OCR text is mostly lorem-ipsum placeholder; only the abstract and introduction are genuine content.
- Supported content: a first-order potential-flow panel method for a parametrically defined stratospheric airship; thick and thin panels combined for hull, fins and wake discontinuity; validated on thick ellipsoids and flat wings, then compared with tunnel tests of a Gertler 4154 Series 58 airship body with fins.
- Claimed accuracy: pressure-coefficient distribution and pitch-moment coefficients predicted "with very high accuracy"; with fewer than 4000 panels overall error < ~5%, essentially null over the first half of the body.
- No further numerical data are recoverable from this file.

### BIONIC
- Note: the manifest lists this paper twice; the two files are byte-identical (same MD5), so this is a single paper (both labels covered in the source index).
- Hull derived bionically from the *Physalia physalis* profile (LOG edge detection); CFD in Fluent with SST k-ω, ~6 million hybrid cells, 28 prism layers, growth ratio 1.5, first layer 1×10⁻²; far field semicircle radius 16L plus 24L × 16L box.
- Designed airship: length 250 m, max diameter 75 m, helium gasbag volume 645 496 m³, balloon volume 451 850 m³, superficial area 44 224 (unit printed as m³; almost certainly m²), flight altitude 20 km. HAA reference: a1 = 83.4 m, a2 = 166.6 m, b = 37.5 m.
- At 20 km, α = 2°, v = 15–40 m/s (Re 8.107×10⁶ to 2.162×10⁷): HAA Cd 0.0247–0.0257, Cl 0.0136–0.0161, L/D 0.54–0.64; bionic Cd 0.0228–0.0248, Cl 0.0292–0.0309, L/D 1.22–1.28.
- At 20 m/s, α = 0–5°: HAA Cd 0.0206–0.0254, Cl 0.0014–0.0198, L/D 0.07–0.80; bionic Cd 0.0230–0.0277, Cl 0.0205–0.0481, L/D 0.88–1.70.
- Authors claim ~37% higher Cl and >60% higher L/D for the bionic shape. Caveat: in the α-sweep table the bionic Cd is in fact higher than HAA at every α (0.0230–0.0277 vs 0.0206–0.0254), despite the text claiming lower drag "under most flight conditions".

### VERT-AIRSHIP
- Japanese-language paper (English abstract): vertical airships with small horizontal cross-section and tall height; required landing/mooring area scales with L², so vertical configuration reduces it to ~1/4.
- Prototype: NACA0042 horizontal section, chord 1.6 m, thickness 0.67 m, height 2.07 m; V = 1.47 m³; envelope mass 0.550 kg; He 0.26 kg; displaced air 1.90 kg; net buoyancy 0.880 kgf. Reference cigar shape: L = 3.75 m, D = 0.84 m, same V = 1.47 m³, envelope 0.424 kg, net buoyancy 0.975 kgf.
- Self-propelled at 30% thrust: vertical type 2.5 ± 0.1 m/s vs cigar 3.2 ± 0.1 m/s; turn diameter ~20 m vs ~15 m.
- Definitions: CD = D/(½ρU∞²V^(2/3)); Re = ρU∞L/µ with L = overall length.
- Towed-model CD: below Re = 2×10⁵ slightly below sphere CD (rescaled); above 2×10⁵ above sphere CD despite the streamlined section, which the authors read as evidence of large-scale separation (earlier visualization saw leading-edge separation at Re > 1.7×10⁵).
- Wind tunnel (Tohoku Univ., octagonal section, 290 mm across flats, 0–65 m/s), 1/300 models: vertical-airfoil model chord 85.5 mm, thickness 35.9 mm, height 110 mm, V = 2.205×10⁻⁴ m³, brass; cigar model 229 mm long, 47.2 mm diameter, V = 2.63×10⁻⁴ m³, aluminium.
- At Re > 3×10⁵ the vertical-airfoil CD ≈ 0.12, about 2× the cigar model; when Re was swept up from 1×10⁵ to 2.7×10⁵ the CD reached ~1.2, comparable to a cylinder with laminar separation.
- Proposed vertical "wedge" airship: NACA0042 mirrored about the 30%-chord max-thickness point; chord 122 mm, thickness 35.9 mm, height 110 mm, V = 2.98×10⁻⁴ m³. At Re ≥ 3×10⁵, CD order is cigar < wedge < airfoil; wedge minimum CD = 0.0728 at the highest Re tested, ~1.2× the cigar CD. Hysteresis region 1×10⁵ ≤ Re ≤ 2.5×10⁵ (narrower than for the airfoil).
- Full-scale estimates at 80 km/h, 20 °C: Zeppelin NT L = 75 m, V = 8225 m³, Re = 1.10×10⁸; Lightship A-60+ L = 39.01 m, V = 1933 m³, Re = 5.73×10⁷; vertical airfoil L = 28.4 m, height 36.8 m, V = 8225 m³, Re = 2.81×10⁷; vertical wedge L = 37.0 m, height 33.3 m, V = 8225 m³, Re = 5.38×10⁷.

### MARINE-BL
- Mostly marine-boundary-layer/radar science; the airship is only a platform. Airship US/LTA Model 138S: hull 49 m long, max diameter 13 m, 3900 m³ helium; gondola 6.5 m × 1.75 m; airspeed up to ~20 m/s; typical ground speed < 10 m/s during runs; ~900 kg max payload; 300–500 m altitude with full load; 3.5 kW 120 V generator.
- Instrument platform hung 65 m below the gondola (5–20 m above the sea). Cable length followed Teddington wind-tunnel tests showing that > 4 ship diameters below the airship avoids its flow distortion.
- Platform (without mast): 8.4 m long, 1.4 m high, 2.5 m wide fin-to-fin; 3.7 m mast with flux sensors at its tip to escape body distortion; foam bottom 18 cm thick, fibreglass-covered, 4 mm plastic coating.
- Measurement techniques: sonic anemometer + fast IR hygrometer on the suspended platform; signals low-pass filtered at 10 Hz, sampled at 20 Hz; eddy-correlation and inertial-dissipation flux methods; GPS motion correction; laser altimeter for height and waves; Ku-band microwave scatterometry at 14.00/14.06 GHz.
- Ocean-surface neutral drag coefficient (10 m reference) for wind 2–10 m/s: decreases with increasing wind speed, reaches a minimum, then increases (this is the sea-surface drag, not airship drag). Low-wind values are higher than Smith's, and the minimum lies above the wind speed he indicates.
- Flux integration time: ogive suggests ~20 min; rms differences between 20- and 30-min times: τ = 0.006 N/m², H = 2.7 W/m², E = 32 W/m²; instrument-noise rms: 0.001 N/m², 1.0 W/m², 7 W/m².
- GPS selective availability (1993) caused vertical-velocity errors up to 2 m/s on 2–3 min scales; laser-altimeter height differences were used for vertical-velocity correction instead.
- Platform GPS accuracy: velocity rms 0.05 m/s, pitch/heading 0.1°, roll 0.5°; 20-min mean horizontal velocity accurate to ±0.5 m/s.
- No airship hull aerodynamic coefficients are given.

### HAA-MODEL
- Full 6-DOF nonlinear airship model with added mass and added inertia matrices [m′], [I′o] (double-ellipsoid model), centroid and attitude dynamics (buoyancy omitted from the simulation).
- Simulation at 7 m/s with α₀ = 5°: U, W and q all diverge (longitudinal motion unstable), lateral V, p, r essentially unchanged. With β₀ = 5°: V converges to 1 m/s after oscillation, p oscillates and diverges, r settles at 0.05 rad/s.
- Conclusion: longitudinal and lateral motions are unstable and their coupling is weak over several seconds; the authors argue that instability is acceptable, even desirable, for turning and hovering control.
- No geometric dimensions or aerodynamic coefficient values are given.

**Sources**
- LOTTE-HF → `[Aerospace Science and Technology 2003-dec vol. 7 iss. 8] Experimental investigations on hull-fin interferences of the LOTTE airship{Peter Funk_ Thorsten Lutz_ Siegfried Wagner}(20.txt`
- LOTTE-INST → `[Aerospace Science and Technology 2004-oct vol. 8 iss. 7] Instrumentation of remote controlled airship “Lotte” for in-flight measurements{Peter Kungl_ Markus Schlenker_ Dirk-Alexan.txt`
- TANK-BEHESHTI → `[Aerospace Science and Technology 2009-dec vol. 13 iss. 8] Flow visualization study of an airship model using a water towing tank{Behnam H. Beheshti_ Fabian Wittmer_ Reza S. Abhari.txt`
- PARAM-AERO → `[Aerospace Science and Technology 2020-dec vol. 107] On the development of a parametric aerodynamic model of a stratospheric airship{Gonzalo, JesÃºs_ DomÃ­nguez, Diego_ GarcÃ­a-Gut.txt`
- BIONIC → `[Aerospace Science and Technology 2020-mar vol. 98] Bionic design for the aerodynamic shape of a stratospheric airship{Yang, Yueneng_ Xu, Xin_ Zhang, Bin_ Zheng, Wei_ Wang, Yidi}(2.txt`
- BIONIC (duplicate) → `[Aerospace Science and Technology 2020-mar vol. 98] Bionic design for the aerodynamic shape of a stratospheric airship{Yang, Yueneng_ Xu, Xin_ Zhang, Bin_ Zheng, Wei_ Wang, Yidi}(2 [035ff528].txt`
- VERT-AIRSHIP → `[AEROSPACE TECHNOLOGY JAPAN THE JAPAN SOCIETY FOR AERONAUTICAL AND SPACE SCIENCES vol. 12 iss. 0] Drag Coefficient of Vertical Airship{UENO, Kazuyuki_ WASHIMI, Yuta_ TASAKA, Akihir.txt`
- MARINE-BL → `[Journal of Atmospheric and Oceanic Technology 1998-dec vol. 15 iss. 6] Measurements of the Marine Boundary Layer from an Airship{Plant, William J. _Keller, William C. _Hesany, Vah.txt`
- HAA-MODEL → `[Procedia Engineering vol. 15 iss. none] Research on modeling technology for a high altitude airship{Fang Xi-long_ Liu Xin-xue_ Wang Fang_ Liu Kai-feng}(2011)[10.1016_j.proeng.2011.txt`

---

## 3. Energy, solar and stratospheric design

### CONSTRAINT-2004
- Airship conceptual design is modelled as a network of algebraic constraints (f(x)=0); a 14-equation subset of a 92-equation model was processed by a solution-path generator (bipartite matching → dependency digraph → topological sort) with automatic symbolic derivatives and sensitivity plots. Parameter ranges: H = 11–30 km, λ = 2–12, r = 10–30 m, Δp_max = 70–700 Pa, f_Pro = 1–5 kg/kW, v = 0–45 m/s.
- ISA stratosphere equations: p/p_i = exp(−(H−H_i)/(R·T_i)), ρ/ρ_i likewise, with p_i = 22632 Pa, ρ_i = 0.3639 kg/m³, T_i = 216.5 K, H_i = 11000 m, R = 29.27.
- Adoptable module equations: ν = (418.45/p)·(T^2.5/(T+110.4))·1e−6 [N·s/m²]; hull C_D = (1/(3.46·log10(Re_S) − 5.6))²·(1 + 1.5/λ^1.5 + 7/λ³)·(1/0.6); S_wet = 3.522·(V/(2λr)³)^0.5·(2λr)²; V = (1/λ²)(0.20237 + 0.07458λ − 0.003918λ²)(2λr)³.
- Envelope areal density ρ_env = 0.1 + 1.5e−5·Δp_max·r [kg/m²]; lift = V(ρ − ρ·4/29.7) for helium; propulsion specific mass f_Pro = 2 kg/kW.
- Worked numeric point: H = 20 km, r = 25 m, λ = 4, Δp_max = 450 Pa, v = 20 m/s → ρ = 0.08794 kg/m³.
- Drag vs fineness ratio shows a local maximum and minimum; the volume equation is stated valid only over λ = 3–9.
- 92-equation HAA case: telecom platform hovering at 20 km for days, solar cells + electrolyser by day, H2/O2 fuel cells at night; solar cells identified as the cost driver, so cost-optimal configurations exist.
- Method value: the solution-path graph yields project plans (e.g. mass estimation can start only after mission-profile density and envelope volume are fixed) and reconfiguration analysis at component, system and mission levels.

### MAAT-2014
- Fineness-ratio study: drag minimum at λ ≈ 5–6 (best classic values ~6 rigid, ~5 non-rigid); studied λ = 2, 4, 5, 6, 8.
- Empirical maximum bending moment: M_max = 0.029[1 + (λ−4)(0.5624·L·0.02 − 0.5)]·ρ_alt·V_gust·V·V_airship·0.25 [N·m]. Despite an aerodynamic optimum, classic shapes gave unacceptable bending moments for the MAAT feeder, so length was reduced at constant volume (raising drag).
- Air-jet propulsion concept: many jets, high mass flow, low jet speed. Thrust T = ṁ·u_e + A_e(p_e − p_0); propulsive efficiency η_prop = 1/(1 + u_e/u_0).
- Drag coefficients: innovative cylindrical feeder shape 0.82 at sea level, 0.55 at 15 km; classic airships R100 0.0813, R101 0.0794, Akron 0.0802; short cylinder 1.06 → the innovative shape has ~10× the drag of classic shapes.
- Umbrella shape at 15 km: C_D 0.42, drag = thrust = 298,553 N, gross power 8.96 MW; with 8 air-jets at 260 m/s and 203 kg/s each: C_D 0.745, drag 342,164 N.
- Attained air-jet thrust: 162,400 N at 100 m/s; 243,600 N at 150 m/s; 422,240 N at 260 m/s (required 342,164 N) → low-speed jets need very large ducts and inlets.
- Thrust and power comparisons: sea-level innovative shape 1.845e6 N / 47.97 MW; 15 km 0.199e6 N / 5.20 MW; classic shape near sea level 1.845e4 N / 0.479 MW.
- Reference HAA geometry: D_max = 87 m, H = 96 m, A_ref = 6968.3 m²; 15 km freestream p = 12,112 Pa, T = 216.65 K.
- Unsteady shedding: Strouhal ≈ 0.21 (Re > 1000), shedding cycle 7 s, time step 0.3 s; C_D oscillates 0.7325–0.755 and propulsive power 17.85–18.4 MW.
- Ducts with perpendicular bends caused ~50% power loss; flow-guiding vanes were added.

### HYBRID-2017
- Multi-lobed hybrid airship (buoyancy + lifting-body aerodynamic lift + vector thrust) with adjustable buoyancy ratio BR: B = BR·m_total·g, L = (1−BR)·m_total·g; reference area S_ref = N_L·Vol^(2/3).
- Solar model: solar constant I0 = 1367 W/m², orbital eccentricity e0 = 0.0016708; P_sun = I·sin β with solar altitude from latitude, declination and hour angle.
- Technology levels quoted: flexible thin-film cells 8%, rigid cells nearly 30%; fuel cells >1000 Wh/kg vs Li batteries 200–300 Wh/kg.
- At summer solstice the average required panel power is ≈ 460 W per m² of solar panel over a day.
- Optimal design (20 km, 40°N, summer solstice, 1000 kg payload): 19,946 kg total, v = 19.7 m/s, S_ref = 8829 m², BR = 0.615, envelope volume 159,656 m³. Masses: fuel cells 10,396 kg, solar array 2,589 kg, propulsion 1,600 kg, structure 4,061 kg, tail 300 kg.
- BR ≈ 0.6–0.7 is appropriate except in winter, where higher wind and lower solar energy push BR up (more static buoyancy).
- Optimizer: hybrid GA (global) + gradient-guided search; constraints are buoyancy/lift equilibrium and 24-hour energy balance (day surplus ≥ propulsion + night needs).

### PV-SIZING-2018
- Cell options: a-Si thin film 8% / 120 g/m²; single junction 24% / 253 g/m²; triple junction 32% / 345 g/m².
- Model constants: fineness ratio 4, length ratio κ = 2, hull fabric 90.6 g/m², helium purity 97%, η_e = 0.9, η_g = 0.98, η_p = 0.8, propulsion 130 W/kg; "other" components = 25% of structure + energy + propulsion mass.
- Adoptable equations: V_n = (2/3)πLb²; S_h = V_n^(2/3); A_h = 9.719π(V_n/10.917)^(2/3); tail S_f = 0.0121·V_n; ρ_g = (0.169k + 1.225(1−k))·σ with σ = (p/T)/(101325/288.15).
- Storage: Li-ion 250 Wh/kg nominal; fuel cells 500–1200 Wh/kg; future Li-Air 1500 Wh/kg. Raising specific energy cuts length ~50% and mass ~85%, but gains are small beyond ~1000 Wh/kg (storage becomes a minor mass share).
- Counter-intuitive: single- and triple-junction cells yield nearly identical airship size and mass despite 24% vs 32% efficiency, because the extra area of low-efficiency cells weighs little. Thin-film is competitive below 14 m/s but clearly worse at higher wind.
- Irradiance: 342 W/m² (equinox) / 370 W/m² (summer solstice) at 4.5 km; 397 / 440 W/m² at 20 km.
- At 20 km the airship is much longer (low air density needs more volume) yet slightly lighter with much lower solar coverage than at 4.5 km; the energy system is 35–60% of total weight.
- Thin-film cannot supply enough power above ~14–16 m/s at 4.5 km; single/triple junction work over a wider envelope. In winter (<150 W/m²), long operation needs wind below ~10 m/s.
- Nominal case: 13.4 m/s wind, 342 W/m², 250 Wh/kg, 4.5 km at Trapani (37.92°N, 12.50°E), 13.43 m/s max wind on Sep 21.

### TRILOBED-2019
- Tri-lobed airship (central + two overlapping side lobes); multi-lobed designs take 40% of lift from aerodynamic lift; stratospheric airships operate in the 17–25 km band.
- Sizing couples Environment (HWM14 wind + ISA), Geometry (analytical ellipsoid-intersection volume), Aerodynamics (component build-up) and Energy; PSO minimizes solar-array area under lift/weight and energy-balance penalty constraints; GA used for cross-check.
- Constants: solar cell 12%, array 0.12 kg/m², envelope 0.163 kg/m², η_prop 90%, payload 1000 kg, payload 10 kW, control 1 kW, site Mumbai (72.88°E, 19.07°N).
- Design variables: central-lobe semi-major a = 250x+50, a/b = 3x+1, array start/end fractions Y_s, Y_f, altitude 17–25 km.
- Optimal array areas (PSO): 414 m² spring equinox, 4101 m² summer solstice, 1029 m² autumn equinox, 518 m² winter solstice (GA: 416, 4367, 1167, 465).
- Counter-intuitive: summer needs the largest array (~10× spring) because wind speed is higher despite longer days; smallest array at Iday = 79 (Mar 20); critical day Iday = 209 (Jul 28).
- Yaw angle 90° minimizes array area.
- Neglecting aerodynamic lift underestimates solar-array area and overestimates envelope volume.

### ATTITUDE-2019
- Case airship: L 220 m, D 100 m, ceiling 20 km, hull 33,000 m², volume 380,000 m³, solar panel 8000 m², array central angle 120°, leading edge at 30 m.
- Optimizing yaw angle (GA) raises daily solar energy; at 20°N from May to Aug the gain reaches 892 kJ/day.
- Optimum yaw is mainly 0° or 180° (not continuous sun tracking); above 50°N near winter it becomes 110°. The yaw effect grows with latitude.
- Yaw-induced power spread: 10 kW at the daily peak but up to 100 kW at 07:00 (15°N, summer solstice) and 110 kW at 06:00 (45°N); winter-solstice energy variation up to 2.8 MJ at 30°N.
- When slenderness D/L > 0.3 and forebody ratio L1/L > 0.25, the optimal yaw is insensitive to shape parameters.
- Solar constant 1367 W/m², e_e = 0.0016708; ground reflectivity 0.18 clear / 0.57 overcast; validation average error 5.3% at yaw 90°.

### MDO-2021
- MDO for HAA: shape parameterized by fitness ratio λ and axis ratio ε; CFD-based kriging drag model; PV layout optimized by GA in an inner loop; outer loop minimizes total mass subject to energy and buoyancy constraints.
- Drag split: C_D,hull = k_D·C_D,total with k_D = 0.33–0.63 (0.5 used). Kriging matches NPL wind-tunnel data within 2.8–4.8%, whereas Horner's formula errs 29–31.5% (λ = 6.66: exp 0.0213, kriging 0.0225, Horner 0.02802; λ = 8.16: exp 0.0207, kriging 0.0214, Horner 0.02911).
- Minimum drag near λ ≈ 6; ε from 0.5 to 2 has little drag effect.
- Inputs: envelope 0.3 kg/m², PV 0.4 kg/m², tail 0.6 kg/m², ESS 1000 Wh/kg, η_prop 0.72, η_PV 0.169, ESS round-trip 0.6, allowable stress 100 MPa, propulsion 130 W/kg, other power 3000 W, payload 1000 kg.
- Optimal (Mohe 53°N, winter solstice, 20 m/s wind): ε = 1.01, λ = 3.81, b = 34.2 m, S_PV = 1059 m², total 6066 kg (structure 3172, tail 580.5, ESS 585.9, PV 423.9, propulsion 303.7 kg).
- Energy: the radiation-tracing PV layout supplies 3.36 GJ/day vs 0.45 GJ for the traditional top-rectangle layout at equal panel area, with demand 3.28 GJ → the traditional layout cannot close the energy balance.
- Ground test (6 m airship, 2.7 m diameter, 23 m³, CIGS 13%, 1.0125 m² array): 5.3% average error; N–S heading collected 23.3% more energy than W–E (19% in simulation).
- Adaptability over latitudes, dates and wind directions: single-input winter design 44.1%, traditional layout 0%, Pareto point A 91.25% (S_PV 1514 m², 6066 kg), maximum 99.2% at 7115 kg and 1708 m².
- Wind-direction spread at 20 km (Weibull fit): 90/95/99% of directions lie within 30°/45°/70° of east–west.

### ENDURANCE-2020
- Position-potential (PP) strategy: when the battery is full, spend daytime surplus flying upwind; at night less airspeed suffices to drift back, exploiting P ∝ v³. Constant airspeed wind-resistance is therefore not energy-optimal.
- Baseline airship: L 156 m, 69,701 m³, total 4860 kg (propulsion 197, PV 188, ESS 622 kg), PV 12%, 469 m², ESS 202.3 kWh at 400 Wh/kg, round-trip 0.5, η_prop 0.63.
- Case (10 m/s constant wind, start 20:00): ESS duration 32.4 h at fixed speed, 56.5 h with Yang's strategy, 119.9 h with the optimization strategy.
- Mar 25 baseline: Q_req = 421.2 kWh, Q_supplied = 439.0 kWh, night requirement 214.1 kWh > ESS 202.3 kWh → night deficit; optimization adds +17% SOC over a day with max 41.8 km offset.
- A 200 km mission radius lets PP strategy cut ESS mass 65% and total mass ~20%.
- Power model: T = ½ρv²·C_D·V_total^(2/3); P_prop = T·v/η_prop; PV efficiency is temperature- and irradiance-dependent (amorphous-Si empirical fit; STC 1000 W/m², 25 °C, air mass 1.5).
- Annual analysis: balance only in mid-year months (May–Sep mission); winter is mostly deficient from higher winds. Available airspeed is ESS-limited in summer, solar-limited in winter.

### AEROGEL-2018
- Silica aerogel conductivity 0.015 W/mK at 25 °C; carbon aerogels used as supercapacitors; rice-husk-derived aerogels cut cost ~80% vs TEOS synthesis.
- Huvr Trek rigid airship: 32 m long, 8 m wide/high, carbon-fibre trusses, liquid-nitrogen fuel through a Tesla turbine and ceramic ramjets, plasma-heated balloon insulated with silica aerogel.
- Intended performance table: engine thrust 8391 kg (18,500 lb) for the GEAT NitroJet-1A, 250 km/h cruise, 1000 m max altitude, 1000 km max range.
- CFD balloon heater: ~18–32 °C after ten minutes of heating.
- No solar-electric sizing data; it is a concept primer, so its value for a reduced-order design model is limited to material properties and a hybrid-lift/propulsion concept.

**Sources**
- CONSTRAINT-2004 → `[Aerospace Science and Technology 2004-jun vol. 8 iss. 4] Constraint-based conceptual design and automated sensitivity analysis for airship concept studies{Stephan Rudolph_ Michael.txt`
- MAAT-2014 → `[Aerospace Science and Technology 2014-may vol. 35] MAAT – Promising innovative design and green propulsive concept for future airship&_039_s transport{Ilieva, Galina_ Páscoa, José.txt`
- HYBRID-2017 → `[Aerospace Science and Technology 2017-jun vol. 65] Optimization of solar-powered hybrid airship conceptual design{Zhang, Lanchuan_ Lv, Mingyun_ Meng, Junhui_ Du, Huafei}(2017)[10.txt`
- PV-SIZING-2018 → `[Aerospace Science and Technology 2018-jan vol. 72] Impact of solar cell characteristics and operating conditions on the sizing of a solar powered no...{Pande, Durlabh_ Verstraete,.txt`
- TRILOBED-2019 → `[Aerospace Science and Technology 2019-aug vol. 91] Design optimization of a tri-lobed solar powered stratospheric airship{Manikandan, M._ Pant, Rajkumar S.}(2019)[10.1016_j.ast.20.txt`
- ATTITUDE-2019 → `[Aerospace Science and Technology 2019-jan vol. 84] Optimum attitude planning of near-space solar powered airship{Zhu, Weiyu_ Li, Jun_ Xu, Yuanming}(2019)[10.1016_j.ast.2018.10.007.txt`
- MDO-2021 → `[Aerospace Science and Technology 2020-dec] Multidisciplinary design of high altitude airship based on solar energy optimization{Zhang, Lanchuan _Zhu, Weiyu _Du, Huafei _Lv, Mingyu.txt`
- ENDURANCE-2020 → `[Aerospace Science and Technology 2020-may vol. 100] Stratospheric airship endurance strategy analysis based on energy optimization{Zhang, Lanchuan_ Li, Jun_ Jiang, Yi_ Du, Huafei_.txt`
- AEROGEL-2018 → `[International Journal of Engineering and Technology 2018-oct 09 vol. 7 iss. 4.13] Towards a sustainable aerogel airship_ A primer{Bheekhun, Nadiir_ Rahim Abu Talib, Abd_ Cardenas,.txt`

---

## 4. Materials and structures

### Payne1981-Materials
- Envelope specification for a 5000 m³ airship, 1977 vs 1980 (Table 4). 1977: polyester 250D fabric, 2×2 weave 28×28, one-face TiO₂-filled coating, PU laminate film, total 295 g/m², fabric/coating 55/45, ultimate tensile 135 daN/5 cm warp and 130 daN/5 cm weft, tear 7 daN, He permeability <5 L/m²/24 h at 100 cm H₂O, adhesion 3.5 daN/5 cm.
- 1980: polyester 550D, 1×1 weave 15×15, TiO₂-filled face, polyurethane-polyether coating, PVDC laminate film, 360 g/m², 50/50, ultimate tensile 185 daN warp / 175 daN weft, tear 6 daN, He permeability 1 L/m²/24 h at 1 bar, adhesion 5 daN.
- Flexible materials serve envelopes, ballonets, load curtains, gas bags and rigid-structure covering; rigid materials serve gondolas, stabilisers, control surfaces and nose cones. Yarn options: polyamide, polyester, Kevlar; coatings: neoprene, PU, polyethylene; films: polyester (Mylar/Melinex), PU, PVDC.
- Specification checklist includes tensile (warp/weft), tear, peel, folding, helium permeability, areal weight, abrasion, mould, cold performance, "blocage", flammability, dimensional stability, UV degradation and humidity resistance. Trade-offs: higher coating adhesion can lower tear strength; thicker coating can lower folding resistance and impair gas containment.
- Material selection method: compare specific tensile strength, specific modulus, √E/ρ and ∛E/ρ (column/shear buckling), divided by volume cost. Hybrids advised: glass good in tension, carbon in stiffness, Kevlar in impact.
- 1981 prices: continuous carbon fibre £25–35/kg, carbon/epoxy prepreg £45–55/kg. Airbus A300 underfloor strut 1460 g metal → 729 g composite; Boeing 767 torque tube 647 → 401 g; Boeing 767 composites saved 921 kg total (carbon 426 kg, hybrids 246 kg, Kevlar 249 kg).
- Boeing 737 carbon-fibre spoilers by 30 April 1979: 1,188,367 spoiler flight hours and 1,786,837 landings, with no significant evidence of moisture migration into the aluminium honeycomb core and no core corrosion.

### Li2019-TextileLaminates
- HAA operating band identified as 19.8–24 km stratosphere (above jet stream, severe weather and FAA traffic layer); air density there ~7% of sea level. HAP defined as above 20 km.
- Flight records: first powered stratospheric airship flight in the late 1960s reached 20.4 km (67k ft) for two hours with a 5 lb payload; Raven Industries flew 8 h at 20 km (66k ft) in 2005. No self-propelled airship has flown at stratospheric altitude for more than one day.
- Hull laminate = load-bearing fabric + gas barrier + weathering layers. Required: low areal density, high strength, flexibility at cryogenic temperature, tear resistance, low creep, UV/ozone resistance.
- Fibre tenacities (Table 1): Zylon 42 g/den, Spectra UHMWPE 25–40 g/den, Vectran 23 g/den, Kevlar 22 g/den. UHMWPE crystallinity up to 95% (normal PE <60%), heat resistance only ~150 °C. Zylon creep failure time: two years at 60% breaking load at room temperature.
- PVF (Tedlar) service range -72 to 107 °C. A PI-film/Kapton aerostat material is cited at ~21.3 km altitude with service temperature -100 to +60 °C.
- Z2929T-AB (Al-evaporated Tedlar/Zylon/PU): warp tensile strength 997 N/cm, areal density 157 g/m². Xenon exposure 180 W/m² for 100 h (≈ half a year's ground UV) gave ~100% strength retention thanks to the thin evaporated Al layer.
- Ozone test at 50 ± 5 ppm for 24 h = five times the ozone concentration at 20 km; authors note this is too short to validate long-term resistance.
- Temperature effects: laminate tensile strength fell ~14% (warp) and ~34% (weft) as temperature rose from -90 °C to 60 °C. Kang et al. found the steady-state stiffness modulus at -75 °C was 47% larger than at ~25 °C, consistent with a 40% Vectran modulus increase at cryogenic temperature.
- Weft max tensile force was ~13.4% lower than warp (higher initial weft crimp). Coated-fabric stress–strain curves show 3 linear + 2 non-linear regions (elastic, debonding, yarn-controlled, debonding, final yarn fracture).
- Tear testing: FAA P-8110-2 central cut slit specimen 101.6 × 152.4 mm with a 32 mm razor slit; pressurised cylinder is the most representative biaxial test; Thiele's empirical formula best fits Zylon data; minimum slit length for tear propagation at limit load estimated ~40 mm. For uni-axial tests, stress-intensity-factor theory fits best (F_γ = 2.08γ² + 0.078γ + 1 for γ < 0.8).
- Weave guidance: basket weave/rip-stop improves tear resistance, but thick coating penetration can bind yarns and reduce it. Non-crimp cross-ply laminates (Cubic Tech) gain tensile strength by eliminating crimp.
- Weight reduction: lowest Zylon yarn in the literature was 250 denier; the authors wove plain fabric from 150 denier Zylon.
- Two-year outdoor exposure: the substantial tensile loss occurred in late spring–early autumn of the second year; humidity was the primary cause, not temperature. Al-evaporated Tedlar reduced moisture ingress; dried air is recommended for final inflation. A metallic surface had α/ε one-fourth that of white Tedlar (better thermal control).

### Chen2019-Deflection
- Airship equivalent to two variable-section inflatable cantilevers split at the buoyancy centre; the quadratic profile is approximated by oblique-line tapered inflatable beam elements ("infinitesimal method").
- Airship example parameters: semi-major axis 4 m, semi-minor axis 1 m, E = 4×10⁹ Pa, Poisson ratio 0.3, membrane thickness 0.2 mm, differential pressure 2000 Pa.
- Tapered beam example: length 2 m, R₁ = 0.125 m, R₂ = 0.1 m, t = 0.2 mm, E = 4 GPa, p = 2000 Pa. Deflection is proportional to bending moment (0–100 N·m) and can be linearly superposed with the concentrated-force case.
- Valid taper ratio: c ≤ 0.75 R₁/L; stiffness drops sharply above it. Shear factor K = 0.5 (Cowper).
- Validation vs non-linear FEM (ANSYS SHELL41): 500 beam elements vs 6816 shell elements; end deflection 8.6587 mm vs 8.0658 mm, error 7.35%.
- Context: stratospheric airship volume usually >100,000 m³ with length up to 100 m.

### Chen2014-Poisson
- Uretek3216 envelope fabric: thickness 0.38 mm, density 1700 kg/m³, E₁ = 1.1×10⁹ and E₂ = 8.6×10⁸ (printed in an MPa column), νxy 0.21–0.35, νyx 0.25–0.48, obtained from biaxial tests at tension ratios 1:1, 1:2 and 2:1.
- Cruciform biaxial specimen: 16 × 16 cm² measurement area, 15 mm corner radius, three 150 mm slits per tension arm.
- For tension ratio 1:1, deformation is insensitive to Poisson ratio: max u1 1.186 → 1.130 mm and max u2 1.538 → 1.481 mm as ν goes 0.21 → 0.35 (max difference ~2.5%).
- Inflatable fabric beam: 2300 mm length + hemisphere of radius 213 mm, inflation 5 kPa. Internal hoop:longitudinal tension is 2:1 (PD/2 vs PD/4), matching the central airship cylinder. Test vs FE elongation differ by <5%.
- In that beam, raising ν from 0.25 to 0.35 (+40%) reduced warp-direction displacement at point B by 36% and radius elongation by 5.8%.
- ZY-1 demonstration airship (SJTU, 2009): length 25 m, maximum radius 3.788 m, internal pressure 500 Pa.
- Geometry scaling: with scale factor 10, pressure is reduced to 1/10 (500 Pa) and Poisson-ratio effects stay nearly identical. At ν = 0.25: length extension 2.636 mm (initial beam) vs 27.380 mm (scaled beam), radius elongation 0.573 vs 5.700 mm. No geometry-dimension effect on ν sensitivity.
- Non-rigid airship slenderness ratio is usually more than 3, even 4.

### Liu2014-XenonTPU
- TPU films (Type 1003) exposed per AATCC 16E in an Atlas Ci3000+ xenon arc weather-ometer, 4500 W water-cooled xenon lamp, 300–400 nm, for up to 480 h.
- Tensile tests: Instron 5500R, crosshead 300 mm/min, gauge length 180 mm, 20 ± 2 °C.
- Stress at break fell by 49.27% at 480 h exposure; the initial elastic modulus instead increased with aging, reaching 78.82 MPa at 480 h (stiffening).
- Surface roughness Ra and micro-defects (blisters, voids) increase with exposure; fracture changes from ductile to brittle. FT-IR and XPS show chain scission and formation of low-molecular-weight oxygen-containing groups (C–N–C band almost disappears by 480 h; oxygen content rises).
- Relevance to the repo: TPU weathering layers lose strength and embrittle under UV, so a protective/coating layer is needed.

### Pant2014-SnowAirship
- Requirements: 3 kg payload, 200 ft AGL operating altitude, 6,572 ft AMSL base station, 15 m/s design wind, ISA + 20 °C, 15-day operational requirement. Designed, built and demonstrated in under a month.
- GNVR envelope: 8 m length, 26.64 m³ volume, max diameter d = 2623 mm; nose ellipse to 1.25d, middle circle 1.25d–1.62d, tail parabola 1.62d–1.8d. The shape is noted as suited to tethered aerostats up to 1 km.
- Envelope material: lightweight yellow PVC fabric, 0.11 mm thick, 0.14 kg/m², H₂ permeability 3.75 L/m²/day at 25 cm H₂O column, break strength 1.68 kg/cm warp and 1.76 kg/cm weft. Petals joined by RF heat welding.
- Empennage: fixed surface 0.61 m², moving surface 0.13 m², fixed root/tip chord 1.45/0.86 m, moving 0.30/0.17 m, height 0.86 m; control surfaces rotate ±30°.
- Engine: 0.15 LA-S (OSMG1415), 2.49 cc, 0.41 BHP at 17,000 rpm, 0.13 kg.
- Masses: envelope 12.53 kg, airship assembly 18.14 kg, ballast 3.37 kg, total 21.51 kg. CG 3.79 m and CB 3.64 m from nose; the small offset intentionally gave mild instability for manoeuvrability.
- Flown in dry weather, mild rain and mild snowfall; low air density at altitude reduces propeller/engine performance.

### Dolman1983-Rediscovery
- As a general rule, airships use one-quarter of the fuel of an aeroplane to carry the same payload; the paper notes jet-fuel price can rise tenfold in seven years.
- Pressure airship operation: ballonets fill ~30% of hull volume on the ground and are empty at design pressure height, typically 3000 m (10,000 ft).
- Size references: largest pressure airships ever were US Navy ZPG-3W at 41,500 m³; Hindenburg nearly 200,000 m³, five times the largest non-rigid. Fixed tethered aerostats up to 11,300 m³ at up to 6 km (20,000 ft). Scientific balloons have exceeded 45 km (150,000 ft).
- Economics: 75 t heavy-lift R&D estimated $100–350m; large rigid >$100m; 25 t payload non-rigid prototype $30m or more, possibly ~$5m unit price in production of 20–50. A 20,000 m³ maritime-patrol non-rigid: $15–20m for the first, ~$5m if 50 built.
- NASA Ames (1976) study: direct operating cost claims for long-haul cargo airships ranged from 0.5 to >20 cents per ton-mile (factor 40); corrected claims were not competitive with fanjet transports.
- Goodyear had spent $7m of its own money over eight years with no orders, called airships a "negative business" and reassigned 50 engineers (15 modern airship engineers).
- Market studies cited: >1000 LTA craft for aerial logging, >100 airships for maritime patrol, similar for heavy lift; a 1977 Sodek study predicted 4000 airships in use by 1990. Passenger airships judged competitive with heavier-than-air craft over 300–400 km.

### Saint2014-WhereNext
- Aeroscraft (Aeros) planned in three versions with cargo capacities 66 t, 250 t and 500 t; maximum altitude 12,000 ft; cruising speed 115 mph; uses two-thirds less fuel than conventional aircraft, which cruise at ~500 mph.
- Variable buoyancy via COSH: helium is compressed into helium pressure envelopes (HPEs) to make the vehicle heavier on demand, removing the need for ballast exchange; diesel-electric propulsion, air-bearing landing system and vectored-thrust VTOL.
- Rigid structure of ultra-light carbon-fibre and aluminium trusses reinforced with composite tensioned cables; the Dragon Dream prototype has 200 trusses from 5.5 m to 16.8 m long.
- Aeroshell = aluminium honeycomb panels plus a skin of Mylar and lightweight fibre-based materials selected for solar reflectivity, helium retention, strength and durability. First commercial vehicle certification targeted for 2017.
- Historical figures: Graf Zeppelin flew over a million miles on 590 flights carrying >34,000 passengers; Hindenburg disaster (1937) cost 36 lives — 35 of the 97 on board plus one ground worker.

**Sources**
- Payne1981-Materials → `[The Aeronautical Journal 1981-mar vol. 85 iss. 842] Symposium on Airship Technology —Components and Installations_ Materials for airship construction{Payne, K. G. (author)}(1981,.txt`
- Li2019-TextileLaminates → `[Journal of Textile and Apparel, Technology and Management vol. 11 iss. 1] Textile laminates for high-altitude airship hull materials-a review{Li, Ang (author)_Vallabh, Rahul (auth.txt`
- Chen2019-Deflection → `[Aircraft Engineering and Aerospace Technology 2019-apr 01 vol. 91 iss. 4] Deflection analysis of the airship structure based on the tapered inflatable beam{Chen, Zheng _Zhao, Hait.txt`
- Chen2014-Poisson → `[Research Journal of Applied Sciences, Engineering and Technology ` 2014-feb 20 vol. 7 iss. 7] Deformation Evaluation Due to Poisson&_039_s Ratio Variation of Coated Fabric for Air.txt`
- Liu2014-XenonTPU → `[Journal of Wuhan University of Technology - Materials Science Edition 2014-dec 18 vol. 29 iss. 6] Effect of accelerated xenon lamp aging on the mechanical properties and structure.txt`
- Pant2014-SnowAirship → `[Journal of Aerospace Technology and Management 2014-feb 18 vol. 6 iss. 1] Design, Fabrication and Flight Demonstration of a Remotely Controlled Airship for Snow Scientists{Pant, R.txt`
- Dolman1983-Rediscovery → `[Physics in Technology 1983-jul vol. 14 iss. 4] The Rediscovery of the Airship{A. J. Dolman}(1983)[10.1088_0305-4624_14_4_301]{51805555} libgen.li.txt`
- Saint2014-WhereNext → `[Engineering &amp_ Technology 2014-dec 01 vol. 9 iss. 11] Where next for the airship_{Saint, B.}(2014)[10.1049_et.2014.1107]{72076742} libgen.li.txt`

---

## 5. Historical technical journals (1929–1936, plus 1981 and 1990)

### Airship Propulsion Methods (Teed, 1929)
- Engine weights: petrol ~2 lb/b.h.p.; R 101's compression-ignition Diesel 8 lb/b.h.p. Fuel+oil consumption: petrol 0.5 lb/b.h.p.hr, Diesel 0.38 lb/b.h.p.hr.
- Each b.h.p.hr on petrol/oil forces venting of 7.4 cu ft of hydrogen (lift 68 lb/1,000 cu ft); at 4,000 hp that is 29,412 cu ft per flight hour. Diesel: 5.6 cu ft per b.h.p.hr.
- 1 lb of paraffin-type petrol burns to 1.44 lb of water vapour. Water recovery must absorb ~3,000 BTU per h.p.hr from ~100 cu ft of exhaust gas containing <0.01% liquid water by volume.
- "Blaugas" (cracked-petroleum hydrocarbon mix, SG ~1.2 vs air) sits in fabric bags that collapse as emptied, so fuel burn causes no buoyancy change; earlier gas was ethylene (C2H4). Methane lift 34.2 lb/1,000 cu ft.
- Comparison table (assumed 4,000 hp, 70 mph, 3,000 air miles) hull space for engines+fuel: petrol alone 1,378,000 cu ft; Diesel alone 1,429,000; petrol+water recovery 1,390,000; Diesel+water recovery 1,440,000; petrol+hydrogen burning 1,228,000; Diesel+hydrogen burning 1,393,000; gas fuel alone ~987,000; gas+liquid in Diesel 1,202,774 (table OCR partly garbled).
- Author's verdict: gas fuel wins on hull space by a narrow margin, but "Diesel engines alone" (once reliable) would be best overall; hydrogen burning with crude oil is the long-term hope.

### An Airship Experiment (R 101 editorial, 1929)
- R 101 uses fineness ratio 5.5:1 with no parallel portion; the "bluff" shape is claimed not to hurt stability "but rather the reverse" (Bodensee designer's view corroborated).
- R 101's CI engines weigh 8 lb/h.p. Petrol engines were rejected for the India flight because no airworthiness certificate would be issued with petrol.
- Mooring-mast wind loads: to withstand sudden wind-direction changes while moored, the hull is affected over "something like half its length"; this dictated the general design policy.
- New valve type with practically instantaneous opening/closing and positive seating is called a major advance; a 300-mile flight was made before any stress tests.

### Modern British Airship Practice (R 101, 1929)
- Particulars: length 724 ft 3 in; max diameter 131 ft 8 in; overall height 140 ft; fineness 5½:1; volume 5,000,000 cu ft; fin area ~8,800 sq ft; gross lift ~150 tons; 2,340 hp ahead / 585 hp astern; fuel 29 tons normal + 8 tons extra; ballast 7 tons in bags + 8 tons in tanks; 52 passengers.
- Bare-hull drag coefficient 0.00725 (30-sided polygon) vs 0.0115 for R 33. Fin experiments: initial V fins raised total to 0.00985; Joukowsky-profile fins cut it to 0.00885 and raised efficiency, allowing further area reduction.
- Drag breakdown (R 101): bare hull 0.00725; fins+flaps 0.00152; control car 0.00015; engine cars 0.00081; interference 0.00055; radiators 0.00038; misc 0.00090; total 0.01156. R 33 items: hull 0.01150, fins 0.00251, engine cars 0.00277, radiators 0.00057, misc 0.00121 (R 33 total OCR corrupted).
- Structure: 15 main + 15 intermediate longitudinals; 16 gasbags; ring frames without radial bracing (Frames 3-13); ~50% of gas lift is transmitted via bulkhead attachments to the lower half of each ring.
- Pressure control designed for 4,000 ft/min (45.5 mph) climb and half that descent; a 40-in valve discharges 36,000 cu ft/min at only 2 mm water pressure. Internal pressure held 0-5 lb/sq ft static (0-2½ at full speed) rising; 0-1½ and zero descending.
- Engines: 5 × 585 hp Beardmore "Tornado" CI, 8-cyl inline, 8¼ in bore × 12 in stroke, 8 lb/hp, max 650 b.h.p., 0.385 lb/b.h.p.hr; 4 ahead = 2,340 hp; 5th has negative-pitch prop as brake. Starter: 40 hp petrol engine through 20:1 gear.
- Fuel: 224-gal tank unit = 1,870 lb with 10% clearance; feed tanks hold 8 h at normal power; a 12-in orifice with 28-gauge disc and 7 knives empties a 224-gal tank in 11 s; compressed air at 60 lb/sq in.
- Materials: steel ~25% of structure weight; rustless steel C 0.12-0.16%, Si ≤0.5%, Ni ≤1%, Cr ≥12%, lacquered; duralumin anodically oxidised.
- Accommodation: upper deck 5,550 sq ft, lower 1,750 sq ft (extendable to 4,000); 26 two-berth cabins, dining for 50; ~225 lb structure per passenger; girder work 1.2 lb/sq ft; ply covering 0.8 lb/sq ft; balsa smoking-room floor 1.1 lb/sq ft; fabric walls 0.4 lb/sq ft.

### H.M. Airship R 100 (1930)
- Dimensions: length 709 ft; max diameter 133 ft at ~266 ft from nose; gas-space height ~128 ft; overall height 133 ft (as printed); fineness 5.33:1; volume 5,600,000 cu ft; fin area incl. flaps 11,400 sq ft; gross lift 160 tons at 68 lb/1,000 cu ft; power 4,020 hp; fuel 25.7 tons; water ballast 16 tons; 100 passengers.
- Hull is a 16-sided polygon: 16 triangular longitudinals and 15 triangular transverse frames, no intermediate members. Frames are only 2 ft 6 in deep, braced by radial wiring (R 101 frames are 10 ft 6 in deep space frames).
- 15 gasbags (Nos. 14-15 interconnected); largest bag 550,000 cu ft with 16.7 tons lift; bags are three-ply cotton + two layers goldbeater's skin, built by Zeppelin at Friedrichshafen.
- Girders are Duralumin strip wound and riveted into tubes, joined by stamped Duralumin bracing pieces; axial girder is triangular forward of Frame 13 and square aft, integrated into the cruciform fin structure.
- Fins: two horizontal fins 3,100 sq ft each; top vertical fin 3,100 sq ft; lower fin 2,100 sq ft; elevator flaps 210 sq ft combined; rudders unbalanced.
- Engines: six 670 hp Rolls-Royce "Condor" IIIB in three cars (centre-line at Frame 12, wing cars at Frame 9), tandem tractor/pusher, rear engine with reverse gear; wing cars also carry a 6-cyl motor-car engine driving a 15 kW generator; forward car section ¾ ton, aft section 1 ton.
- Accommodation between Frames 5 and 6, three decks: dining saloon 864 sq ft seating 56; promenades 40 ft long, max 15 ft wide, 720 sq ft combined; lounge 540 sq ft.
- Conflicting weights: Wallis gave deadweight 86 tons and lift 156 tons at ground level; Burney states 92 tons. Launched at Howden, moored at Cardington mast in 35 min from attaching trail rope to mooring rope.

### Rigid Airship Design and Construction (Wallis, 1930)
- Hull resistance coefficient: R 33 0.012 vs R 100 0.0068; the U 721 shape is slightly better than R 100's.
- U 721 tested at fineness 4.622/1 and drawn out to 5.338/1 at the same diameter: the longer model's resistance coefficient was only 2.5% greater, indicating eddy/form losses rather than pure skin friction. R 100 fineness is 5.3307/1.
- Resistance split for the ship: hull 69%, engine cars 23%, fins 8%.
- A power egg tested alone is ~0.2% of total resistance, but attached to the hull adds 6-10% depending on location; R 100's three cars = 18%. R 33's four cars = 23%; R 38's six cars + control car = 23%.
- Fins: R 100 13% of total resistance, R 33 8%, R 38 6% (the "V" fin is aerodynamically less efficient than flat, editor notes Joukowsky profiles overcame this in R 101). Moving a fin only 18 ft fore/aft reduced its drag by 81%.
- Zeppelin mesh wiring vs R 100's variable-pitch helical wiring: a plain parallel helix loses 4-5 tons of gas space in a 5,000,000 cu ft ship; a deep unbraced frame would lose 3-4 tons.
- One gasbag should give at most 10-12% of total lift (15-16 tons in a 150-ton ship); R 100's largest gives 16.7 tons.
- Production: 43-ft girders held to ±0.01 in; only 7 dissimilar parts per girder type, 42 dissimilar Duralumin parts in the whole hull, 15 joint types; parts ordered half a million at a time; gap >0.002 in only at one or two places.
- Thin-walled Duralumin tubes cost 6s-10s/lb vs strip at 2s 10d-3s/lb, so tubes were wound and riveted from strip.
- Shear wires: ultimate strength 23 tons, circumference nearly 1¼ in, requiring a new tension meter. Fuel: 32 × 250-gal tanks, 39 lb each (22 lb internal structure), tanks+pipes 3-4% of fuel weight; 16 tons water ballast, 10 tons quick-discharge.

### The First Modern All-Metal Airship (ZMC-2, 1930)
- Hull 149 ft 5 in long, 52 ft 8 in max diameter; skin of 0.0095 in Alclad sheet sewn by riveting machine; 142 conical sheet rings; 24 longitudinals (16 aft of frame 145); 12 transverse frames (5 heavy built-up type); skin rivets 3/32 in flat-head, 2 in average spacing, 17ST alloy.
- Main frames 8 in high, 8-10 in wide at base; channels 0.025 in, webs 0.020 in, base plate 0.014 in; largest unsupported skin area 6 ft × 15 ft.
- Valves: five 20-in Gammeter valves (2 gas, 3 air), 4-in water-column blow-off pressure.
- Ballonets 22,600 and 28,000 cu ft, two-ply rubberised fabric 9 oz/sq yd; hand blower 2,200 cu ft/min covers a 250 ft/min descent.
- Fin group of 8 surfaces at frame 122: elevators limited to ~20°, lower rudder 30°; 2 wheel turns move elevators extreme up-down, 3 turns for rudders; fin covering corrugated Alclad 0.008 in.
- Lift account: empty weight 9,115 lb (skin 2,700 lb, frames 965 lb, longitudinals 420 lb); gross lift 12,242 lb at 92% helium, 60°F, 29.92 in Hg; useful load 3,127 lb; two 220 hp Wright J-5-A Whirlwind engines.
- Skin stress: max tension 610 lb in the critical case, factor of safety 5 on yield. Shenandoah at 46 mph, 6° pitch, 10 mm blow-off had FS only 1.68 in the top longitudinal; ZMC-2 at 100 mm blow-off shows over 10.
- Design blow-off pressure 100 mm water above outside pressure at the valve section; full speed 70 mph.
- Stern-section test (29 ft high, 34 ft diameter base) was set in a 50,000 lb concrete ring; pressure from 0.2 in water below to 13 in above atmosphere lifted the ring, proving the metal hull gas-tight and able to take pressure slightly below atmospheric.
- Automatic riveter: 140 rivets/min; typically 200 ft of seam (28,800 rivets) per 8 h, max 40,000 rivets in 8 h. The final joining seam, hand-riveted, took two men two months; the machine could have done it in 6 h.
- Inflation used CO2 then helium with caustic scrubber: CO2 inflow never above 12,000 cu ft/h; final CO2 99.4%; after helium, O2 ≤0.1%, CO2 2.3%.
- LZ 128 (1930 proposal): 126,000 m³ (4,450,000 cu ft) vs Graf Zeppelin 105,000 m³; diameter enlarged to 38 m (124 ft 7 in) from 30.5 m (100 ft); length kept 235 m (771 ft), limited by the Friedrichshafen shed; fineness 6.2:1 vs 7.7:1. Wire-braced frames retained for now; Graf has 14 main + 14 intermediate longitudinals (28-sided section), 17 transverse frames at 15 m spacing, 17 hydrogen bags plus 12 Blaugas bags.

### The Airship Disaster (R 101, 1930)
- Wreck site was less than 400 ft above sea level, not the 600-700 ft first stated; Beauvais pressure at 2 a.m. was almost the same as Cardington's at 6 p.m. the previous evening.
- The ship had settled at a steady 1,500 ft. Down-currents are rejected as the cause (no evidence of vertical air movement), and structural failure deemed "exceedingly remote" with elevators shown intact by photographs; the conclusion is that gas leakage led to the crash.
- Thin on new numbers; mostly editorial and names of the lost experts.

### A Sane Airship Policy (1931)
- After R 101, R 100 was to be refitted as a research ship (new outer cover, possibly new gasbags) and no new ships built. Three-year programme: £120,000 first year, £130,000 second, not exceeding £140,000 in the third; the Government Economy Committee wanted expenditure limited to £20,000 a year.
- Research priorities named: control, fabric, valves, structural design, mechanical handling (ground handling is called the key to commercial development), and experimenting with R 101's valves and "parachute" netting on R 100 gasbags.

### The Latest Rigid Airship (Akron ZRS-4, 1931)
- Akron is a compromise between Zeppelin practice and R 101's innovations: 36 longitudinals along most of the hull (24 near the tail) vs "only 14" in R 101 (R 101 article elsewhere says 15 main girders - discrepancy), no intermediate members on R 100 (16 longitudinals, 15 frames), 12 main frames spaced 74 ft near the centre with three intermediate frames between each pair.
- Standard girders are four-sided box type 10 in deep; main frames made from three such girders form triangular-section frames 6 ft deep, apex inwards, vs ~10 ft for R 101's main frames.
- Akron particulars: 6,500,000 cu ft gas, 785 ft long, 148 ft 6 in high, 132 ft 11 in max diameter, fineness 5.8:1, gross lift 180 tons with helium, tare 99 tons, useful lift 81 tons, 8 × 560 hp Maybach, 4,480 hp total.
- Comparative table values (OCR of columns uncertain): Graf Zeppelin 3,700,000 cu ft, 776 ft, 7.7:1, 110 tons gross lift; R 100 5,500,000 cu ft, 719 ft, 5.3:1, 156.5 tons gross, 103.5 tons tare, 53 tons useful; R 101 "after alteration" 5,155,000 cu ft, 777 ft, 5.9:1, 167 tons gross, 117.9 tons tare, 49.3 tons useful.
- Dynamic lift at 12° inclination and 80 mph reported as 15 tons.
- Gasbags: largest ~120 ft diameter, 74 ft long, 900,000 cu ft; no goldbeater's skin - six experimental bags with rubber-latex coats, six with gelatine + rubber-latex, both paraffin-finished on 2-oz cotton fabric.
- Outer cover in panels 74 ft by 24 ft or 12 ft; cotton breaking strain 60 lb/sq in, rising to 84 lb/sq in after doping; four doped coats, two outer with aluminium pigment.
- Valves 32 in diameter, releasing 30,000 cu ft/min, sized for a 4,000 ft/min (45.5 mph) rise (hailstones ¼ in).
- Fins: 120 ft long, 35 ft chord at widest point, ~4 ft max thickness at root; flaps chord 15 ft with aerodynamic balance.
- Internal aircraft hangar: floor 74 ft long × 16 ft high spanning 60 ft; T-shaped hatch 40 ft × 32 ft.
- Engines: Maybach VL-2 12-cyl 60° vee, 560 hp at 1,600 rpm, compression ratio 7:1, 2,520 lb = 4.5 lb/hp; 16 ft two-bladed wooden props via 17 ft shafts, reduction 7:4, prop speed 915 rpm, bevel housing rotatable 90°.
- Shed: 1,175 ft long between doors, 325 ft wide, 197½ ft high, 364,000 sq ft clear floor; doors 202 ft high × 214 ft long, ~600 tons each on forty 27-in wheels; two 10-ton side trolleys with 1,000 ft of cable; mooring mast on three caterpillar tractors tows at 2 mph.

### The New Airship (1936)
- LZ 129 Hindenburg uses 800-900 hp Daimler-Benz compression-ignition engines; LZ 128 design was discarded, and the main braced-and-strutted frame type dates back to wartime L.33-class Zeppelins.
- Power cars are set at a small angle to the centreline so slipstream is taken away from the hull; Hindenburg crossed Lakehurst-Frankfurt in 48 h, the second return in just over 53 h.
- Notes R 100 "proved adequately strong and satisfactory" until the decision to break her up - a counter to the assumption that only Zeppelins survived regular operation.

### The Zeppelin Airship LZ 129 (Dörr, 1936)
- Principal dimensions: length 245 m (800 ft); max diameter 41.20 m (135 ft); greatest height on landing wheels 44.7 m (147 ft); greatest diameter across airscrews 46.8 m (154 ft); nominal gas capacity 190,000 m³ (6,710,000 cu ft). Fineness-ratio value is lost in OCR.
- Structure: 15 main transverse frames at ~15 m (50 ft) spacing with two intermediate frames between each; 36-sided polygon; triangular girders with hexagonal open-channel longitudinals and lightened strut webs. Zeppelin tradition of 35+ years retained.
- 16 gasbags; 14 automatic pressure-release valves and 14 manoeuvring valves; bag permeability <100 c.c./m²/24 h (the printed imperial conversion is inconsistent). Hydrogen used, with dual helium/hydrogen bag schemes considered.
- Power: four Daimler-Benz "LOFS" 16-cyl vee CI engines, normal 800-900 hp, target ≤180 gr/hp/hr. Engine cars 48 m (157 ft) apart, inclined 4° to the axis; duralumin mounts 0.8 m (2 ft 8 in) high; 2:1 reduction; four-bladed wooden Heine airscrews 6 m (20 ft) diameter (Graf Zeppelin 4.2 m / 14 ft).
- Fuel: 32 × 2,500 L tanks plus 4 × 1,250 L, 2 × 850 L, 4 × 800 L, total nearly 90,000 L (19,800 gal); the whole 60 tons can be refuelled in six hours through 40-60 mm hoses.
- Trial flights: 125 km/h (78 mph) at 170 gr/hp/hr; remarkably free of vibration and noise.
- Ballast: instant-release fabric bags 8 × 500 kg (110 gal) in bow and stern; main tanks 13 × 2,500 L and 2 × 2,000 L.
- Electric plant: two 45-50 hp CI engines, two 30 kW generators; 220 V system with 190 lights, 24 V emergency with 175 lights.
- Control car just under 9 m (30 ft) long, max width 2.5 m (8 ft). Passenger accommodation: 50 berths in 25 two-berth cabins; saloons 14 m × 4 m; smoking room ~25 m² (270 sq ft).
- Engine development: crankcase of hardened gamma silumin, nine-bearing crankshaft, roller-bearing big ends; two non-stop 150-h endurance runs plus a 60-h acceptance test; consumption under 170 gr/b.h.p.hr in the main range.

### Airship Technology (1981)
- Historical claims: Zeppelins crossed oceans to timetable and survived gales over 80 mph; Zeppelins carried well over 60,000 people; 148 German airships built 1911-1938 and 79 British 1902-1931; convoys shadowed by airships lost not one vessel to submarine attack; R 101 lost 5 October 1930, Hindenburg 6 May 1937 at Lakehurst.
- ThunderColt AS 80 thermal airship: 75,000 cu ft hot-air envelope; fineness ratio 2.5 for pitch stability; ICI rip-stop nylon 60 g/m²; X-form fins instead of cruciform, claimed to reduce propeller wash by 4.5%; propane burner 24 million BTU; Honda CX500 50 kW engine; ducted fixed-pitch propeller claimed +24% efficiency; 5 kW pressurisation unit; crew of three.

### SKF Linear Actuators (1990)
- Thunder & Colt GA42: non-rigid envelope of 42,000 cu ft, two-man crew, seven hours endurance between refuelling.
- Electric linear actuators on rigid tail parts replace wire-and-pulley runs, avoiding envelope-flex-induced loss of control; paired elevator actuators are synchronised electronically (no mechanical link) to prevent corkscrew; rudder uses one 12 V DC actuator with manual relay back-up; all have friction clutches and IP54 covers.

**Sources**
- Propulsion Methods (Teed, 1929) → `[Aircraft Engineering and Aerospace Technology 1929-oct vol. 1 iss. 10] Airship Propulsion Methods{Teed, Major P.L.}(1929)[10.1108_eb029214]{58560163} libgen.li.txt`
- R 101 experiment (1929) → `[Aircraft Engineering and Aerospace Technology 1929-sep vol. 1 iss. 9] An Airship Experiment(1929)[10.1108_eb029198]{57933630} libgen.li.txt`
- R 101 practice (1929) → `[Aircraft Engineering and Aerospace Technology 1929-sep vol. 1 iss. 9] Modern British Airship Practice(1929)[10.1108_eb029202]{58408071} libgen.li.txt`
- R 100 (1930) → `[Aircraft Engineering and Aerospace Technology 1930-jan vol. 2 iss. 1] H.M. Airship R 100—A Description(1930)[10.1108_eb029223]{65539076} libgen.li.txt`
- Wallis design (1930) → `[Aircraft Engineering and Aerospace Technology 1930-jan vol. 2 iss. 1] Rigid Airship Design and Construction{Wallis, B.N.}(1930)[10.1108_eb029222]{63105049} libgen.li.txt`
- ZMC-2 (1930) → `[Aircraft Engineering and Aerospace Technology 1930-jun vol. 2 iss. 6] The First Modern All‐Metal Airship(1930)[10.1108_eb029278]{63105054} libgen.li.txt`
- R 101 disaster (1930) → `[Aircraft Engineering and Aerospace Technology 1930-nov vol. 2 iss. 11] The Airship Disaster(1930)[10.1108_eb029331]{65338108} libgen.li.txt`
- Policy (1931) → `[Aircraft Engineering and Aerospace Technology 1931-jun vol. 3 iss. 6] A Sane Airship Policy(1931)[10.1108_eb029404]{64025147} libgen.li.txt`
- Akron (1931) → `[Aircraft Engineering and Aerospace Technology 1931-nov vol. 3 iss. 11] The Latest Rigid Airship(1931)[10.1108_eb029469]{63105062} libgen.li.txt`
- New Airship (1936) → `[Aircraft Engineering and Aerospace Technology 1936-jun vol. 8 iss. 6] The New Airship(1936)[10.1108_eb030053]{58727985} libgen.li.txt`
- LZ 129 (Dörr, 1936) → `[Aircraft Engineering and Aerospace Technology 1936-jun vol. 8 iss. 6] The Zeppelin Airship LZ 129{Dörr, W.E.}(1936)[10.1108_eb030056]{58727986} libgen.li.txt`
- Airship Technology (1981) → `[Aircraft Engineering and Aerospace Technology 1981-jun vol. 53 iss. 6] Airship Technology(1981)[10.1108_eb035732]{58180022} libgen.li.txt`
- SKF GA42 (1990) → `[Aircraft Engineering and Aerospace Technology 1990-jan vol. 62 iss. 1] SKF Linear Actuators Prevent Stability Problems on New Airship(1990)[10.1108_eb036890]{58360357} libgen.li.txt`

---

## 6. History, the R 101 investigation, and book reviews

### Lawton (R101 paper)
- B. Lawton, "R101 Airship Disaster and the Broken Elevator Cable," *Int. J. for the History of Engineering & Technology* 87:1 (2017), 96–124, doi:10.1080/17581206.2017.1329996.
- HMA R101 came down and burned near Beauvais, France, on 5 Oct 1930. She slipped from the tower at 18:36 on 4 Oct with 54 people aboard; the crash table gives 02:10 at Allonne, the investigation section 02:09. The abstract says "only six survivors"; the text says "killing all but eight on board, two of whom died later in hospital."
- The disaster ended British involvement in the development of large airships.
- Dimensions are given as 790 ft long and 145 ft high, yet the wreck analysis speaks of "her original length of 777 ft" and a hull 88 ft shorter after telescoping/buckling – the paper is internally inconsistent.
- Design: 5 million cu ft, about 150 tons of lift (some 30% more than Graf Zeppelin), max 70 mph, cruise 63 mph, accommodation for 100, planned structure weight 90 tons and useful lift 60 tons (40%).
- Weight (tons, gross/fixed/disposable): proposed 153 / 67 / 86 (56%); completed 148.6 / 109.9 / 38.7 (26%); extended 167.2 / 113.7 / 53.5 (32%). Five diesels delivered 585 bhp each against 650 promised and accounted for only 5 tons of excess weight.
- Lift was extended by a 45-ft bay and larger gasbags; enlarged bags chafed against protruding nuts and bolts, producing "many hundreds of small holes"; the helm servo was removed to save weight and later "seen as a mistake."
- Programme: Sir Samuel Hoare told the Imperial Economic Conference in Oct 1923 that six 5-million-cu ft airships would be privately built; the May 1924 plan under Labour's Lord Thomson cut this to two – R101 at Cardington ("Socialist ship") and R100 at Howden ("Capitalist ship").
- R100 comparison: gross 156.5 t, weight 105.5 t, disposable 51 t (32.6%); 29 July 1930 Cardington–Montreal, 3364 miles in 79 hours against the wind; returned 16 Aug in 57 h 5 min with some 10 tons of fuel left.
- Political pressure: Lord Thomson, 14 July 1930: "I must insist on the programme for the Indian Flight being adhered to…". Bairstow issued the airworthiness certificate before finishing his review of the stress calculations, which was completed only after the crash.
- Court of Inquiry: Sir John Simon, with Lt Col J. T. C. Moore-Brabazon and Prof. C. E. Inglis as assessors; sat 28 Oct–5 Dec 1930; some 42 witnesses; report to Parliament March 1931 (Cmd 3825). Simon's policy was that none of the deceased was to be blamed.
- Wreck evidence: no main structure failed in the air; impact was 15–25° nose down; she slid 60–70 ft; elevator drums in the control cabin and at frame 15 were practically at full "up".
- Elevator cable: six strands of 12 galvanised wires, each 0.0154 in diameter, fibre core; steel 0.52% C, 0.1% Si, 120 t/in² tensile. Five strands broke 1½ in from the splice, one ½ in from the splice end. Specified breaking load 23 cwt; a 15 cwt check cable failed at 17.35 cwt.
- Heat damage: zinc (mp 420°C) melted over only ~6 in. W. E. Woodward (Cambridge metallurgy lecturer) heated a new cable under 1.6 cwt in a hydrogen flame at 900°C; it fractured after 1½ min, which he took to show the cable broke in the post-crash hydrogen fire. The Court accepted this and discarded the cable as a cause.
- Lawton's objection: the control room (frame 6) moved ~45 ft toward frame 15 in the crash. With a pre-crash break both drums stay full "up" (as found); with a post-crash break the elevator would fall and unwind the auxiliary drum. He argues the cable broke in flight, at full-up elevator during the pull-out from the first dive, causing the second, fatal dive.
- His Mathcad model (NPL equations, 5th-order Runge-Kutta, 0.01 s steps, Booth's 4.2 t heaviness and 13.5 t ballast) gives impact angles of −21.9° (930 ft loss) and −20.7° (1230 ft), or −25.3°/−25.1° with trapped hydrogen – all within the Court's 15–25°.
- The NPL itself could not reach 15–25°: only ~13.5° nose down after 1500 ft, and an undamaged ship with identical inputs dipped only 5° and lost 140 ft.
- Had the cable stayed intact, the model shows recovery was possible by dropping ballast and keeping power – as R33 did in 1921 (tail-down descent of 500 ft, recovered with elevator hard down, ballast dropped, engines speeded up; T. E. Greenstreet's evidence).
- Proposed fracture cause: hydrogen embrittlement/galvanic corrosion of the zinc-plated cable (zinc is anodic to steel; a 27 cwt cable broke at 22 cwt in test, the manufacturer blaming zinc corrosion). High-strength steel (0.5% C, 120 ton/in²) needs only a few ppm of hydrogen.
- Weather correction: Masefield's *To Ride the Storm* "exaggerates the weather"; it was a gale (Beaufort 6), not a storm (70 mph). Airspeed 62.3 mph against 30 mph headwinds gusting to 45 mph gave 20.2 mph ground speed just before impact.
- An American/German report to Goodyear-Zeppelin called the weakness design-specific (rainwater through bow openings, moisture-sensitive gasbag cement, leaking forward bags, insufficient bag clearance) and said that with helium "there would have been no loss of life"; the US then held the only large helium production as a strategic reserve.
- Worth citing: Simon et al., *Report of the R.101 Inquiry* (HMSO, Cmd 3825, 1931); D. H. Williams & A. R. Collar, *The Motion of H.M.A. R.101 Under Certain Assumed Conditions*, R&M 1401 (May 1931); P. Davidson, "The R.101 Story," *Journal of Aeronautical History* 2015/02, pp. 43–167; Masefield, *To Ride the Storm* (1982); Auckland & Light, Bristol Univ. student report 306 (1984); Spanner, *The Tragedy of R101* (1931).

### Capelotti review (JSTOR)
- Review by Carroll V. Glines, *Technology and Culture* 41:4 (Oct 2000), 845–846, of P. J. Capelotti, *By Airship to the North Pole: An Archaeology of Human Exploration* (New Brunswick, NJ: Rutgers University Press, 1999; xix+209 pp., $26).
- Salomon Andrée (Swede) had flown balloons from 1893 and tried for the pole in 1897 from Danes Island, Spitsbergen, launching the *Eagle* with two companions.
- Their bodies were not found for more than 33 years; the retrieved artifacts (carrier-pigeon messages, undeveloped film, diaries) showed they had been aloft three days and travelled less than 300 miles.
- Walter Wellman, a *Chicago Record-Herald* reporter, brought the first powered airship to Danes Island in 1906; engine trouble prevented a launch. In 1907, with a new engine, he flew about 15 miles; he returned in 1909 for a final short, unsuccessful flight and gave up after Frederick Cook claimed the pole on foot.
- Capelotti uses the archeological record as a "screen" to test the contradictory newspaper texts; where he could check Wellman's descriptions, Wellman "came out badly" on the airship cars but "just fine" on hydrogen generation.

### Zeppelin! review (JSTOR)
- Review by Scott W. Palmer, *Technology and Culture* 43:4 (Oct 2002), 816–817, of Guillaume de Syon, *Zeppelin! Germany and the Airship, 1900–1939* (Baltimore: Johns Hopkins University Press, 2001; xi+295 pp., $29.95).
- Opens with the July 1931 Leningrad visit of LZ-127 Graf Zeppelin, which spurred a Soviet campaign for giant dirigibles; the effort to build a "Red Zeppelin" "produced no meaningful results."
- Six chapters trace the airship's "technological composition and symbolic representation" from unproven dirigible to national symbol by 1914; WWI; interwar economics under Hugo Eckener; the Nazi attempt to use the "Zeppelin sublime" before the programme was disbanded in the spring of 1940 in favour of airplanes.
- Uses David Nye's "technological sublime"; the reviewer's only criticism is that the "Essay on Sources and Methods" replaced rather than supplemented an enumerated bibliography.

### Capelotti review (MUSE)
- Same review as the JSTOR Capelotti file (identical text by Carroll V. Glines, *T&C* 41:4, 845–846); this scan is cleaner. DOI 10.1353/tech.2000.0153, https://muse.jhu.edu/article/33612.

### Zeppelin! review (MUSE)
- Same review as the JSTOR Zeppelin! file (Scott W. Palmer, *T&C* 43:4, 816–817); DOI 10.1353/tech.2002.0178, https://muse.jhu.edu/article/34033.

### Swinfield review (Crouch)
- Tom D. Crouch, *Technology and Culture* 55:2 (Apr 2014), 501–502, reviewing John Swinfield, *Airship Design, Development, and Disaster* (Annapolis, MD: Naval Institute Press, 2012; 352 pp., $45.95).
- "A good book with a misleading title": it is really a history of the British airship – 3 pages on early French/German ships, 21 of 352 pages on all US blimps/semi-rigids/rigids, 10 pages on Graf Zeppelin and Hindenburg.
- 1906–13: E. T. Willows, Samuel Cowdery ("Cody"), and the Admiralty's Mayfly ("Won't fly," Churchill), which broke in two while being taken from its hangar for its first flight (p. 36).
- R-34's round-trip transatlantic flight in 1919 seemed to herald ocean air routes; R-38 broke up over the Humber two years later.
- Imperial Airship Scheme: from Commander Sir Charles Dennistoun Burney's idea to the 1930 R-101 crash – "Ambition outstripped capability" and "Wretched politics played its part" (p. 245).
- Crouch writes that "a Labor government replaced the Tories in 1923"; the Higham review and the Lawton paper place the two-ship plan in May 1924 – a dating discrepancy worth flagging.
- Airship Guarantee Company is described as a government-subsidized division of Vickers; the press framed R-100 vs R-101 as "capitalist" vs "socialist."
- Personalities: George Herbert Scott (R-34 pilot, drinker), Sefton Brancker (monocle), Barnes Wallis (R-100 lead), Neville Norway Shute (as spelled; *Slide Rule*, 1954).
- Says Lord Thomson, Scott and Brancker were "among the forty-seven who lost their lives"; the Lawton paper's 54 aboard and 6 survivors imply 48 dead – the numbers conflict.
- Will not replace Higham's *The British Rigid Airship, 1908–1931* (1961), but draws on new interviews and unpublished personal correspondence.

### Higham review (Topping)
- A. D. Topping, *Technology and Culture* 6:2 (Spring 1965), 312–315, reviewing Robin Higham, *The British Rigid Airship, 1908–1931: A Study in Weapons Policy* (London: G. T. Foulis, 1961; xxiv+426 pp., 73 photographs, folding plate, end-paper maps, $9.00).
- Mayfly (No. 1) was crippled in 1911 before it flew; Britain abandoned rigids until a 1912 Zeppelin scare. No. 9 was begun, cancelled by Churchill in March 1915, and the decision reversed three months later after Balfour replaced him; erected from autumn 1915, she flew 16 Nov 1916 – the first British rigid to fly.
- Design work on a 4,250,000 cu ft rigid started 8 Nov 1919, expecting the US Navy to buy a larger ship after accepting R-38. The Navy declined; on 1 Aug 1921 the airship service's shutdown was announced, before R-38 broke up.
- Burney's scheme for six commercial airships (originated 1920–21) was accepted in 1923; a Labour government replaced the Conservatives; on 14 May 1924 PM MacDonald announced only two ships – Cardington (R-101) and Airship Guarantee Company/Vickers at Howden (R-100) – turning it into a "capitalistic" vs "socialistic" competition. The Conservatives regained power 7 Nov 1924, a week after the contract was signed.
- After R-101's loss, plans for an 8,300,000 cu ft R-102 came to nothing; R-100 was scrapped.
- Higham's conclusion: "the rigid airship was a weapon which had a place in the national armoury and should have been developed and employed from 1908 to about 1935" (restricted to hydrogen-filled military ships). The "crucial lesson" was that "no technical programme can ever succeed without continuity of direction, application, and funds."
- Mayfly's 371-ft experimental section compared wood, half-wood/half-aluminium, and all-aluminium frames; wood was best but the Admiralty insisted on metal. Duralumin (available late 1909) was at once adopted by Vickers, making Mayfly the first airship to use it; the first duralumin Zeppelin, LZ-26, flew only in December 1914. Wire bracing failed once every 1 h 20 min, later once every 4 h; the water-recovery system was discarded as too heavy.
- Reviewer disputes Higham's claim that E. T. Willows' 1905 work was "the first practical private airship in modern Britain": Stanley Spencer flew an airship in 1902 (J. M. Bacon, *The Dominion of the Air*, London 1902, pp. 338–39).
- Anecdote to verify before repeating: R-101's outer cover was weakened by workers urinating on it rather than climbing "the 150-odd feet to the toilets."
- No one seems to know who really designed R-38 (nominally C. I. R. Campbell, but he had many administrative duties). The index omits L-64 and L-71, the two German Zeppelins claimed by Britain after WWI.

**Sources**
- Lawton (R101 paper) → `[International Journal for the History of Engineering &amp_ Technology 2017-jan 02 vol. 87 iss. 1] R101 Airship Disaster and the Broken Elevator Cable{Lawton, B.}(2017)[10.1080_175.txt`
- Capelotti review (JSTOR) → `[Technology and Culture 2000-oct vol. 41 iss. 4] By Airship to the North Pole_ An Archaeology of Human Explorationby P. J. Capelotti{Review by_ Carroll V. Glines}(2000)[10.2307_251.txt`
- Zeppelin! review (JSTOR) → `[Technology and Culture 2002-oct vol. 43 iss. 4] Kitchen Technologies __ Zeppelin! Germany and the Airship, 1900-1939by Guillaume de Syon{Review by_ Scott W. Palmer}(2002)[10.2307_.txt`
- Capelotti review (MUSE) → `[Technology and Culture vol. 41 iss. 4] By Airship to the North Pole_ An Archaeology of Human Exploration (review){Glines, Carroll V.}(2000)[10.1353_tech.2000.0153]{86185842} libge.txt`
- Zeppelin! review (MUSE) → `[Technology and Culture vol. 43 iss. 4] Zeppelin! Germany and the Airship, 1900-1939 (review){Palmer, Scott W.}(2002)[10.1353_tech.2002.0178]{89702362} libgen.li.txt`
- Swinfield review (Crouch) → `[Technology and Culture vol. 55 iss. 2] Airship Design, Development, and Disaster by John Swinfield{Crouch, Tom D.}(2014)[10.1353_tech.2014.0048]{78918341} libgen.li.txt`
- Higham review (Topping) → `[Technology and Culture vol. 6 iss. 2] The British Rigid Airship, 1908-1931_ A Study in Weapons Policyby Robin Higham{Review by_ A. D. Topping}(1965)[10.2307_3101107]{33129650} lib.txt`

---

## 7. Files skipped or deduplicated

- `Airship_Technology.txt`, the 1999 Khoury & Gillett book, and the 2007 Chinese edition `飞艇技术` → already covered by `library/Airship_Technology.md`.
- The two bionic-design files are byte-identical (same MD5); only one paper.
- The two Capelotti reviews and the two Zeppelin! reviews are the same texts from JSTOR and MUSE; cite one.

## 8. Data conflicts and things to verify before reuse

- **R 100 volume:** 5,600,000 cu ft (1930 description) vs 5,500,000 cu ft (1931 comparative table); deadweight 86 t (Wallis) vs 92 t (Burney).
- **R 101 volume:** 5,000,000 cu ft (1929 practice article) vs 5,155,000 cu ft "after alteration" (1931 table).
- **R 101 casualties:** "six survivors" (abstract), "all but eight" (text), "seven survivors" (inquiry section), 47 dead (2014 review). Use a primary source.
- **R 101 length:** 790 ft vs 777 ft (original) in the same 2017 paper; the wreck was 88 ft shorter.
- **R 101 longitudinal count:** 15 (1929 article) vs "only 14" (Akron article).
- **"Conservative government in 1923 / two-ship plan":** Crouch says a Labour government replaced the Tories in 1923; Higham/Topping and Lawton date the two-ship decision to May 1924. The 1923 election installed the first Labour government in January 1924, so the 1924 dating is likely right.
- **Tank-test drag coefficient conventions:** historical "resistance coefficients" (0.0068–0.012) are much lower than the game's `hullBaseCdVol` 0.0175. Different reference areas and model Reynolds numbers are the likely cause; compare conventions before changing any game constant.
- **Bionic drag:** the text claims lower drag but its own table shows higher Cd than the HAA for every α.
- **Malek hybrid airship:** abstract says 5 m "length", Table 1 says 5 m height / 1.4 m length.
- **Saeed gain table:** OCR-paired values are partly reconstructed; re-check before use.
- **Pant snow airship:** fabric permeability is quoted for H₂, while the real design used... the paper's gas is as printed; do not silently assume helium.

## 9. Suggested follow-ups

1. **Engine-car drag term** in `game/src/physics.ts`: the 1930 analysis puts engine cars at ~23% of total resistance, a bigger term than fins. Compare with the current component budget before changing anything.
2. **Fin lift carry-over**: LOTTE shows fins roughly triple hull lift; the game models fin restoring moment separately from hull Munk moment. A carry-over factor is a candidate model improvement (with the 7° stable / 25° stall anchors).
3. **Added-inertia cross-check**: our `m_added·a²/5` equals Ashraf's `m̄(l²+d²)/20` in the slender limit — worth a comment/test citing that paper.
4. **Actuator limits**: adopt Wang's rudder ±25° / ±20°/s and prop lag ~5 s as named limits in the flight model instead of the current implicit caps.
5. **Materials catalogue**: Payne's 1977/1980 envelope specs (295/360 g/m², permeability 5/1 L/m²/24h) and Li's Zylon/Al-Tedlar laminate data are directly comparable to `materials_catalogue/README.md`; reconcile the installed-vs-bare numbers.
6. **R 101 facts**: pick a primary source for the death toll and the length before updating `AIRSHIP_HISTORY.md`; Lawton's Cmd 3825 citation is the right anchor.
7. **Solar model**: PV-SIZING-2018's irradiance figures (342/370 W/m² at 4.5 km; 397/440 at 20 km) and cell-option table are ready-made for the Phase 5 solar sizing step in `GAME.md`.
8. **PP flight strategy**: the position-potential result could become a stratospheric mission mode or an autopilot option once the flight sim's mission layer exists.
9. **Historical presets**: the R 100/R 101/Akron/LZ 129 specs above could seed the Phase 8 backtest harness (`HISTORICAL_AIRSHIPS`), each with its source article and the known discrepancies noted.

---

*Extraction method: six themed batches over 55 OCR texts; every finding was attributed by the extracting reader to its source file, and a sample of headline numbers (LOTTE geometry, Payne 295 g/m², the 11 N thruster limit, the R 101 hull drag coefficient, LZ 129 gas capacity, the endurance-paper baseline volume) was re-checked against the original scans by grep before this document was committed.*
