interface Props {
  onRestart: () => void;
}

export function HelpScreen({ onRestart }: Props) {
  return (
    <div className="help-layout">
      <section className="panel help-panel">
        <div className="panel-title">
          <span>Flight manual</span>
          <span className="panel-kicker">Open Airship Lab</span>
        </div>

        <p className="panel-intro">
          Design a lighter-than-air vehicle, check it in the wind tunnel, and fly it
          through contracts. Everything runs locally in your browser and is saved in
          this browser only.
        </p>

        <h3>The loop</h3>
        <ol className="help-steps">
          <li>
            <strong>Hangar.</strong> Set the envelope, materials, fins, propulsion,
            energy, and payload. The scorecard updates live.
          </li>
          <li>
            <strong>Wind tunnel.</strong> Vary the test speed, watch the flow, and read
            drag (recomputed at test speed), shaft power, Reynolds number,
            disc loading/Froude efficiency, apparent mass, and the expansion ceiling.
          </li>
          <li>
            <strong>Flight.</strong> Fly the current design over the procedural
            coast: throttles, thrust vector, rudder, elevator, ballast and gas
            valve, with chase, free-orbit, orbital and cockpit cameras. The
            airport hangar, mooring tower, terrain, forests and cloud layers
            come from the design&apos;s world seed.
          </li>
          <li>
            <strong>Missions.</strong> Pick a contract and run the simulation. Success
            needs payload and crew, the 20% lift-margin target, range, altitude
            margin, structure, stability, volume limits, budget, usable energy,
            and the buoyancy fuel budget — evaluated at mission altitude.
          </li>
          <li>
            <strong>Compare.</strong> Put your design next to historical airships.
          </li>
        </ol>

        <h3>Design levers</h3>
        <table className="help-table">
          <thead>
            <tr>
              <th>Group</th>
              <th>What it changes</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Envelope</td>
              <td>Volume sets lift and size; fineness trades drag against structure and stability; gas and material change lift, mass, and safety; gas purity costs lift linearly (impurity is air).</td>
            </tr>
            <tr>
              <td>Structure</td>
              <td>Frame concept scales mass and cost; structure-material yield strength limits the frame structural margin; fin area sets stability and adds drag; hull finish changes drag.</td>
            </tr>
            <tr>
              <td>Propulsion</td>
              <td>Engine count and power set top speed; propeller efficiency (book cruise ceiling 65-70%) and diameter set disc loading; electrical load draws from the same store; vectored thrust gives hover/low-speed control.</td>
            </tr>
            <tr>
              <td>Energy and payload</td>
              <td>Energy mass buys endurance; payload competes directly with fuel and structure for lift.</td>
            </tr>
          </tbody>
        </table>

        <h3>Scoring</h3>
        <p>
          Each axis is scored 0–100 and weighted into an overall grade from A to F:
          payload 20%, range 20%, speed 15%, transport efficiency 15%, stability 10%,
          safety 10%, and cost 10%. Missions add stars based on payload and range
          headroom above the requirement, ground speed, safety, and budget.
        </p>

        <h3>Physics model</h3>
        <p>
          This is a reduced-order model, not CFD. It uses the ISA standard atmosphere
          for density and pressure, buoyancy from displaced air minus gas mass,
          prolate-spheroid geometry for length and wetted area, a component
          volume-based drag budget (hull/tail/gondola) with a Reynolds correction,
          actuator-disc disc-loading/Froude checks, ballonet sizing for a pressure
          height 300 m above cruise, fin static/damping/control stability with
          apparent (added) mass, a heaviness+lightness buoyancy fuel budget with a
          superheat-swing reserve, and a thin-wall envelope stress estimate
          combined (as the minimum) with a frame yield-strength margin.
          Built for believable trade-offs and fast iteration, following the
          relations in Khoury &amp; Gillett, <i>Airship Technology</i> (1999) as
          extracted in <i>library/Airship_Technology.md</i>.
        </p>
        <p className="help-caveat">
          Known simplifications: the flight view uses a reduced-order 6-DOF-lite
          model (buoyancy, apparent mass, Munk moment, fins, vectoring,
          ballast/venting, deterministic gusts), not a validated flight model;
          superheat is a single swing reserve, not a diurnal thermal simulation;
          no detailed structural FEA and no validated propulsive or aero
          coefficients. Historical values are public approximations.
        </p>

        <h3>Flight controls</h3>
        <table className="help-table">
          <thead>
            <tr>
              <th>Key</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>W / S</td>
              <td>Engine telegraph (throttle up / down)</td>
            </tr>
            <tr>
              <td>A / D</td>
              <td>Rudder helm left / right — holds its setting when released</td>
            </tr>
            <tr>
              <td>↑ / ↓</td>
              <td>Elevator nose up / nose down</td>
            </tr>
            <tr>
              <td>Q / E</td>
              <td>Thrust vector down / up (vectored designs)</td>
            </tr>
            <tr>
              <td>B / V</td>
              <td>Release ballast / vent lifting gas</td>
            </tr>
            <tr>
              <td>C</td>
              <td>Cycle camera: chase, free orbit, orbital, cockpit</td>
            </tr>
            <tr>
              <td>P / F</td>
              <td>Photo mode toggle / capture PNG + shot descriptor JSON</td>
            </tr>
            <tr>
              <td>U</td>
              <td>Release the mooring mast after docking</td>
            </tr>
            <tr>
              <td>L</td>
              <td>Download the flight log (events + state trace, for debugging)</td>
            </tr>
          </tbody>
        </table>

        <p>
          Below the view, the console offers camera buttons (chase, free orbit,
          orbital, cockpit), pause, reset, a model picker to fly any saved
          design, and a mooring demo that hands the controls to the autopilot
          for a mast approach. The first visit opens an introduction that
          explains every control while the autopilot flies the mooring; skip
          it whenever you like. Levels start calm (Level 1 is under 1 m/s of
          wind) and each successful mooring unlocks the next level with 1 m/s
          more wind. Reversible propellers are modelled: pressing S below idle
          gives up to 35% reverse thrust, the normal way to arrest an
          approach. Ground contact above 6 m/s (terrain or water, sampled
          under nose, centre and tail) fails the level. The mast captures the
          ship when the nose is close and the speed is below 3 m/s; press U to
          undock.
        </p>

        <h3>How to fly an airship</h3>
        <p>
          An airship is a ship, not a plane: it has enormous inertia, the fins
          only work with airflow, and buoyancy does most of the vertical work.
        </p>
        <ol className="help-steps">
          <li>
            <strong>Get moving first.</strong> Hold W to raise the engine
            telegraph. The rudder and elevator do almost nothing below ~8 m/s
            of airspeed; at low speed, thrust is what turns and lifts you.
          </li>
          <li>
            <strong>Climb with the vector, not the elevator.</strong> Hold E to
            tilt thrust up (Q tilts it down) and keep some throttle in. Watch
            the heaviness readout: red (heavy) means you sink, green (light)
            means you rise even without thrust.
          </li>
          <li>
            <strong>Trim with ballast and gas.</strong> B releases water
            ballast (lighter), V vents lifting gas (less lift, permanent). Use
            them for a persistent heavy/light condition, not for quick changes.
          </li>
          <li>
            <strong>Steer with the rudder at speed.</strong> A / D turn the
            rudder helm; it holds its setting when you let go, so turn it back
            toward midships to straighten out. Turns are slow but predictable
            at 15–30 m/s; below ~8 m/s use vectored thrust instead.
          </li>
          <li>
            <strong>Arrest the approach with reverse thrust.</strong> Press S
            below idle (up to 35% reverse). Stop 50–100 m short of the mast,
            then creep forward.
          </li>
          <li>
            <strong>Moor.</strong> Levels start on final approach 320 m short
            of the mast. Follow the green MAST arrow (ahead/right/behind/left)
            and the height indicator (↑ climb, ↓ descend). A capture needs the
            nose close to the cone and under 3 m/s; the panel shows READY when
            it would capture.
          </li>
          <li>
            <strong>Use the cameras.</strong> C cycles chase, free orbit,
            orbital and cockpit; the cockpit view is easiest for the final
            mooring. Its analog panel shows ground speed on three scales
            (m/s, km/h, mph), airspeed, altitude, attitude, heading and
            vertical speed.
          </li>
        </ol>

        <h3>Controls</h3>
        <p>
          Drag to orbit the 3D view, scroll or pinch to zoom. Use the tabs at the top
          to move between hangar, wind tunnel, flight, missions, comparison, and this
          manual. Saved designs stay in this browser&apos;s local storage.
        </p>

        <div className="button-row">
          <button type="button" className="button primary" onClick={onRestart}>
            Reset to default design
          </button>
        </div>
      </section>
    </div>
  );
}
