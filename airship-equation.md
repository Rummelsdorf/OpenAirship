# The "Airship Equation"

> **Scope.** This note derives first-order buoyancy and scaling relations for a
> conventional atmospheric airship. It treats the envelope as a thin shell with
> constant areal density. Structural strength, wind loads, thermal effects, and
> altitude expansion are discussed as limits in §4; they are what turn the
> scaling law into an engineering constraint.

## 1. The airship equation: buoyancy

The starting point is Archimedes' principle. The **net** upward force is the
weight of the displaced air minus the weight of the lifting gas:

$$
F_{\text{lift}} = (\rho_{\text{air}}-\rho_{\text{gas}})gV
$$

where:

| Symbol | Meaning | SI unit |
| --- | --- | --- |
| $\rho_{\text{air}}$ | density of the surrounding air | kg/m³ |
| $\rho_{\text{gas}}$ | density of the lifting gas | kg/m³ |
| $g$ | gravitational acceleration (≈ 9.81) | m/s² |
| $V$ | volume of lifting gas | m³ |
| $F_{\text{lift}}$ | net buoyant force | N |

Because the weight of the gas is already subtracted, this is **net lift**. Do
not subtract $m_{\text{gas}}g$ a second time.

At ISA sea level (15 °C, 101.325 kPa) the numbers are approximately:

| Gas | $\rho$ (kg/m³) | Net lift mass per m³ (kg/m³) |
| --- | --- | --- |
| Air | 1.225 | — |
| Helium | 0.169 | 1.056 |
| Hydrogen | 0.085 | 1.140 |

Hydrogen therefore gives about **8 % more lift per unit volume** than helium.
The trade-off is flammability, not lift.

The maximum payload follows from a mass balance (the factor $g$ cancels):

$$
\boxed{
m_{\text{payload}} =
(\rho_{\text{air}}-\rho_{\text{gas}})V
-m_{\text{structure}}
-m_{\text{systems}}
}
$$

where:

- $m_{\text{structure}}$ includes the envelope, frame, fins, ballonets,
  gondola, and landing gear;
- $m_{\text{systems}}$ includes propulsion, power and energy storage,
  avionics, ballast, crew, consumables, and payload support.

If the result is negative, the vehicle cannot carry that payload; if it is
negative enough, it cannot lift itself.

**Worked example.** For $V = 100{,}000\ \text{m}^3$ of helium at sea level,

$$
m_{\text{net}} \approx 1.056 \times 100{,}000 \approx 105{,}600\ \text{kg}.
$$

If structure and systems together weigh 60,000 kg, the ideal payload is about
45,600 kg. Real airships have much lower payload fractions because structure
and systems are heavy and because lift falls with altitude.

**Altitude matters.** $\rho_{\text{air}}$ decreases roughly exponentially with
height: about 0.736 kg/m³ at 5 km, 0.088 kg/m³ at 20 km, and 0.018 kg/m³ at
30 km. The same envelope volume therefore produces far less lift at altitude,
while the gas expands. This is covered in §4.

## 2. The scaling law

Consider a geometrically similar family of airships, with every linear
dimension scaled by a factor $L$ (or $\lambda$).

| Property | Scaling | Notes |
| --- | --- | --- |
| Volume (buoyancy) | $L^3$ | |
| Envelope surface area | $L^2$ | |
| Envelope mass (constant areal density) | $L^2$ | assumes constant $\sigma$ |
| Internal structure / frame | $L^2$ to $L^3$ | depends on structural concept |
| Gross lift | $L^3$ | |
| Payload (ideal) | approaches $L^3$ for large $L$ | after subtracting the $L^2$ terms |
| Surface-to-volume ratio | $1/L$ | |
| Drag at constant speed | $L^2$ | $D=\tfrac12\rho v^2 C_d A$ |
| Power at constant speed | $L^2$ | $P = Dv$ |

This gives airships a potentially very favorable scaling characteristic:
buoyancy increases with the cube of size, while envelope mass can increase with
the square of size. In an idealized thin-envelope airship, larger vehicles can
therefore carry a greater fraction of their total mass as payload.

This is a **best-case** result. It assumes:

- constant envelope areal density (no thickness increase for pressure or
  strength),
- constant shape, lifting gas, and atmospheric conditions,
- structure mass growing no faster than $L^2$,
- no new load paths, certification-driven mass, or ground-handling limits.

In practice, rigid frames, fins, landing gear, and gust loads can grow closer to
$L^2$–$L^3$. The scaling law is a direction, not a guarantee.

Also note that in the idealized model, payload grows without bound as $L$
increases. The real question is where the $L^2$ terms, structural limits, and
non-linear costs overtake the benefit.

## 3. An approximate airship scaling equation

Assume:

- geometrically similar airships,
- constant envelope material and thickness,
- constant lifting gas and atmospheric conditions.

Let:

$$
V=kL^3
$$

$$
A=cL^2
$$

Envelope mass:

$$
m_{\text{envelope}}=\sigma cL^2
$$

where $\sigma$ is the **finished** areal density of the envelope, including
film, fabric, coatings, seams, and load tapes. Typical values are roughly
100–300 g/m² for high-altitude balloon films and 250–600 g/m² for airship
envelope laminates; confirm with supplier data.

Then:

$$
\boxed{
m_{\text{payload}}(L)=
(\rho_{\text{air}}-\rho_{\text{gas}})kL^3
-\sigma cL^2
-m_{\text{other}}(L)
}
$$

where $m_{\text{other}}$ includes propulsion, power, avionics, ballast, crew,
consumables, and any fixed payload support. This is a useful first-order
airship scaling equation.

If $m_{\text{other}}$ is constant, the expression has a **minimum**, not a
maximum, at

$$
L^* = \frac{2\sigma c}{3(\rho_{\text{air}}-\rho_{\text{gas}})k}.
$$

Beyond $L^*$ the cubic term dominates and payload grows. That is exactly why
the simple model predicts ever-larger airships, and why structural limits must
be added before the equation can predict a real maximum.

## 4. Why airships cannot simply become arbitrarily large

### 4.1 Structural loads

- Bending moments from the buoyancy distribution, gondola and fin loads, wind
  shear, and gusts.
- Envelope hoop stress of order $\sigma_h \approx pD/(2t)$; a
  pressure-stabilized envelope needs sufficient thickness or internal pressure.
- Buckling of frames and stiffeners; fin attachment loads; landing gear loads.
- Fatigue, damage tolerance, and lightning protection.

### 4.2 Envelope stability and gas management

- The envelope must maintain its shape under aerodynamic and environmental
  loads.
- **Ballonets** (air-filled bags inside the envelope) compensate for gas
  expansion and contraction, but only over a limited altitude band.
- Pressure-relief valves, emergency venting, and ballast drop are required for
  altitude control.
- A sealed envelope operating from sea level to 30 km would need a volume
  expansion ratio of about **65:1** ($\rho_{\text{air}}$ falls from 1.225 to
  0.0184 kg/m³). A single conventional envelope cannot do this; stratospheric
  airships use superpressure balloons or vent gas. This is a key reason a
  30 km target is a different design class from a commercial airship.

### 4.3 Thermal effects

- Solar superheat raises gas temperature and lift during the day; night cooling
  reduces lift.
- Diurnal altitude control requires ballast, venting, or both.
- The gondola and payload may need thermal management even when the envelope
  does not.

### 4.4 Ground handling and infrastructure

- Wind loads on a large envelope; mooring mast and ground-crew requirements.
- Hangar size scales roughly with $L^3$; transport and assembly constrain the
  maximum envelope size.
- Helium supply, purity, cost, and leak detection are operational constraints,
  not just design details.

### 4.5 Aerodynamics

- Drag is $D=\tfrac12\rho v^2 C_d A$. At constant speed and $C_d$, drag scales
  as $L^2$ and power as $L^2$.
- Payload per unit of drag therefore scales as $L$, a potential efficiency
  advantage.
- But control surfaces lose authority at low air density, added mass affects
  dynamics, Reynolds number changes, and gusts remain a limit.
- If wing-like lifting surfaces are added, they bring their own mass and drag.
  Buoyancy, not aerodynamic lift, is the primary lift source.

### 4.6 Manufacturing, cost, and certification

- Envelope fabrication and seam length; shipping; hangar availability.
- Costs are non-linear in size, and tooling is a major fixed cost.
- Many jurisdictions have no dedicated airship airworthiness code; expect
  special conditions and an early agreement with the certifying authority.

### 4.7 Static and dynamic stability

- The centre of gravity must be below the centre of buoyancy for pendulum
  stability, and within a defined CG envelope.
- Fins provide dynamic stability; ballast, trim, and vectored thrust provide
  control.
- A large airship is not automatically stable: fin size, hull fineness ratio,
  and mass distribution all matter.

## 5. The key difference from rockets

|  | Rocket | Airship |
| --- | --- | --- |
| Fundamental principle | Conservation of momentum | Archimedes' principle |
| Governing equation | Tsiolkovsky equation | Buoyancy equation |
| Main scaling constraint | Propellant fraction | Structural mass fraction |
| Benefit of increasing size | Depends on propulsion and staging | Favorable buoyancy-to-structure scaling ($L^3$ vs $L^2$) |
| Ultimate constraint | Propellant and engine performance | Structure, materials, atmosphere, ground handling |
| Typical speed | Very high | Low |
| Weather sensitivity | Low once launched | High |
| Energy source | Chemical propellant | Solar, battery, fuel cell, or hybrid |

An interesting conclusion: rockets are fundamentally constrained by the
exponential relationship between velocity and mass ratio. Airships, in
contrast, have a potentially favorable cubic-versus-quadratic scaling
relationship. But that tendency is offset by structural, altitude, and
operational limits.

The really interesting next step is to derive a maximum-payload scaling law
that includes structural strength, envelope thickness, wind loads, altitude
expansion, and ballast/venting. That gets much closer to an actual equivalent
of the rocket equation.

## 6. Symbols and units

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $F_{\text{lift}}$ | net buoyant force | N |
| $m_{\text{payload}}$ | payload mass | kg |
| $m_{\text{structure}}$ | envelope, frame, fins, gondola, gear | kg |
| $m_{\text{systems}}$ | propulsion, power, avionics, ballast, crew | kg |
| $V$ | lifting-gas volume | m³ |
| $A$ | envelope surface area | m² |
| $L$ | characteristic length | m |
| $k$ | volume shape factor, $V=kL^3$ | — |
| $c$ | area shape factor, $A=cL^2$ | — |
| $\sigma$ | finished envelope areal density | kg/m² |
| $\rho$ | density | kg/m³ |
| $g$ | gravitational acceleration | m/s² |

## 7. Data sources and caveats

- Atmospheric densities: ICAO Standard Atmosphere.
- Metallic design allowables: MMPDS (formerly MIL-HDBK-5).
- Composite design allowables: CMH-17.
- Envelope film and fabric properties: supplier data sheets; helium
  permeability, UV resistance, and seam strength must be measured, not assumed.

All numbers in this note are first-order estimates for concept studies. They
are not design allowables and must not be used for structural sizing without
the appropriate safety factors and test data.
