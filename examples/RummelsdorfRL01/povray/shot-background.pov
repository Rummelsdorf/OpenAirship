#version 3.7;
global_settings { assumed_gamma 1.0 max_trace_level 12 photons { spacing 0.05 } }

#include "rl01.inc"

// ---------------------------------------------------------------- lighting
// Key: warm sun. Fill: cool light from several sky directions so surfaces
// facing away from the sun stay readable instead of going black (a cheap
// stand-in for real sky illumination), plus a dim ground bounce.
#declare SunDir = vnormalize(<0.30, 0.80, 0.52>);
light_source {
  SunDir * 10000 color rgb <1.0, 0.95, 0.86> * 0.99
  photons { reflection on refraction off }
}
light_source { vnormalize(< 0.2, 1.0, -0.5>) * 10000 color rgb <0.42, 0.58, 0.85> * 0.7 }
light_source { vnormalize(<-0.7, 0.6,  0.5>) * 10000 color rgb <0.42, 0.58, 0.85> * 0.6 }
light_source { vnormalize(< 0.8, 0.4, -0.9>) * 10000 color rgb <0.45, 0.60, 0.85> * 0.5 }
light_source { vnormalize(<-0.5, 0.3,  0.8>) * 10000 color rgb <0.50, 0.62, 0.85> * 0.35 }
light_source { vnormalize(< 0.2, -0.6,  0.4>) * 10000 color rgb <0.75, 0.78, 0.82> * 0.35 }  // cloud-sea bounce

// ---------------------------------------------------------------- sky
// Clear-day Rayleigh gradient: saturated blue at the horizon ->
// near-pure blue overhead (gradient y runs 0 at the horizon to 1 at
// the zenith). The band visible in these shots (0-20 deg) must already
// read as deep sky blue, so red/green stay low everywhere.
sky_sphere {
  pigment {
    gradient y
    color_map {
      [0.00 rgb <0.20, 0.34, 0.92>]
      [0.03 rgb <0.12, 0.24, 0.96>]
      [0.10 rgb <0.08, 0.17, 0.98>]
      [0.25 rgb <0.05, 0.13, 0.99>]
      [0.50 rgb <0.03, 0.07, 0.95>]
      [0.75 rgb <0.02, 0.04, 0.85>]
      [1.00 rgb <0.01, 0.02, 0.70>]
    }
  }
}

// ---------------------------------------------------------------- cloud sea
#declare CloudSea = texture {
  pigment {
    bozo
    turbulence 1.05
    octaves 8
    omega 0.52
    lambda 2.2
    color_map {
      [0.00 rgb <0.32, 0.37, 0.46>]
      [0.62 rgb <0.70, 0.75, 0.83>]
      [0.76 rgb <1.00, 1.00, 1.00>]
      [1.00 rgb <1.00, 1.00, 1.00>]
    }
    scale <1900, 1, 1900>
  }
  finish { ambient 1 diffuse 0 reflection { 0.99 } }  // white, no cast shadows, 99% reflective
}
plane { y, -950 no_shadow texture { CloudSea } photons { collect } }

// ---------------------------------------------------------------- ship
object {
  RL01 scale <-1, 1, 1>  // OBJ export is X-mirrored vs the POV view
  photons { target }
}

// ---------------------------------------------------------------- camera
camera {
  location <0.5, -1.2, 0> + <0.720, 0.115, 0.683> * 150
  look_at <0.5, -1.2, 0>
  right x * 1.7778
  up y
  angle 38
}
