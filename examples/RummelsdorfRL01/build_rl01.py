#!/usr/bin/env python3
"""
Build a procedural Blender promotional model of the Rummelsdorf Luftschiff RL 01.

Run with Blender in background mode:
    blender --background --python build_rl01.py

Optional parameters in ``rl01_params.json`` next to this script override
the defaults below. Re-running regenerates everything.

Outputs, written next to this script (examples/RummelsdorfRL01/):
    RummelsdorfRL01.blend        editable model + render scene
    RummelsdorfRL01.glb          glTF binary for web/real-time viewers
    RummelsdorfRL01_CFD.stl      simplified surface for external-flow CFD
    model_manifest.json          dimensions, lift/mass/power estimates
    renders/*.png                ten promotional preview renders

Design (user decisions, 2026-12-15): hybrid helium / hydrogen / solar
hot-air. Upper hull half transparent; solar cells 2 m below the canopy
over a sun deck whose heated air adds buoyancy. Solar electricity drives
propulsion, charges batteries, and splits water for hydrogen. Night
propulsion: H2-capable jet turbines + electric ducted fans. Payload
1000 kg = 6 passengers + 2 crew. Cruise 80 km/h, max 120 km/h.
Size 60 x 15.4 m is the sizing result inside the requested 40-60 m band
(see DESIGN.md). Artist's concept rendition of an unbuilt vehicle:
NOT mass-closed, NOT certified. Geometry approach follows
examples/OpenAirshipConceptA/build_concept.py (lathe hull, lofted
gondola, bevelled fin plates), extended with a split transparent
canopy, an internal sun deck and ducted fans.

Author: AI agent (Muse Ember 1.1 Free, OpenCode), Blender 4.0.2.
"""

from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
RENDER_DIR = HERE / "renders"
BLEND_PATH = HERE / "RummelsdorfRL01.blend"
GLB_PATH = HERE / "RummelsdorfRL01.glb"
STL_PATH = HERE / "RummelsdorfRL01_CFD.stl"
MANIFEST_PATH = HERE / "model_manifest.json"
PARAMS_PATH = HERE / "rl01_params.json"
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_DEFAULT_PARAMS = {
    "length_m": 60.0,
    "diameter_m": 15.4,
    "fin_tip_radius_m": 11.6,
    "gondola_length_m": 13.0,
    "gondola_width_m": 3.2,
    "main_propeller_diameter_m": 3.1,
    "fan_propeller_diameter_m": 1.7,
}


def _load_params() -> dict:
    params = dict(_DEFAULT_PARAMS)
    if PARAMS_PATH.exists():
        loaded = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))
        params.update({k: v for k, v in loaded.items()
                       if k in _DEFAULT_PARAMS})
    return params


PARAMS = _load_params()
LENGTH = float(PARAMS["length_m"])
DIAMETER = float(PARAMS["diameter_m"])
RADIUS = DIAMETER / 2.0
FIN_TIP_RADIUS = float(PARAMS["fin_tip_radius_m"])
GONDOLA_LENGTH = float(PARAMS["gondola_length_m"])
GONDOLA_WIDTH = float(PARAMS["gondola_width_m"])
MAIN_PROP_DIAMETER = float(PARAMS["main_propeller_diameter_m"])
FAN_PROP_DIAMETER = float(PARAMS["fan_propeller_diameter_m"])

if not (3.0 <= LENGTH / DIAMETER <= 8.0):
    raise ValueError(f"fineness ratio {LENGTH / DIAMETER:.2f} outside "
                     "plausible 3-8 band; adjust rl01_params.json")
if FIN_TIP_RADIUS <= RADIUS:
    raise ValueError("fin_tip_radius_m must exceed hull radius")

# Design constants (see DESIGN.md for derivations and caveats).
SOLAR_OFFSET_M = 2.0          # solar shell this far inside the canopy
DECK_Z = 3.05                 # sun-deck floor height above hull axis
DECK_HALF_LEN = 11.5
DECK_HALF_WIDTH = 2.5
LIFT_FRACTIONS = {"h2_cells": 0.55, "he_blanket": 0.30,
                  "hot_air_deck": 0.15}   # by gross hull volume, design target
DECK_DELTA_T_K = 45.0         # heated-air temperature rise on sun deck


def log(message: str) -> None:
    print(f"[RL01] {message}", flush=True)


def _srgb_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def srgb(hex_value: str) -> tuple[float, float, float, float]:
    hex_value = hex_value.lstrip("#")
    r, g, b = (int(hex_value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_srgb_to_linear(r), _srgb_to_linear(g),
            _srgb_to_linear(b), 1.0)


def x_from_station(s: float) -> float:
    """World X for a station in metres from the nose (+X nose)."""
    return LENGTH * 0.5 - s


def u_from_station(s: float) -> float:
    return s / LENGTH


_HULL_CTRL = [
    (0.000, 0.000), (0.006, 0.095), (0.015, 0.185), (0.030, 0.295),
    (0.050, 0.410), (0.080, 0.535), (0.115, 0.650), (0.160, 0.755),
    (0.215, 0.845), (0.280, 0.918), (0.350, 0.970), (0.420, 1.000),
    (0.500, 0.997), (0.580, 0.978), (0.660, 0.945), (0.730, 0.900),
    (0.800, 0.835), (0.860, 0.748), (0.910, 0.635), (0.945, 0.520),
    (0.970, 0.390), (0.986, 0.230), (0.995, 0.110), (1.000, 0.000),
]


def _smooth_profile(points, samples: int = 1200):
    p = np.asarray(points, dtype=float)
    u, r = p[:, 0], p[:, 1]
    m = np.empty_like(r)
    m[0] = (r[1] - r[0]) / (u[1] - u[0])
    m[-1] = (r[-1] - r[-2]) / (u[-1] - u[-2])
    m[1:-1] = (r[2:] - r[:-2]) / (u[2:] - u[:-2])
    uu = np.linspace(0.0, 1.0, samples)
    rr = np.empty_like(uu)
    for i in range(len(u) - 1):
        mask = (uu >= u[i]) & (uu <= u[i + 1])
        if not mask.any():
            continue
        t = (uu[mask] - u[i]) / (u[i + 1] - u[i])
        h00 = 2 * t**3 - 3 * t**2 + 1
        h10 = t**3 - 2 * t**2 + t
        h01 = -2 * t**3 + 3 * t**2
        h11 = t**3 - t**2
        du = u[i + 1] - u[i]
        rr[mask] = (h00 * r[i] + h10 * du * m[i]
                    + h01 * r[i + 1] + h11 * du * m[i + 1])
    return uu, np.clip(rr, 0.0, 1.002)


_HULL_U, _HULL_R = _smooth_profile(_HULL_CTRL)


def hull_radius_at_u(u: float) -> float:
    return float(np.interp(min(max(u, 0.0), 1.0), _HULL_U, _HULL_R)) * RADIUS


def hull_radius_at_x(x: float) -> float:
    return hull_radius_at_u(u_from_station(LENGTH * 0.5 - x))


def hull_volume_and_surface() -> tuple[float, float]:
    r = _HULL_R * RADIUS
    du = np.diff(_HULL_U)
    r_mid = 0.5 * (r[:-1] + r[1:])
    dx = LENGTH * du
    volume = float(np.sum(math.pi * r_mid**2 * np.abs(dx)))
    ds = np.sqrt(dx**2 + np.diff(r) ** 2)
    surface = float(np.sum(2.0 * math.pi * r_mid * ds))
    return volume, surface


def isa_density(alt_m: float) -> float:
    return 1.225 * (1.0 - 2.25577e-5 * alt_m) ** 4.255879


def net_lift_kg(volume_m3: float, alt_m: float, hot_air: bool) -> float:
    """First-order net lift for the design gas mix (DESIGN.md).

    He/H2 densities scale with air density; hot-air deck air is at
    ambient + DECK_DELTA_T_K (day only).
    """
    rho = isa_density(alt_m)
    lift_per_m3 = (LIFT_FRACTIONS["h2_cells"] * (rho - rho * 0.085 / 1.225)
                   + LIFT_FRACTIONS["he_blanket"]
                   * (rho - rho * 0.169 / 1.225))
    if hot_air:
        rho_hot = rho * 288.15 / (288.15 + DECK_DELTA_T_K)
        lift_per_m3 += LIFT_FRACTIONS["hot_air_deck"] * (rho - rho_hot)
    return lift_per_m3 * volume_m3


def new_collection(name: str, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def mesh_object(name, verts, faces, collection, material=None, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    mesh.validate(verbose=False)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if material is not None:
        mesh.materials.append(material)
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    return obj


def apply_modifier(obj, modifier) -> None:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.select_set(False)


def set_smooth(obj, angle_deg: float | None = None) -> None:
    for poly in obj.data.polygons:
        poly.use_smooth = True
    if angle_deg is not None and hasattr(obj.data, "use_auto_smooth"):
        obj.data.use_auto_smooth = True
        try:
            obj.data.auto_smooth_angle = math.radians(angle_deg)
        except Exception:
            pass


def recalc_normals(obj) -> None:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def _grid_faces(rings_idx):
    faces = []
    for a in range(len(rings_idx) - 1):
        ra, rb = rings_idx[a], rings_idx[a + 1]
        for i in range(len(ra) - 1):
            faces.append((ra[i], ra[i + 1], rb[i + 1], rb[i]))
    return faces


def partial_lathe_x(profile, theta0_deg, theta1_deg, n_theta, name,
                    collection, material=None):
    """Surface of revolution sector about X. theta from +Z toward +Y:
    y = r*sin(theta), z = r*cos(theta). profile = [(x, r), ...]."""
    verts, rings = [], []
    thetas = [math.radians(theta0_deg + (theta1_deg - theta0_deg) * i
                           / max(n_theta - 1, 1)) for i in range(n_theta)]
    for x, r in profile:
        ring = []
        for th in thetas:
            ring.append(len(verts))
            verts.append((x, r * math.sin(th), r * math.cos(th)))
        rings.append(ring)
    faces = []
    for a in range(len(rings) - 1):
        ra, rb = rings[a], rings[a + 1]
        for i in range(n_theta - 1):
            faces.append((ra[i], rb[i], rb[i + 1], ra[i + 1]))
    obj = mesh_object(name, verts, faces, collection, material=material)
    recalc_normals(obj)
    return obj


def lathe_x(profile, segments, name, collection, material=None):
    prof = sorted((float(x), max(0.0, float(r))) for x, r in profile)
    verts, rings = [], []
    for x, r in prof:
        if r <= 1e-6:
            idx = len(verts)
            verts.append((x, 0.0, 0.0))
            rings.append(("pole", idx))
        else:
            ring = []
            for i in range(segments):
                a = 2.0 * math.pi * i / segments
                ring.append(len(verts))
                verts.append((x, r * math.sin(a), r * math.cos(a)))
            rings.append(("ring", ring))
    faces = []
    for a in range(len(rings) - 1):
        kind_a, va = rings[a]
        kind_b, vb = rings[a + 1]
        if kind_a == "pole" and kind_b == "ring":
            for i in range(segments):
                faces.append((va, vb[i], vb[(i + 1) % segments]))
        elif kind_a == "ring" and kind_b == "pole":
            for i in range(segments):
                faces.append((va[i], vb, va[(i + 1) % segments]))
        elif kind_a == "ring" and kind_b == "ring":
            for i in range(segments):
                j = (i + 1) % segments
                faces.append((va[i], vb[i], vb[j], va[j]))
    obj = mesh_object(name, verts, faces, collection, material=material)
    recalc_normals(obj)
    return obj


def add_cylinder_between(p1, p2, radius, name, collection, material=None,
                         segments: int = 12):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    length = d.length
    if length < 1e-6:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False,
                          segments=segments, radius1=radius,
                          radius2=radius, depth=length)
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mat = Matrix.Translation((p1 + p2) * 0.5) @ rot
    bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if material is not None:
        mesh.materials.append(material)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def add_uv_sphere(location, radius, name, collection, material=None,
                  scale=(1.0, 1.0, 1.0), segments: int = 24, rings: int = 12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings,
                              radius=radius)
    mat = Matrix.Translation(Vector(location)) @ Matrix.Diagonal(
        Vector((*scale, 1.0)))
    bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if material is not None:
        mesh.materials.append(material)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def setup_scene_units():
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"


def smoothstep(edge0, edge1, x) -> float:
    t = min(1.0, max(0.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def hull_bottom_z(x: float, y: float = 0.0) -> float:
    r = hull_radius_at_x(x)
    return -math.sqrt(max(r * r - y * y, 1e-6))


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

MAT: dict[str, bpy.types.Material] = {}


def make_material(name, base_hex, metallic=0.0, roughness=0.5, coat=0.0,
                  coat_roughness=0.1, alpha=1.0, bump_strength=0.0,
                  bump_scale=1.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb(base_hex)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_roughness
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if bump_strength > 0.0:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = bump_scale
        tex.inputs["Detail"].default_value = 4.0
        tex.inputs["Roughness"].default_value = 0.55
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.15
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if alpha < 1.0:
        # Eevee transparency (Blender 4.0 API).
        try:
            mat.blend_method = "BLEND"
        except Exception:
            pass
        try:
            mat.shadow_method = "NONE"
        except Exception:
            pass
    mat.diffuse_color = srgb(base_hex)
    return mat


def build_materials() -> None:
    MAT["hull"] = make_material("Hull_Lower_WhitePearl", "#eef1f4",
                                metallic=0.12, roughness=0.34, coat=0.35,
                                bump_strength=0.03, bump_scale=0.5)
    MAT["canopy"] = make_material("Canopy_Transparent_ETFE", "#bcd9e8",
                                  metallic=0.0, roughness=0.06, coat=1.0,
                                  coat_roughness=0.04, alpha=0.16)
    MAT["rib"] = make_material("Canopy_Rib_Aluminium", "#c3ccd4",
                               metallic=0.75, roughness=0.3)
    MAT["accent"] = make_material("Accent_Teal", "#0f6f78", metallic=0.25,
                                  roughness=0.4, coat=0.3)
    MAT["gold"] = make_material("Accent_Gold", "#c9962e", metallic=0.55,
                                roughness=0.35, coat=0.3)
    MAT["fin"] = make_material("Fin_Laminate", "#e3e8ec", metallic=0.15,
                               roughness=0.4, coat=0.2)
    MAT["seam"] = make_material("Hull_Seam", "#9aa1a7", metallic=0.3,
                                roughness=0.6)
    MAT["gondola"] = make_material("Gondola_White", "#eef1f4", metallic=0.3,
                                   roughness=0.4, coat=0.25)
    MAT["glass"] = make_material("Glass_Dark", "#132433", metallic=0.3,
                                 roughness=0.08, coat=1.0,
                                 coat_roughness=0.03)
    MAT["solar"] = make_material("SolarCell_DarkBlue", "#16283f",
                                 metallic=0.65, roughness=0.26, coat=1.0,
                                 coat_roughness=0.08)
    MAT["solar_frame"] = make_material("SolarFrame_Silver", "#aeb6bd",
                                       metallic=0.75, roughness=0.35)
    MAT["deck"] = make_material("SunDeck_Timber", "#9a7b57", metallic=0.0,
                                roughness=0.75, bump_strength=0.05,
                                bump_scale=2.0)
    MAT["deck_dark"] = make_material("DeckStructure_Dark", "#3a3f44",
                                     metallic=0.6, roughness=0.5)
    MAT["h2body"] = make_material("H2LiftCells_Champagne", "#dcc7a0",
                                  metallic=0.35, roughness=0.45, coat=0.2)
    MAT["h2seam"] = make_material("H2CellSeam_Tan", "#a9854f",
                                  metallic=0.2, roughness=0.55)
    MAT["duct"] = make_material("HotAirDuct_Silver", "#b9c0c6",
                                metallic=0.7, roughness=0.35)
    MAT["hotband"] = make_material("HotAirBand_Orange", "#d96b27",
                                   metallic=0.2, roughness=0.5)
    MAT["pod"] = make_material("TurbinePod_White", "#e6eaee", metallic=0.5,
                               roughness=0.32, coat=0.3)
    MAT["pod_dark"] = make_material("PodDark", "#2c2f33", metallic=0.5,
                                    roughness=0.5)
    MAT["prop"] = make_material("Propeller_Carbon", "#222426", metallic=0.35,
                                roughness=0.42)
    MAT["tank"] = make_material("H2FuelTank_Silver", "#c8ced4",
                                metallic=0.8, roughness=0.28, coat=0.3)
    MAT["metal_dark"] = make_material("Metal_Dark", "#5d6165", metallic=0.8,
                                      roughness=0.32)
    MAT["tyre"] = make_material("Tyre_Rubber", "#17181a", metallic=0.0,
                                roughness=0.9)
    MAT["text_dark"] = make_material("Marking_DarkTeal", "#0d3a42",
                                     metallic=0.0, roughness=0.55)
    MAT["bench"] = make_material("DeckBench_White", "#e8e2d4", metallic=0.05,
                                 roughness=0.6)
    MAT["lattice"] = make_material("CanopyLattice_Metal", "#76808a",
                                   metallic=0.8, roughness=0.35)
    MAT["cellcrown"] = make_material("GasCellCrown_Opaque", "#b09a71",
                                     metallic=0.15, roughness=0.65)
    MAT["towel_coral"] = make_material("Towel_Coral", "#e0704f",
                                       metallic=0.0, roughness=0.9)
    MAT["towel_aqua"] = make_material("Towel_Aqua", "#2a9d8f",
                                      metallic=0.0, roughness=0.9)
    MAT["towel_sand"] = make_material("Towel_Sand", "#e9c46a",
                                      metallic=0.0, roughness=0.9)
    MAT["towel_white"] = make_material("Towel_White", "#f2ede2",
                                       metallic=0.0, roughness=0.9)
    MAT["equip"] = make_material("Equipment_Silver", "#b4bcc2",
                                 metallic=0.75, roughness=0.38)


def add_rounded_box(name, size, location, collection, material, bevel=0.05,
                    segments=2, rot_x=0.0, rot_y=0.0, rot_z=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    mat = (Matrix.Translation(Vector(location))
           @ Matrix.Rotation(rot_z, 4, "Z")
           @ Matrix.Rotation(rot_x, 4, "X")
           @ Matrix.Rotation(rot_y, 4, "Y"))
    bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    recalc_normals(obj)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = segments
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(30.0)
        mod.use_clamp_overlap = True
        apply_modifier(obj, mod)
        set_smooth(obj, angle_deg=40.0)
    return obj


def add_boxes(name, boxes, collection, material):
    bm = bmesh.new()
    for size, loc in boxes:
        created = bmesh.ops.create_cube(bm, size=1.0)
        verts = created["verts"]
        bmesh.ops.scale(bm, vec=Vector(size), verts=verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# Hull: opaque lower shell + transparent upper canopy + ribs/seams
# ---------------------------------------------------------------------------

CANOPY_HALF_DEG = 82.0


def _hull_profile(n=160, scale=1.0, offset=0.0):
    prof = []
    for u in np.linspace(0.0, 1.0, n + 1):
        prof.append((x_from_station(float(u) * LENGTH),
                     hull_radius_at_u(float(u)) * scale + offset))
    prof.sort(key=lambda p: p[0])
    return prof


def build_hull(col):
    objs = []
    prof = _hull_profile()
    lower = partial_lathe_x(prof, CANOPY_HALF_DEG, 360.0 - CANOPY_HALF_DEG,
                            72, "Hull_Lower_Opaque", col, MAT["hull"])
    upper = partial_lathe_x(prof, -CANOPY_HALF_DEG, CANOPY_HALF_DEG,
                            56, "Hull_Upper_CanopyTransparent", col,
                            MAT["canopy"])
    set_smooth(lower)
    set_smooth(upper)
    objs.extend([lower, upper])

    # Longitudinal canopy ribs (aluminium) over the transparent top.
    for theta_deg in (-70, -47, -24, 0, 24, 47, 70):
        objs.append(_longitudinal_ribbon(
            theta_deg, 0.045, 1.1, 0.05, 0.95, f"CanopyRib_{theta_deg:+d}",
            col, MAT["rib"]))
    # Circumferential canopy rings.
    for k, u in enumerate(np.linspace(0.10, 0.90, 13)):
        x = x_from_station(float(u) * LENGTH)
        r = hull_radius_at_u(float(u)) + 0.045
        band = partial_lathe_x([(x - 0.09, r), (x + 0.09, r)],
                               -CANOPY_HALF_DEG, CANOPY_HALF_DEG, 40,
                               f"CanopyRing_{k:02d}", col, MAT["rib"])
        set_smooth(band)
        objs.append(band)
    # Diagonal metal lattice over the transparent canopy (helical
    # ribbons in two crossing families; see build_diagonal_lattice).
    objs.extend(build_diagonal_lattice(col))
    # Lower-hull frame seams.
    verts, faces = [], []
    segments = 72
    ring_count = 16
    for k in range(ring_count):
        u = 0.06 + k * (0.88 / (ring_count - 1))
        x = x_from_station(u * LENGTH)
        r = hull_radius_at_u(u) + 0.015
        base = len(verts)
        thetas = [math.radians(CANOPY_HALF_DEG
                               + (360 - 2 * CANOPY_HALF_DEG) * i / segments)
                  for i in range(segments)]
        for xoff in (-0.035, 0.035):
            for th in thetas:
                verts.append((x + xoff, r * math.sin(th), r * math.cos(th)))
        for i in range(segments - 1):
            faces.append((base + i, base + segments + i,
                          base + segments + i + 1, base + i + 1))
    objs.append(mesh_object("Hull_LowerFrameSeams", verts, faces, col,
                            material=MAT["seam"], smooth=True))
    log(f"hull: lower opaque + transparent canopy "
        f"(+-{CANOPY_HALF_DEG:.0f} deg), {len(objs)} objects")
    return objs[:2]


def _longitudinal_ribbon(theta_deg, r_offset, half_width_deg, u0, u1,
                         name, col, material, radius_scale=1.0):
    """Narrow strip following the hull at fixed theta (rib/rail)."""
    verts, faces = [], []
    rings = []
    for u in np.linspace(u0, u1, 60):
        x = x_from_station(float(u) * LENGTH)
        r = hull_radius_at_u(float(u)) * radius_scale + r_offset
        ring = []
        for dth in (-half_width_deg, half_width_deg):
            th = math.radians(theta_deg + dth)
            ring.append(len(verts))
            verts.append((x, r * math.sin(th), r * math.cos(th)))
        rings.append(ring)
    for a in range(len(rings) - 1):
        faces.append((rings[a][0], rings[a][1], rings[a + 1][1],
                      rings[a + 1][0]))
    obj = mesh_object(name, verts, faces, col, material=material)
    recalc_normals(obj)
    return obj


def build_diagonal_lattice(col):
    """Fine diamond metal mesh over the whole transparent canopy,
    nose tip to tail tip (Faraday-cage style lightning/RF mesh).

    Two crossing families of thin helical ribbons: helices every
    6 deg of start offset, wrapping at +-7 deg/m (~43 deg to the
    longitudinal axis at maximum diameter), 0.075 m wide strands
    at ~0.6 m perpendicular spacing — about 24 % coverage at max
    diameter (similar openness to a coarse lattice, but ~3x finer
    diamonds and 3x thinner strands, so little extra sun is blocked
    while the surface reads as a continuous conductive cage; see
    DESIGN.md for the aperture caveat). Only segments inside the
    canopy sector (|theta| <= 80 deg from top) are built, from
    x = -29 m to +29 m (converging toward the tips), as one ribbon
    mesh per family, 0.09 m proud of the canopy.
    """
    objs = []
    rate_deg_per_m = 7.0
    half_width_deg = 0.28
    xs = [float(x) for x in np.arange(-29.0, 29.1, 1.0)]
    for sign, tag in ((1, "Rising"), (-1, "Falling")):
        verts, faces = [], []
        for start_deg in range(0, 360, 6):
            prev = None
            for x in xs:
                r = hull_radius_at_x(x)
                if r < 0.35:
                    prev = None
                    continue
                th_raw = start_deg + sign * rate_deg_per_m * (x + 29.0)
                th_norm = ((th_raw + 180.0) % 360.0) - 180.0
                if abs(th_norm) > 80.0:
                    prev = None
                    continue
                point = (x, math.radians(th_norm), r + 0.09)
                if prev is not None:
                    for (px, pth, pr), (nx, nth, nr) in (
                            (prev, point),):
                        base = len(verts)
                        for (qx, qth, qr) in ((px, pth, pr), (nx, nth, nr)):
                            for dth in (-half_width_deg, half_width_deg):
                                a = math.radians(
                                    math.degrees(qth) + dth)
                                verts.append((qx, qr * math.sin(a),
                                              qr * math.cos(a)))
                        faces.append((base, base + 1, base + 3, base + 2))
                prev = point
        objs.append(mesh_object(f"CanopyDiagonalLattice_{tag}", verts,
                                faces, col, material=MAT["lattice"],
                                smooth=False))
    log(f"diagonal lattice: 2 helical families over canopy "
        f"({len(objs[0].data.polygons)}+{len(objs[1].data.polygons)} strips)")
    return objs


def _band(name, u0, u1, material, col, offset=0.02):
    profile = [(x_from_station(float(u) * LENGTH),
                hull_radius_at_u(float(u)) + offset)
               for u in np.linspace(u0, u1, 10)]
    profile.sort(key=lambda p: p[0])
    obj = partial_lathe_x(profile, CANOPY_HALF_DEG,
                          360.0 - CANOPY_HALF_DEG, 64, name, col, material)
    set_smooth(obj)
    return obj


def build_accents(col):
    objs = [
        _band("AccentBand_TealLower", 0.165, 0.188, MAT["accent"], col),
        _band("AccentBand_GoldLower", 0.194, 0.200, MAT["gold"], col),
        # Teal cheatline strips along both canopy/lower boundaries.
        _longitudinal_ribbon(CANOPY_HALF_DEG - 1.5, 0.03, 2.2, 0.08, 0.92,
                             "Cheatline_Port", col, MAT["accent"]),
        _longitudinal_ribbon(-CANOPY_HALF_DEG + 1.5, 0.03, 2.2, 0.08, 0.92,
                             "Cheatline_Starboard", col, MAT["accent"]),
    ]
    # Nose mooring cap + tail cap.
    nose_profile = sorted([(LENGTH * 0.5 + 0.05, 0.0),
                           (LENGTH * 0.5 + 0.08, 0.30),
                           (LENGTH * 0.5 + 0.38, 0.34),
                           (LENGTH * 0.5 + 0.72, 0.16),
                           (LENGTH * 0.5 + 1.00, 0.0)], key=lambda p: p[0])
    objs.append(lathe_x(nose_profile, 24, "Nose_MooringCap", col,
                        MAT["metal_dark"]))
    objs.append(add_uv_sphere((LENGTH * 0.5 + 0.95, 0.0, 0.0), 0.09,
                              "Nose_Tip", col, MAT["metal_dark"],
                              segments=16, rings=8))
    tail_profile = sorted([(-LENGTH * 0.5 + 0.25, 0.0),
                           (-LENGTH * 0.5 + 0.25, 0.16),
                           (-LENGTH * 0.5 + 0.02, 0.10),
                           (-LENGTH * 0.5 - 0.04, 0.03),
                           (-LENGTH * 0.5 - 0.05, 0.0)], key=lambda p: p[0])
    objs.append(lathe_x(tail_profile, 20, "Tail_Cap", col, MAT["metal_dark"]))
    for obj in objs:
        set_smooth(obj)
    return objs


# ---------------------------------------------------------------------------
# Internal buoyancy volume: H2 cells (amber inner body), He blanket space
# between that body (0.86 R) and the outer hull.
# ---------------------------------------------------------------------------


def build_gas_cells(col):
    objs = []
    prof = _hull_profile(n=120, scale=0.86)
    # Top opening rim (+-68 deg) sits below sun-deck floor level so the
    # deck/solar shell read cleanly through the canopy from the side.
    body = partial_lathe_x(prof, 68.0, 292.0, 64, "H2_LiftCells_Body",
                           col, MAT["h2body"])
    set_smooth(body)
    objs.append(body)
    # Cell division seams (rings) over the H2 body.
    for k, u in enumerate(np.linspace(0.16, 0.84, 6)):
        x = x_from_station(float(u) * LENGTH)
        r = hull_radius_at_u(float(u)) * 0.875
        band = partial_lathe_x([(x - 0.10, r), (x + 0.10, r)], 68.0, 292.0,
                               48, f"H2CellSeam_{k}", col, MAT["h2seam"])
        set_smooth(band)
        objs.append(band)
    # Longitudinal cell seams so the pale cell fabric has structure.
    for theta_deg in (100, 140, 180, 220, 260):
        objs.append(_longitudinal_ribbon(
            theta_deg, 0.03, 1.3, 0.08, 0.92,
            f"H2LongSeam_{theta_deg}", col, MAT["h2seam"],
            radius_scale=0.875))
    log("gas: H2 cell body (0.86 R) inside He blanket shell (0.86-1.0 R)")
    return objs


# ---------------------------------------------------------------------------
# Sun deck: solar shell 2 m below canopy, deck floor, rails, benches,
# hot-air ducts, under-deck battery / electrolyser equipment.
# ---------------------------------------------------------------------------


def build_solar_shell_and_deck(col):
    objs = []
    panel_len, gap, thick = 3.0, 0.4, 0.07
    rows_deg = (-42.0, -20.0, 20.0, 42.0)
    s = 0.24 * LENGTH
    s_end = 0.66 * LENGTH
    idx = 0
    while s + panel_len <= s_end:
        s_mid = s + panel_len / 2.0
        x_mid = x_from_station(s_mid)
        r_mid = max(hull_radius_at_x(x_mid) - SOLAR_OFFSET_M, 0.5)
        ds = 0.6
        dr_dx = (hull_radius_at_x(x_mid + ds)
                 - hull_radius_at_x(x_mid - ds)) / (2.0 * ds)
        rot_y = -math.atan(dr_dx)
        for row_deg in rows_deg:
            th = math.radians(row_deg)
            y = r_mid * math.sin(th)
            z = r_mid * math.cos(th)
            objs.append(add_rounded_box(
                f"SolarFrame_{idx:02d}_{int(row_deg):+d}",
                (panel_len + 0.16, 2.0, 0.05), (x_mid, y, z + 0.02), col,
                MAT["solar_frame"], bevel=0.02, segments=2,
                rot_x=-th, rot_y=rot_y))
            objs.append(add_rounded_box(
                f"SolarPanel_{idx:02d}_{int(row_deg):+d}",
                (panel_len, 1.85, thick), (x_mid, y, z + 0.06), col,
                MAT["solar"], bevel=0.02, segments=2,
                rot_x=-th, rot_y=rot_y))
        s += panel_len + gap
        idx += 1
    # Longitudinal support rails under the solar shell.
    for theta_deg in (-52, -31, -10, 10, 31, 52):
        objs.append(_longitudinal_ribbon(
            theta_deg, -SOLAR_OFFSET_M - 0.06, 0.9, 0.23, 0.67,
            f"SolarRail_{theta_deg:+d}", col, MAT["deck_dark"],
            radius_scale=1.0))
    log(f"solar shell: {idx} stations x {len(rows_deg)} rows, "
        f"2.0 m below canopy, centre skylight strip open")

    # Deck floor, with a stairwell slot along the aft centreline
    # (x -10.6..-5.2, y +-0.95) where the gondola staircase arrives:
    # the slot is long enough for headroom over the upper flight
    # (eye height clears the floor underside only east of x ~-5).
    # Main floor forward of the slot, aft landing behind it, side
    # strips beside it, guard rails along the slot sides.
    objs.append(add_rounded_box(
        "SunDeck_Floor_Main", (16.7, 2 * DECK_HALF_WIDTH, 0.18),
        (3.15, 0.0, DECK_Z), col, MAT["deck"], bevel=0.04, segments=2))
    objs.append(add_rounded_box(
        "SunDeck_Floor_AftLanding", (0.9, 2 * DECK_HALF_WIDTH, 0.18),
        (-11.05, 0.0, DECK_Z), col, MAT["deck"], bevel=0.04, segments=2))
    for side in (-1.0, 1.0):
        objs.append(add_rounded_box(
            f"SunDeck_Floor_StairStrip_{int(side):+d}",
            (5.4, 1.55, 0.18), (-7.9, side * 1.725, DECK_Z), col,
            MAT["deck"], bevel=0.04, segments=2))
    # Dark hatch trim framing the stairwell slot.
    for side in (-1.0, 1.0):
        objs.append(add_boxes(
            f"StairwellTrim_{int(side):+d}",
            [((5.6, 0.12, 0.06), (-7.9, side * 0.99, DECK_Z + 0.11))],
            col, MAT["deck_dark"]))
    for tx in (-10.62, -5.18):
        objs.append(add_boxes(
            f"StairwellTrimX_{tx:+.1f}",
            [((0.12, 2.1, 0.06), (tx, 0.0, DECK_Z + 0.11))],
            col, MAT["deck_dark"]))
    # Guard rails along both sides of the slot (open at the east
    # end where passengers step off onto the main deck).
    for side in (-1.0, 1.0):
        y = side * 1.06
        for gx in (-10.4, -9.15, -7.9, -6.65, -5.4):
            objs.append(add_cylinder_between(
                (gx, y, DECK_Z + 0.09), (gx, y, DECK_Z + 0.92), 0.03,
                f"StairwellRailPost_{int(side):+d}_{gx:+.0f}", col,
                MAT["metal_dark"], segments=8))
        objs.append(add_cylinder_between(
            (-10.5, y, DECK_Z + 0.92), (-5.3, y, DECK_Z + 0.92), 0.045,
            f"StairwellRailTop_{int(side):+d}", col, MAT["metal_dark"],
            segments=10))
    for side in (-1.0, 1.0):
        objs.append(add_rounded_box(
            f"SunDeck_EdgeBeam_{int(side):+d}",
            (2 * DECK_HALF_LEN, 0.22, 0.30),
            (0.0, side * DECK_HALF_WIDTH, DECK_Z - 0.05), col,
            MAT["deck_dark"], bevel=0.03, segments=2))
    for bx in (-10, -5, 0, 5, 10):
        objs.append(add_boxes(f"SunDeck_Beam_{bx}",
                              [((0.25, 2 * DECK_HALF_WIDTH, 0.9),
                                (bx, 0.0, DECK_Z - 0.55))], col,
                              MAT["deck_dark"]))
    # Railings: posts + continuous top rails both sides.
    for side in (-1.0, 1.0):
        y = side * (DECK_HALF_WIDTH - 0.08)
        for px in np.linspace(-DECK_HALF_LEN + 0.3, DECK_HALF_LEN - 0.3, 12):
            objs.append(add_cylinder_between(
                (float(px), y, DECK_Z + 0.09),
                (float(px), y, DECK_Z + 0.88), 0.03,
                f"SunDeckRailPost_{int(side):+d}_{px:.0f}", col,
                MAT["metal_dark"], segments=8))
        objs.append(add_cylinder_between(
            (-DECK_HALF_LEN + 0.3, y, DECK_Z + 0.88),
            (DECK_HALF_LEN - 0.3, y, DECK_Z + 0.88), 0.045,
            f"SunDeckRailTop_{int(side):+d}", col, MAT["metal_dark"],
            segments=10))
    # Bathing towels laid on the deck floor (benches removed by
    # request): flat towel, white end stripe and a rolled head end.
    towel_specs = [
        (7.5, -1.25, 12.0, "towel_coral"),
        (4.2, 1.30, -18.0, "towel_aqua"),
        (0.6, -1.40, 24.0, "towel_sand"),
        (-3.4, 1.20, -9.0, "towel_coral"),
        (-6.8, -1.72, 19.0, "towel_aqua"),
    ]
    for ti, (tx, ty, tdeg, tmat) in enumerate(towel_specs):
        th = math.radians(tdeg)
        ux, uy = math.cos(th), math.sin(th)
        vx, vy = -math.sin(th), math.cos(th)
        objs.append(add_rounded_box(
            f"BathingTowel_{ti}", (1.75, 0.72, 0.035),
            (tx, ty, DECK_Z + 0.115), col, MAT[tmat], bevel=0.015,
            segments=2, rot_z=th))
        objs.append(add_rounded_box(
            f"BathingTowelStripe_{ti}", (0.28, 0.74, 0.012),
            (tx - 0.62 * ux, ty - 0.62 * uy, DECK_Z + 0.138), col,
            MAT["towel_white"], bevel=0.005, segments=1, rot_z=th))
        objs.append(add_cylinder_between(
            (tx + 0.74 * ux - 0.30 * vx, ty + 0.74 * uy - 0.30 * vy,
             DECK_Z + 0.17),
            (tx + 0.74 * ux + 0.30 * vx, ty + 0.74 * uy + 0.30 * vy,
             DECK_Z + 0.17), 0.085, f"BathingTowelRoll_{ti}", col,
            MAT[tmat], segments=12))
    # Equipment lockers (electrolyser / battery) at aft deck corners.
    for side in (-1.0, 1.0):
        objs.append(add_rounded_box(
            f"DeckLocker_Electrolyser_{int(side):+d}", (2.4, 0.85, 1.15),
            (-10.0, side * 1.85, DECK_Z + 0.66), col, MAT["equip"],
            bevel=0.05, segments=2))
        objs.append(add_boxes(
            f"DeckLockerStripe_{int(side):+d}",
            [((2.42, 0.87, 0.16), (-10.0, side * 1.85, DECK_Z + 1.02))],
            col, MAT["hotband"]))
    # Hot-air ducts along both deck sides + aft drops into the hull.
    for side in (-1.0, 1.0):
        y = side * (DECK_HALF_WIDTH + 0.45)
        z = DECK_Z + 0.75
        objs.append(add_cylinder_between(
            (DECK_HALF_LEN - 0.5, y, z), (-DECK_HALF_LEN + 0.5, y, z),
            0.22, f"HotAirDuct_{int(side):+d}", col, MAT["duct"],
            segments=16))
        for bx in (-8, -4, 0, 4, 8):
            objs.append(add_cylinder_between(
                (bx - 0.12, y, z), (bx + 0.12, y, z), 0.24,
                f"HotAirBand_{int(side):+d}_{bx}", col, MAT["hotband"],
                segments=16))
        objs.append(add_cylinder_between(
            (-DECK_HALF_LEN + 0.5, y, z), (-DECK_HALF_LEN + 0.5, y, 0.6),
            0.20, f"HotAirDrop_{int(side):+d}", col, MAT["duct"],
            segments=14))
    # Batteries now sit in the gondola aft bay (concept); the space
    # under the deck is occupied by the opaque gas-cell crowns
    # (build_gas_cell_crowns) and the gondola staircase.
    log(f"sun deck: floor {2*DECK_HALF_LEN:.0f} x {2*DECK_HALF_WIDTH:.1f} m "
        f"at z={DECK_Z} m, railings, towels, hot-air ducts, stairwell")
    return objs


def build_gas_cell_crowns(col):
    """Opaque segmented lifting-gas cells directly beneath the sun deck.

    Two longitudinal rows (y = +-2.3 m, clear of the centre staircase),
    four segments each, crowns just under the deck floor/beams. These
    are the visible upper cells under the deck; the main H2 cell body
    below them (build_gas_cells) remains the schematic bulk volume.
    """
    objs = []
    for side in (-1.0, 1.0):
        for ci, cx in enumerate((-7.8, -2.6, 2.6, 7.8)):
            objs.append(add_uv_sphere(
                (cx, side * 2.3, 1.55), 1.0,
                f"GasCellCrown_{int(side):+d}_{ci}", col, MAT["cellcrown"],
                scale=(2.35, 1.22, 1.22), segments=28, rings=14))
            # Dark strap bands around each segment (seam/retention).
            for bi, bx in enumerate((cx - 1.25, cx + 1.25)):
                objs.append(add_cylinder_between(
                    (bx - 0.09, side * 2.3, 1.55),
                    (bx + 0.09, side * 2.3, 1.55), 1.24,
                    f"GasCellStrap_{int(side):+d}_{ci}_{bi}", col,
                    MAT["h2seam"], segments=24))
    log("gas-cell crowns: 8 opaque segments under the sun deck")
    return objs


def build_staircase(col):
    """Straight flight: sun-deck aft landing -> gondola aft roof hatch.

    Top tread just below deck level aft of the main floor (through
    the stairwell gap), descending forward/down the hull centreline
    between the gas-cell rows to a landing on the gondola roof aft
    end (x ~ +1.5 m), where a teal hatch drops into the gondola.
    27 treads, rise 0.378 m, going 0.43 m (~41 deg steep ship stair).
    """
    objs = []
    step0_x, step0_z = -10.0, 2.67
    dx, dz, n_treads = 0.43, 0.378, 27
    tread_boxes = []
    for i in range(n_treads):
        tread_boxes.append(((0.46, 1.9, 0.07),
                            (step0_x + i * dx, 0.0, step0_z - i * dz)))
    objs.append(add_boxes("Staircase_Treads", tread_boxes, col,
                          MAT["deck"]))
    last_x = step0_x + (n_treads - 1) * dx
    last_z = step0_z - (n_treads - 1) * dz
    for side in (-1.0, 1.0):
        tag = f"{int(side):+d}"
        objs.append(add_cylinder_between(
            (step0_x - 0.25, side * 0.88, step0_z - 0.30),
            (last_x + 0.25, side * 0.88, last_z - 0.30), 0.09,
            f"Staircase_Stringer_{tag}", col, MAT["deck_dark"],
            segments=10))
        objs.append(add_cylinder_between(
            (step0_x - 0.30, side * 0.95, step0_z + 0.95),
            (last_x + 0.30, side * 0.95, last_z + 0.95), 0.045,
            f"Staircase_Handrail_{tag}", col, MAT["metal_dark"],
            segments=10))
        for i in range(0, n_treads, 3):
            sx = step0_x + i * dx
            sz = step0_z - i * dz
            objs.append(add_cylinder_between(
                (sx, side * 0.92, sz), (sx, side * 0.92, sz + 0.92),
                0.03, f"Staircase_Baluster_{tag}_{i}", col,
                MAT["metal_dark"], segments=8))
    # Bottom landing on the gondola roof + teal aft hatch into cabin.
    objs.append(add_rounded_box(
        "Staircase_BottomLanding", (1.5, 2.0, 0.14), (1.55, 0.0, -7.32),
        col, MAT["deck_dark"], bevel=0.03, segments=2))
    objs.append(add_rounded_box(
        "Gondola_AftRoofHatch", (1.1, 1.3, 0.18), (1.55, 0.0, -7.48),
        col, MAT["accent"], bevel=0.04, segments=2))
    log(f"staircase: {n_treads} treads, deck aft landing "
        f"(x={step0_x:.1f} m, z={step0_z:.2f} m) to gondola aft roof "
        f"hatch (x=+1.55 m, z=-7.4 m)")
    return objs


def build_extra_solar(col):
    """More solar area: (a) outer skin directly beneath the canopy
    over the upper hull sides, (b) under-deck wing panels flanking
    the sun deck below floor level, angled up toward the canopy."""
    objs = []
    # (a) Outer skin just inside the canopy: rows at +-58 / +-72 deg,
    #     0.5 m inside the hull surface.
    panel_len, thick = 3.0, 0.06
    rows = ((-72.0, 1.7), (-58.0, 1.9), (58.0, 1.9), (72.0, 1.7))
    s = 0.24 * LENGTH
    s_end = 0.62 * LENGTH
    idx = 0
    while s + panel_len <= s_end:
        s_mid = s + panel_len / 2.0
        x_mid = x_from_station(s_mid)
        r_base = max(hull_radius_at_x(x_mid) - 0.5, 0.5)
        ds = 0.6
        dr_dx = (hull_radius_at_x(x_mid + ds)
                 - hull_radius_at_x(x_mid - ds)) / (2.0 * ds)
        rot_y = -math.atan(dr_dx)
        for row_deg, width in rows:
            th = math.radians(row_deg)
            for suffix, r_off, size, mat, bev in (
                    ("Frame", 0.0, (panel_len + 0.16, width + 0.16, 0.05),
                     MAT["solar_frame"], 0.02),
                    ("Panel", 0.07, (panel_len, width, thick),
                     MAT["solar"], 0.02)):
                rr = r_base + r_off
                objs.append(add_rounded_box(
                    f"CanopySkin{suffix}_{idx:02d}_{int(row_deg):+d}",
                    size, (x_mid, rr * math.sin(th), rr * math.cos(th)),
                    col, mat, bevel=bev, segments=2, rot_x=-th,
                    rot_y=rot_y))
        s += panel_len + 0.45
        idx += 1
    # (b) Under-deck wing panels below deck floor level, flanking
    #     the sun deck and tilted up/outboard toward the canopy.
    tilt = math.radians(28.0)
    wing_stations = (-8.5, -5.1, -1.7, 1.7, 5.1, 8.5)
    wi = 0
    for side in (-1.0, 1.0):
        for cx in wing_stations:
            y, z = side * 4.05, 2.28
            objs.append(add_rounded_box(
                f"UnderDeckWingFrame_{wi}", (3.1, 2.8, 0.05),
                (cx, y, z - 0.04), col, MAT["solar_frame"], bevel=0.02,
                segments=2, rot_x=-side * tilt))
            objs.append(add_rounded_box(
                f"UnderDeckWingPanel_{wi}", (2.95, 2.65, 0.06),
                (cx, y + side * 0.03, z + 0.05), col, MAT["solar"],
                bevel=0.02, segments=2, rot_x=-side * tilt))
            wi += 1
        for cx in (-8.5, 0.0, 8.5):
            objs.append(add_cylinder_between(
                (cx, side * 2.45, 2.95), (cx, side * 5.0, 1.75), 0.05,
                f"UnderDeckWingStrut_{int(side):+d}_{cx:+.0f}", col,
                MAT["deck_dark"], segments=10))
    log(f"extra solar: canopy skin {idx} stations x 4 rows (0.5 m "
        f"inside canopy) + {wi} under-deck wing panels")
    return objs


# ---------------------------------------------------------------------------
# Tail fins: X-configuration, fixed + teal control surfaces
# ---------------------------------------------------------------------------


def _fin_plate(name, outline_sr, thickness, material, collection):
    verts = [(x_from_station(s * LENGTH), 0.0, r) for s, r in outline_sr]
    bm = bmesh.new()
    bmverts = [bm.verts.new(v) for v in verts]
    edges = [bm.edges.new((bmverts[i],
                           bmverts[(i + 1) % len(bmverts)]))
             for i in range(len(bmverts))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False,
                            edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    solidify = obj.modifiers.new("Solidify", "SOLIDIFY")
    solidify.thickness = thickness
    solidify.offset = 0.0
    solidify.use_even_offset = True
    apply_modifier(obj, solidify)
    bevel = obj.modifiers.new("Bevel", "BEVEL")
    bevel.width = 0.12
    bevel.segments = 3
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(30.0)
    bevel.use_clamp_overlap = True
    apply_modifier(obj, bevel)
    set_smooth(obj, angle_deg=42.0)
    return obj


def build_fins(col):
    def root_r(u):
        return max(0.0, hull_radius_at_u(u) - 0.18)

    fixed_outline = [(0.700, root_r(0.700)), (0.800, FIN_TIP_RADIUS),
                     (0.875, FIN_TIP_RADIUS), (0.875, root_r(0.875))]
    ctrl_outline = [(0.880, root_r(0.880)), (0.880, FIN_TIP_RADIUS * 0.99),
                    (0.940, FIN_TIP_RADIUS * 0.97), (0.955, root_r(0.955))]
    fixed = _fin_plate("Fin_Fixed_Base", fixed_outline, 0.42, MAT["fin"], col)
    control = _fin_plate("Fin_Control_Base", ctrl_outline, 0.28,
                         MAT["accent"], col)
    objects = []
    for label, deg in (("NE45", 45.0), ("SE135", 135.0),
                       ("SW225", 225.0), ("NW315", 315.0)):
        rot = math.radians(deg)
        for base, suffix in ((fixed, "Fixed"), (control, "Control")):
            copy = base.copy()
            copy.data = base.data.copy()
            copy.name = f"Fin_{label}_{suffix}"
            copy.rotation_euler = (rot, 0.0, 0.0)
            col.objects.link(copy)
            objects.append(copy)
    for base in (fixed, control):
        bpy.data.objects.remove(base, do_unlink=True)
    log(f"fins (X-config): {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Gondola: panoramic cabin for 6 pax + 2 crew cockpit, doors, gear
# ---------------------------------------------------------------------------

GONDOLA_S0 = 17.0  # metres from nose to gondola front (x = +13)


def _gondola_section(t: float):
    station = GONDOLA_S0 + t * GONDOLA_LENGTH
    x = x_from_station(station)
    q = smoothstep(0.0, 0.035, t) * smoothstep(0.0, 0.035, 1.0 - t)
    q = max(q, 0.03)
    a = 0.5 * GONDOLA_WIDTH * q
    b = 1.25 * q
    zc = hull_bottom_z(x) - 0.82 * b
    return x, a, b, zc


def loft_sections(sections, name, collection, material=None):
    m = len(sections[0])
    verts = []
    for ring in sections:
        verts.extend(ring)
    faces = []
    for k in range(len(sections) - 1):
        a, b = k * m, (k + 1) * m
        for i in range(m):
            j = (i + 1) % m
            faces.append((a + i, a + j, b + j, b + i))
    c0 = len(verts)
    verts.append(tuple(sum(p[d] for p in sections[0]) / m for d in range(3)))
    for i in range(m):
        faces.append((c0, i, (i + 1) % m))
    c1 = len(verts)
    verts.append(tuple(sum(p[d] for p in sections[-1]) / m
                       for d in range(3)))
    base = (len(sections) - 1) * m
    for i in range(m):
        faces.append((c1, base + (i + 1) % m, base + i))
    obj = mesh_object(name, verts, faces, collection, material=material)
    recalc_normals(obj)
    return obj


def build_gondola(col):
    n, seg = 61, 40
    rings = []
    for k in range(n):
        t = k / (n - 1)
        x, a, b, zc = _gondola_section(t)
        ring = []
        for i in range(seg):
            ang = 2.0 * math.pi * i / seg
            c, s = math.cos(ang), math.sin(ang)
            cy = a * math.copysign(abs(c) ** (2.0 / 3.0), c)
            cz = zc + b * math.copysign(abs(s) ** (2.0 / 3.0), s)
            cz = min(cz, hull_bottom_z(x, cy) + 0.15)
            ring.append((x, cy, cz))
        rings.append(ring)
    body = loft_sections(rings, "Gondola_Body", col, MAT["gondola"])
    set_smooth(body)
    objects = [body]

    x_f, a_f, b_f, zc_f = _gondola_section(0.07)
    objects.append(add_uv_sphere(
        (x_f - 0.55, 0.0, zc_f + 0.55), 1.0, "Gondola_CockpitGlazing", col,
        MAT["glass"], scale=(1.50, a_f * 0.92, 0.62),
        segments=32, rings=16))

    pane_boxes = []
    t = 0.14
    while t <= 0.58:
        x, a, b, zc = _gondola_section(t)
        for side in (-1.0, 1.0):
            pane_boxes.append(((1.35, 0.10, 0.85),
                               (x, side * (a + 0.01), zc + 0.22)))
        t += 1.65 / GONDOLA_LENGTH
    panes_bm = bmesh.new()
    for size, loc in pane_boxes:
        created = bmesh.ops.create_cube(panes_bm, size=1.0)
        verts = created["verts"]
        bmesh.ops.scale(panes_bm, vec=Vector(size), verts=verts)
        bmesh.ops.translate(panes_bm, vec=Vector(loc), verts=verts)
    pane_mesh = bpy.data.meshes.new("Gondola_WindowPanes")
    panes_bm.to_mesh(pane_mesh)
    panes_bm.free()
    pane_mesh.materials.append(MAT["glass"])
    panes_obj = bpy.data.objects.new("Gondola_WindowPanes", pane_mesh)
    col.objects.link(panes_obj)
    recalc_normals(panes_obj)
    bevel = panes_obj.modifiers.new("Bevel", "BEVEL")
    bevel.width = 0.04
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(30.0)
    bevel.use_clamp_overlap = True
    apply_modifier(panes_obj, bevel)
    objects.append(panes_obj)

    # Passenger doors (both sides, aft cabin) + handles.
    for side, tag in ((-1.0, "Port"), (1.0, "Starboard")):
        x_d, a_d, b_d, zc_d = _gondola_section(0.68)
        objects.append(add_rounded_box(
            f"Gondola_Door_{tag}", (1.05, 0.08, 1.65),
            (x_d, side * (a_d + 0.02), zc_d + 0.05), col, MAT["accent"],
            bevel=0.05, segments=2))
        objects.append(add_boxes(
            f"Gondola_DoorHandle_{tag}",
            [((0.4, 0.10, 0.12), (x_d - 0.3, side * (a_d + 0.08), zc_d))],
            col, MAT["metal_dark"]))

    x_k, a_k, b_k, zc_k = _gondola_section(0.5)
    objects.append(add_rounded_box(
        "Gondola_KeelBeam", (GONDOLA_LENGTH * 0.70, 0.55, 0.30),
        (x_k, 0.0, zc_k - b_k - 0.10), col, MAT["accent"],
        bevel=0.12, segments=3))

    counter = 0
    for t in (0.15, 0.50, 0.85):
        x, a, b, zc = _gondola_section(t)
        for side in (-1.0, 1.0):
            p_gond = (x, side * a * 0.65, zc + b * 0.72)
            p_hull = (x, side * a * 0.65,
                      hull_bottom_z(x, side * a * 0.65) + 0.05)
            strut = add_cylinder_between(
                p_gond, p_hull, 0.07, f"GondolaStrut_{counter}", col,
                MAT["metal_dark"], segments=10)
            if strut is not None:
                objects.append(strut)
            counter += 1

    wi = 0
    for t in (0.18, 0.82):
        x, a, b, zc = _gondola_section(t)
        bottom_z = zc - b
        for side in (-1.0, 1.0):
            wy = side * (a + 0.30)
            wz = bottom_z - 0.38
            for obj in (
                add_cylinder_between((x, side * a * 0.72, bottom_z + 0.28),
                                     (x, wy, wz), 0.11,
                                     f"LandingStrut_{wi}", col,
                                     MAT["metal_dark"], segments=10),
                add_cylinder_between((x, wy - 0.16, wz), (x, wy + 0.16, wz),
                                     0.38, f"LandingWheel_{wi}", col,
                                     MAT["tyre"], segments=20),
                add_cylinder_between((x, wy - 0.19, wz), (x, wy + 0.19, wz),
                                     0.18, f"LandingHub_{wi}", col,
                                     MAT["metal_dark"], segments=16),
            ):
                if obj is not None:
                    objects.append(obj)
            wi += 1
    log(f"gondola: 13 m panoramic cabin (6 pax) + 2-crew cockpit, "
        f"{len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Propulsion: 2 H2 jet-turbine pods with rear ducted fans + 2 electric
# ducted manoeuvring fans at the gondola; external H2 fuel tanks.
# ---------------------------------------------------------------------------


def build_propeller(name, hub, radius_m, spin_deg, collection):
    bm = bmesh.new()
    for k in range(3):
        created = bmesh.ops.create_uvsphere(bm, u_segments=16,
                                            v_segments=10, radius=1.0)
        verts = created["verts"]
        bmesh.ops.scale(bm, vec=Vector((0.055, radius_m * 0.11,
                                        radius_m * 0.47)), verts=verts)
        bmesh.ops.translate(bm, vec=Vector((0.0, 0.0, radius_m * 0.53)),
                            verts=verts)
        ang = math.radians(spin_deg + 120.0 * k)
        mat = (Matrix.Translation(Vector(hub))
               @ Matrix.Rotation(ang, 4, "X"))
        bmesh.ops.transform(bm, matrix=mat, verts=verts)
    created = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10,
                                        radius=1.0)
    verts = created["verts"]
    bmesh.ops.scale(bm, vec=Vector((0.36, 0.18, 0.18)), verts=verts)
    mat = Matrix.Translation(Vector(hub) - Vector((0.08, 0.0, 0.0)))
    bmesh.ops.transform(bm, matrix=mat, verts=verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(MAT["prop"])
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def build_duct(name, centre, prop_radius, collection, material):
    """Annular duct (closed lathe loop) in the YZ plane at centre.x."""
    xc, y, z = centre
    prof = []
    steps = 14
    for i in range(steps + 1):
        a = 2.0 * math.pi * i / steps
        prof.append((xc + 0.30 * math.cos(a),
                     prop_radius + 0.20 + 0.30 * math.sin(a)))
    duct = lathe_x(prof, 36, name, collection, material)
    # lathe_x revolves about X through origin; shift to (y,z).
    for vert in duct.data.vertices:
        vert.co.y += y
        vert.co.z += z
    duct.data.update()
    set_smooth(duct)
    return duct


def _main_pod(idx, label, side, col):
    objects = []
    u = 0.58
    x = x_from_station(u * LENGTH)
    r_h = hull_radius_at_u(u)
    y = side * (r_h + 1.55)
    z = -1.4
    nac_scale = (3.1, 0.78, 0.78)
    nacelle = add_uv_sphere((x, y, z), 1.0, f"Pod_{idx}_{label}_Nacelle",
                            col, MAT["pod"], scale=nac_scale,
                            segments=32, rings=16)
    objects.append(nacelle)
    objects.append(add_cylinder_between(
        (x + nac_scale[0] - 0.25, y, z), (x + nac_scale[0] + 0.03, y, z),
        0.45, f"Pod_{idx}_{label}_TurbineIntake", col, MAT["pod_dark"],
        segments=20))
    objects.append(add_uv_sphere(
        (x + nac_scale[0] - 0.55, y, z), 1.0, f"Pod_{idx}_{label}_NoseTip",
        col, MAT["accent"], scale=(0.55, 0.55, 0.55),
        segments=24, rings=12))
    # Turbine exhaust stack angled up/aft on the outboard side.
    objects.append(add_cylinder_between(
        (x - 1.6, y + side * 0.55, z + 0.35),
        (x - 2.6, y + side * 0.75, z + 0.55), 0.20,
        f"Pod_{idx}_{label}_Exhaust", col, MAT["pod_dark"], segments=14))
    # Struts to hull.
    yz_len = math.hypot(y, z)
    ay, az = y / yz_len, z / yz_len
    for j, dx in enumerate((-1.3, 1.3)):
        objects.append(add_cylinder_between(
            (x + dx, y - ay * 0.3, z - az * 0.3),
            (x + dx, (r_h - 0.12) * ay, (r_h - 0.12) * az), 0.16,
            f"Pod_{idx}_{label}_Strut{j}", col, MAT["pod_dark"],
            segments=12))
    # Rear ducted fan driven by the turbine/electric hybrid shaft.
    hub = (x - nac_scale[0] - 0.55, y, z)
    prop_r = MAIN_PROP_DIAMETER / 2.0
    objects.append(build_duct(f"Pod_{idx}_{label}_Duct", hub, prop_r, col,
                              MAT["pod"]))
    objects.append(build_propeller(f"Fan_{idx}_{label}", hub, prop_r,
                                   15.0 + 40.0 * idx, col))
    objects.append(add_cylinder_between(
        (x - nac_scale[0] + 0.2, y, z), (hub[0] + 0.1, y, z), 0.15,
        f"Pod_{idx}_{label}_Shaft", col, MAT["pod_dark"], segments=12))
    return objects, nacelle


def _gondola_fan(idx, label, side, col):
    objects = []
    x, a, b, zc = _gondola_section(0.80)
    y = side * (a + 1.05)
    z = zc + 0.15
    prop_r = FAN_PROP_DIAMETER / 2.0
    hub = (x, y, z)
    objects.append(build_duct(f"Fan_{idx}_{label}_Duct", hub, prop_r, col,
                              MAT["pod"]))
    objects.append(build_propeller(f"Fan_{idx}_{label}", hub, prop_r,
                                   30.0 + 40.0 * idx, col))
    objects.append(add_uv_sphere((x, y, z), 1.0, f"Fan_{idx}_{label}_Motor",
                                 col, MAT["accent"],
                                 scale=(0.85, 0.34, 0.34),
                                 segments=20, rings=10))
    objects.append(add_cylinder_between(
        (x + 0.6, side * a * 0.8, zc + 0.55),
        (x + 0.4, y - side * 0.5, z), 0.11, f"Fan_{idx}_{label}_Pylon",
        col, MAT["pod_dark"], segments=10))
    return objects


def build_propulsion(col):
    all_objects, nacelles = [], []
    for idx, (label, side) in enumerate((("Port", -1.0),
                                         ("Starboard", 1.0))):
        objs, nac = _main_pod(idx, label, side, col)
        all_objects.extend(objs)
        nacelles.append(nac)
    for idx, (label, side) in enumerate((("Port", -1.0),
                                         ("Starboard", 1.0))):
        all_objects.extend(_gondola_fan(idx, label, side, col))
    # External H2 fuel tanks saddled on the lower aft hull.
    for side, tag in ((-1.0, "Port"), (1.0, "Starboard")):
        y = side * 5.1
        z = -4.9
        tank = add_uv_sphere((-15.0, y, z), 1.0, f"H2FuelTank_{tag}", col,
                             MAT["tank"], scale=(3.6, 1.05, 1.05),
                             segments=28, rings=14)
        all_objects.append(tank)
        nacelles.append(tank)
        all_objects.append(add_cylinder_between(
            (-15.2, y - side * 0.75, z + 0.75),
            (-15.2, y - side * 1.3, z + 1.6), 0.13,
            f"H2TankStrutA_{tag}", col, MAT["metal_dark"], segments=10))
        all_objects.append(add_cylinder_between(
            (-13.2, y - side * 0.75, z + 0.75),
            (-13.2, y - side * 1.3, z + 1.6), 0.13,
            f"H2TankStrutB_{tag}", col, MAT["metal_dark"], segments=10))
        # Orange fuel band around tank mid-length.
        band = add_cylinder_between((-15.45, y, z), (-14.55, y, z), 1.07,
                                    f"H2TankBand_{tag}", col,
                                    MAT["hotband"], segments=24)
        if band is not None:
            all_objects.append(band)
    log(f"propulsion: {len(all_objects)} objects (2 turbine pods with "
        f"ducted fans, 2 gondola e-fans, 2 H2 tanks)")
    return all_objects, nacelles


# ---------------------------------------------------------------------------
# Markings
# ---------------------------------------------------------------------------


def _font():
    try:
        return bpy.data.fonts.load(FONT_PATH)
    except Exception as exc:
        log(f"WARNING: cannot load font ({exc}); using Blender default")
        return None


def _text_object(body, size, name, collection, material):
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.extrude = 0.03
    curve.resolution_u = 4
    font = _font()
    if font is not None:
        curve.font = font
    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.view_layer.objects.active
    obj.select_set(False)
    obj.data.materials.clear()
    obj.data.materials.append(material)
    return obj


def _flat_text(body, size, name, collection, material):
    obj = _text_object(body, size, name, collection, material)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)
    return obj


def _side_text(flat, name, collection, x_centre, z_centre, side):
    obj = flat.copy()
    obj.data = flat.data.copy()
    obj.name = name
    collection.objects.link(obj)
    for vert in obj.data.vertices:
        thickness = vert.co.y
        x = vert.co.x + x_centre
        if side > 0:
            x = 2.0 * x_centre - x
        z = vert.co.z + z_centre
        r = hull_radius_at_x(x)
        y_surf = math.sqrt(max(r * r - z * z, 0.0))
        y = side * (y_surf + 0.05) + thickness
        vert.co = (x, y, z)
    obj.data.update()
    recalc_normals(obj)
    return obj


def build_logo(col, name_obj, z_centre, diameter, segments=24):
    """Wrap the OpenAirship A-in-O roundel onto both hull sides, forward of the name."""
    xs = [v.co.x for v in name_obj.data.vertices]
    x_logo = max(xs) + 0.15 + diameter / 2

    src = MAT["text_dark"]
    teal = (0.05, 0.23, 0.26, 1.0)
    if src.use_nodes:
        for node in src.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                teal = tuple(node.inputs["Base Color"].default_value)
    mat = bpy.data.materials.new("Marking_Logo")
    mat.use_nodes = True
    mat.blend_method = "CLIP"
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = teal
    bsdf.inputs["Roughness"].default_value = 0.5
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(
        str(HERE.parent.parent / "videos" / "branding" / "openairship-watermark-master.png"))
    uv = tree.nodes.new("ShaderNodeUVMap")
    tree.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    objects = []
    for side, suffix in ((-1, ""), (1, "_Mirror")):
        verts, faces, uvs = [], [], []
        for iz in range(segments + 1):
            for ix in range(segments + 1):
                x = x_logo - diameter / 2 + diameter * ix / segments
                z = z_centre - diameter / 2 + diameter * iz / segments
                r = hull_radius_at_x(x)
                y_surf = math.sqrt(max(r * r - z * z, 0.0))
                verts.append((x, side * (y_surf + 0.05), z))
                u = ix / segments
                if side > 0:
                    u = 1.0 - u
                uvs.append((u, iz / segments))
        for iz in range(segments):
            for ix in range(segments):
                a = iz * (segments + 1) + ix
                faces.append((a, a + 1, a + segments + 2, a + segments + 1))
        mesh = bpy.data.meshes.new(f"Marking_Logo{suffix}")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        uv_layer = mesh.uv_layers.new(name="UVMap")
        for loop in mesh.loops:
            uv_layer.data[loop.index].uv = uvs[loop.vertex_index]
        obj = bpy.data.objects.new(f"Marking_Logo{suffix}", mesh)
        col.objects.link(obj)
        obj.data.materials.append(mat)
        recalc_normals(obj)
        objects.append(obj)
    return objects


def build_markings(col):
    specs = [
        ("RUMMELSDORF", 2.7, 0.34, -1.9, "Name"),
        ("RL 01", 1.5, 0.745, -1.7, "Model"),
    ]
    objects = []
    for body, size, station_frac, z_centre, tag in specs:
        flat = _flat_text(body, size, f"Marking_{tag}_Base", col,
                          MAT["text_dark"])
        x_centre = x_from_station(station_frac * LENGTH)
        for side, suffix in ((-1, ""), (1, "_Mirror")):
            objects.append(_side_text(flat, f"Marking_{tag}{suffix}", col,
                                      x_centre, z_centre, side))
        bpy.data.objects.remove(flat, do_unlink=True)
    name_obj = next(o for o in objects if o.name == "Marking_Name")
    objects += build_logo(col, name_obj, z_centre=-1.9, diameter=2.6)
    log(f"markings: {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Scene: world, lights, cameras
# ---------------------------------------------------------------------------


def build_world():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("RL01_PromoSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    for node in list(nt.nodes):
        if node.type != "OUTPUT_WORLD":
            nt.nodes.remove(node)
    out = next(node for node in nt.nodes if node.type == "OUTPUT_WORLD")
    bg = nt.nodes.new("ShaderNodeBackground")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    elements = ramp.color_ramp.elements
    elements[0].position = 0.0
    elements[0].color = (0.72, 0.80, 0.88, 1.0)
    elements[1].position = 1.0
    elements[1].color = (0.08, 0.18, 0.38, 1.0)
    mid = elements.new(0.55)
    mid.color = (0.32, 0.49, 0.69, 1.0)
    nt.links.new(coord.outputs["Window"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_sun(name, rotation, energy, angle_deg=1.6,
            colour=(1.0, 0.97, 0.92)):
    data = bpy.data.lights.new(name, type="SUN")
    data.energy = energy
    data.angle = math.radians(angle_deg)
    data.color = colour
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = rotation
    return obj


def build_lights():
    key = add_sun("Sun_Key",
                  (math.radians(48.0), 0.0, math.radians(135.0)), 3.6,
                  angle_deg=0.8)
    fill = add_sun("Sun_Fill",
                   (math.radians(62.0), 0.0, math.radians(-40.0)), 0.8,
                   colour=(0.82, 0.88, 1.0))
    rim = add_sun("Sun_Rim",
                  (math.radians(72.0), 0.0, math.radians(-90.0)), 1.3)
    return [key, fill, rim]


def add_camera(name, location, target, lens=50.0, ortho=None):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_start = 0.3
    data.clip_end = 5000.0
    if ortho is not None:
        data.type = "ORTHO"
        data.ortho_scale = ortho
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    direction = Vector(target) - Vector(location)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return obj


def build_cameras():
    gx, ga, gb, gzc = _gondola_section(0.5)
    cameras = {
        "hero": add_camera("Cam_Hero", (74.0, 68.0, 30.0),
                           (0.0, 0.0, 0.0), lens=45.0),
        "side": add_camera("Cam_Side", (0.0, 165.0, 3.0),
                           (0.0, 0.0, 0.0), ortho=80.0),
        "front": add_camera("Cam_Front", (165.0, 0.0, 0.0),
                            (0.0, 0.0, 0.0), ortho=38.0),
        "top": add_camera("Cam_Top", (0.0, 0.0, 155.0),
                          (0.0, 0.0, 0.0), ortho=84.0),
        "gondola": add_camera("Cam_Gondola", (gx + 23.0, 27.0, gzc + 6.5),
                              (gx, 0.0, gzc), lens=55.0),
        "tail": add_camera("Cam_Tail", (-60.0, 47.0, 20.0),
                           (-23.0, 0.0, 0.0), lens=55.0),
        "rear": add_camera("Cam_Rear", (-72.0, 52.0, 22.0),
                           (-4.0, 0.0, -1.0), lens=50.0),
        "canopy": add_camera("Cam_Canopy", (34.0, 28.0, 24.0),
                             (4.0, 0.0, 4.5), lens=40.0),
        # Inside the hull, standing at the front of the sun deck
        # looking aft: towels foreground, stairwell + aft landing at
        # the far end, solar shell overhead, canopy beyond.
        "sundeck": add_camera("Cam_SunDeckInterior",
                              (10.2, 0.0, DECK_Z + 1.30),
                              (-14.0, 0.0, DECK_Z + 0.55), lens=32.0),
        # Inside the H2 cell body below the deck, on the centreline
        # looking aft/up the staircase flight: opaque cell crowns
        # flank above, treads/stringers/handrails recede to the deck.
        "staircase": add_camera("Cam_StaircaseCells",
                                (5.0, 0.0, -4.8), (-8.0, 0.0, 0.8),
                                lens=38.0),
    }
    return cameras


VIEWS = [
    ("01_hero", "hero", 1600, 900),
    ("02_side_starboard", "side", 1600, 900),
    ("03_front", "front", 1600, 900),
    ("04_top", "top", 1600, 900),
    ("05_gondola", "gondola", 1600, 900),
    ("06_tail_fins", "tail", 1600, 900),
    ("07_rear_quarter", "rear", 1600, 900),
    ("08_canopy_solar_deck", "canopy", 1600, 900),
    ("09_sundeck_interior", "sundeck", 1600, 900),
    ("10_staircase_gas_cells", "staircase", 1600, 900),
]


def render_views(cameras):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    scene.eevee.taa_render_samples = 32
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 8.0
    scene.eevee.gtao_factor = 1.0
    if hasattr(scene.eevee, "use_bloom"):
        scene.eevee.use_bloom = False
    scene.eevee.use_soft_shadows = True

    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    for filename, cam_key, width, height in VIEWS:
        scene.camera = cameras[cam_key]
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.filepath = str(RENDER_DIR / f"{filename}.png")
        bpy.ops.render.render(write_still=True)
        log(f"rendered renders/{filename}.png")


# ---------------------------------------------------------------------------
# Exports and manifest
# ---------------------------------------------------------------------------


def export_glb(path):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB",
                              export_apply=True, export_cameras=False,
                              export_lights=False, export_yup=True)
    log(f"wrote {path.name}")


def export_stl(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_mesh.stl(filepath=str(path), use_selection=True,
                            use_mesh_modifiers=True)
    bpy.ops.object.select_all(action="DESELECT")
    log(f"wrote {path.name}")


def world_bbox(objects):
    bpy.context.view_layer.update()
    mins = Vector((math.inf,) * 3)
    maxs = Vector((-math.inf,) * 3)
    for obj in objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            p = obj.matrix_world @ Vector(corner)
            for i in range(3):
                mins[i] = min(mins[i], p[i])
                maxs[i] = max(maxs[i], p[i])
    size = maxs - mins
    return (tuple(round(float(v), 3) for v in mins),
            tuple(round(float(v), 3) for v in size))


def estimate_mass_budget_kg():
    return {
        "envelope_lower_canopy_ribs_h2_cell_film": 1050,
        "solar_shell_extra_panels_sun_deck_and_staircase": 950,
        "frame_keel_fins_nose_tail_fittings": 500,
        "gondola_structure_and_interior": 600,
        "propulsion_2x_turbine_pods_plus_2_electric_ducted_fans": 650,
        "batteries_about_160kWh_pack": 800,
        "electrolyser_water_h2_fuel_system_excl_lift_gas": 450,
        "avionics_ballonets_valves_ballast_landing_gear": 350,
    }


def estimate_power_kw():
    out = {}
    a_front = math.pi / 4 * DIAMETER**2
    for kmh in (80, 120):
        v = kmh / 3.6
        q = 0.5 * 1.225 * v * v
        for cd in (0.06, 0.09):
            drag = q * a_front * cd
            out[f"{kmh}kmh_CdFront{cd}"] = {
                "drag_N": round(drag),
                "shaft_power_kW_at_75pct_prop_eff": round(drag * v / 0.75 / 1000),
            }
    return out


def write_manifest(model_objects, cfd_objects):
    triangles = vertices = 0
    for obj in model_objects:
        if obj.type != "MESH":
            continue
        triangles += sum(max(0, len(p.vertices) - 2)
                         for p in obj.data.polygons)
        vertices += len(obj.data.vertices)

    volume, surface = hull_volume_and_surface()
    mass = estimate_mass_budget_kg()
    payload_kg = 1000
    total_kg = sum(mass.values()) + payload_kg
    lift_table = {}
    for h in (0, 500, 1000, 2000):
        lift_table[f"{h}_m"] = {
            "day_hot_air_kg": round(net_lift_kg(volume, h, True), 1),
            "night_no_hot_air_kg": round(net_lift_kg(volume, h, False), 1),
        }
    rho_hot = 1.225 * 288.15 / (288.15 + DECK_DELTA_T_K)
    hot_share_day_pct = (LIFT_FRACTIONS["hot_air_deck"] * (1.225 - rho_hot)
                         / (LIFT_FRACTIONS["h2_cells"] * 1.140
                            + LIFT_FRACTIONS["he_blanket"] * 1.056
                            + LIFT_FRACTIONS["hot_air_deck"]
                            * (1.225 - rho_hot)) * 100)
    bbox_min, bbox_size = world_bbox(model_objects)
    solar_area_m2 = 340.0

    manifest = {
        "name": "Rummelsdorf Luftschiff RL 01",
        "type": "Hybrid He/H2/solar-hot-air airship concept",
        "model_type": "procedural Blender promotional artist's rendition",
        "generated": date.today().isoformat(),
        "blender_version": bpy.app.version_string,
        "author": {
            "role": "AI agent",
            "model": "Muse Ember 1.1 Free",
            "provider": "opencode",
            "note": "Procedural bpy from rl01_params.json. Unbuilt "
                    "concept; not a certified engineering/mass/CFD model.",
        },
        "units": "metres",
        "coordinate_system": {
            "origin": "hull centre",
            "x": "longitudinal, +X = nose, -X = tail",
            "y": "lateral, +Y = starboard",
            "z": "vertical, +Z = up",
        },
        "design_decisions": {
            "payload": "1000 kg = 6 passengers + 2 crew (+baggage/food)",
            "lift_mix_by_volume": LIFT_FRACTIONS,
            "lift_note": "Mostly hydrogen lift cells; helium is the inert "
                         "blanket surrounding the H2 cells for safety "
                         "(modelled as the 0.86-1.0 R shell space). "
                         "Hot-air deck <15% by volume and, at +45 K, "
                         "only ~2.6% of net lift (per-volume lift of "
                         f"heated air is ~{1.225-rho_hot:.3f} kg/m3).",
            "upper_hull": "Transparent upper half (+-82 deg sector) with "
                          "aluminium ribs/rings",
            "solar": "Cells on a curved shell 2.0 m below the canopy over "
                     "a walkable sun deck (floor z=+3.05 m); electricity "
                     "for propulsion, batteries, and water electrolysis "
                     "to hydrogen",
            "night_propulsion": "2x H2-capable jet-turbine pods with rear "
                                "ducted fans + 2 electric ducted "
                                "manoeuvring fans at the gondola",
            "performance_target": "80 km/h cruise, 120 km/h max",
            "size": "60.0 x 15.4 m is the sizing result inside the "
                    "requested 40-60 m band (DESIGN.md)",
        },
        "parameters": {k: PARAMS[k] for k in _DEFAULT_PARAMS},
        "dimensions": {
            "length_m": LENGTH,
            "diameter_m": DIAMETER,
            "fineness_ratio_L_over_D": round(LENGTH / DIAMETER, 3),
            "bbox_min_m": list(bbox_min),
            "bbox_size_m": list(bbox_size),
            "solar_offset_below_canopy_m": SOLAR_OFFSET_M,
            "sun_deck_floor_z_m": DECK_Z,
            "sun_deck_size_m": [2 * DECK_HALF_LEN, 2 * DECK_HALF_WIDTH],
            "gondola_length_m": GONDOLA_LENGTH,
            "gondola_width_m": GONDOLA_WIDTH,
            "canopy_diagonal_lattice": "fine two-family helical metal "
                                      "mesh (+-43 deg, ~0.6 m diamonds, "
                                      "0.075 m strands, ~24% coverage at "
                                      "max diameter), nose tip to tail "
                                      "over the transparent canopy "
                                      "(Faraday-cage style, schematic "
                                      "aperture - see DESIGN.md)",
            "staircase": "27-tread straight flight, sun-deck aft landing "
                         "through stairwell gap to gondola aft roof hatch",
            "gas_cells_beneath_sun_deck": "8 opaque segmented cell crowns "
                                          "(2 rows x 4) under deck floor",
            "sun_deck_furnishing": "bathing towels on floor (benches removed)",
            "fin_configuration": "X (45 deg), fixed + teal control surfaces",
            "propulsion_modelled": "2 turbine pods w/ rear ducted fans, "
                                   "2 gondola electric ducted fans, "
                                   "2 external H2 fuel tanks",
        },
        "first_order_estimates": {
            "hull_volume_m3": round(volume, 1),
            "hull_surface_m2": round(surface, 1),
            "net_lift_kg_by_altitude_ISA": lift_table,
            "hot_air_share_of_day_net_lift_pct_at_SL": round(hot_share_day_pct, 1),
            "mass_budget_kg": mass,
            "payload_kg": payload_kg,
            "total_mass_kg": total_kg,
            "margin_SL_day_pct": round(
                (net_lift_kg(volume, 0, True) / total_kg - 1) * 100, 1),
            "margin_SL_night_pct": round(
                (net_lift_kg(volume, 0, False) / total_kg - 1) * 100, 1),
            "margin_1000m_day_pct": round(
                (net_lift_kg(volume, 1000, True) / total_kg - 1) * 100, 1),
            "drag_power_estimates": estimate_power_kw(),
            "solar_estimate": {
                "array_area_m2_assumed_effective": solar_area_m2,
                "modelled_gross_panel_area_m2_approx": 400,
                "peak_kWp_at_1000W_m2_22pct": round(solar_area_m2 * 0.22, 1),
                "layers_modelled": "inner shell 2 m below canopy + outer "
                                  "skin 0.5 m inside canopy (+-58/72 deg) "
                                  "+ under-deck wing panels",
                "note": "First-order only; layers mutually shade, so "
                        "effective area < gross. Surplus solar for "
                        "electrolysis is of order 2-4 kg H2/day on a good "
                        "day (DESIGN.md) - makeup and fuel supplement, "
                        "not a daily lift refill.",
            },
            "note": "Volume/surface integrated from hull profile; lift "
                    "from airship-equation.md with ISA densities. Mass "
                    "budget is a concept target allocation (DESIGN.md), "
                    "not a closed mass statement.",
        },
        "statistics": {"objects": len(model_objects),
                       "vertices": vertices, "triangles": triangles},
        "limitations": [
            "Concept phase only; no vehicle built, nothing certified.",
            "Mass budget is a target allocation, not mass-closed; "
            "1000 m margin is thin and needs ballonet/vent trim design.",
            "Modelled H2 body (0.86 R) is a schematic inner volume, not "
            "a cell-by-cell tank layout; the 8 opaque cell crowns under "
            "the sun deck are the visible upper cells. He blanket is "
            "the shell space outside the H2 body and is not meshed as "
            "a separate surface. Extra solar layers (canopy skin + "
            "under-deck wings) mutually shade; effective area assumed "
            "340 m2 of ~400 m2 gross, and their mass is in the budget.",
            "Solar/electrolysis/battery sizing is first-order; daily H2 "
            "harvest (~1-2.5 kg from surplus) cannot refill lift cells.",
            "CFD STL is separate overlapping shells, not a watertight "
            "union - repair before meshing.",
            "Transparent canopy material is a promotional alpha shader, "
            "not a physical ETFE transmission model.",
        ],
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n")
    log(f"wrote {MANIFEST_PATH.name}: V={volume:.0f} m3, "
        f"total mass target {total_kg} kg, "
        f"SL margins day/night "
        f"{manifest['first_order_estimates']['margin_SL_day_pct']}%/"
        f"{manifest['first_order_estimates']['margin_SL_night_pct']}%")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_scene_units()
    build_materials()

    col_hull = new_collection("Hull")
    col_internal = new_collection("Internal_Gas_SunDeck")
    col_fins = new_collection("Fins")
    col_gondola = new_collection("Gondola")
    col_pods = new_collection("Propulsion")
    col_mark = new_collection("Markings")

    hull_objs = build_hull(col_hull)
    accent_objs = build_accents(col_hull)
    gas_objs = build_gas_cells(col_internal)
    deck_objs = build_solar_shell_and_deck(col_internal)
    crown_objs = build_gas_cell_crowns(col_internal)
    stair_objs = build_staircase(col_internal)
    extra_solar_objs = build_extra_solar(col_internal)
    fin_objs = build_fins(col_fins)
    gondola_objs = build_gondola(col_gondola)
    pod_objs, nacelles = build_propulsion(col_pods)
    marking_objs = build_markings(col_mark)

    build_world()
    build_lights()
    cameras = build_cameras()

    model_objects = (hull_objs + accent_objs + gas_objs + deck_objs
                     + crown_objs + stair_objs + extra_solar_objs
                     + fin_objs + gondola_objs + pod_objs + marking_objs)
    gondola_body = next(o for o in gondola_objs
                        if o.name == "Gondola_Body")
    cfd_objects = hull_objs + fin_objs + [gondola_body] + nacelles

    write_manifest(model_objects, cfd_objects)
    export_glb(GLB_PATH)
    export_stl(cfd_objects, STL_PATH)
    render_views(cameras)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    log(f"saved {BLEND_PATH.name}; done")


if __name__ == "__main__":
    main()
