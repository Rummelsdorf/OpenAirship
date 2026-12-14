#!/usr/bin/env python3
"""
Build a procedural Blender model of the OpenAirship "Concept A" airship.

Run with Blender in background mode:

    blender --background --python build_concept.py

Optional parameters in ``concept_params.json`` next to this script
(length, diameter, fin tip radius, gondola size, propeller diameters)
override the defaults below. Re-running regenerates everything.

Outputs, written next to this script (examples/OpenAirshipConceptA/):

    OpenAirshipConceptA.blend      editable model + render scene
    OpenAirshipConceptA.glb        glTF binary for web/real-time viewers
    OpenAirshipConceptA_CFD.stl    simplified surface for external-flow CFD
    model_manifest.json            dimensions, volume, net-lift table, limits
    renders/*.png                  seven preview renders (1600 x 900)

Scope: (A) conventional commercial airship per README.md / checklist.md
(T1.1 baseline: cruise 1-4 km, payload capability >= 500 kg, range
2,000 km, cruise 30-40 m/s; T1.3 hull fineness ratio target 4-6).
Helium is the baseline lift gas. Electric propulsion is shown as three
pusher pods. This is an artist's concept rendition of an unbuilt,
not-yet-mass-closed vehicle: dimensions are illustrative starting
points for Phase-1 sizing, NOT a certified or CFD-validated design.

Geometry approach follows examples/LZ127GrafZeppelin/build_lz127.py
(procedural bpy, lathe hull, lofted gondola, bevelled fin plates).

Author: AI agent (Muse Ember 1.1 Free, OpenCode), Blender 4.0.2.
"""

from __future__ import annotations

import json
import math
import os
from datetime import date
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Output paths and parameters
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
RENDER_DIR = HERE / "renders"
BLEND_PATH = HERE / "OpenAirshipConceptA.blend"
GLB_PATH = HERE / "OpenAirshipConceptA.glb"
STL_PATH = HERE / "OpenAirshipConceptA_CFD.stl"
MANIFEST_PATH = HERE / "model_manifest.json"
PARAMS_PATH = HERE / "concept_params.json"
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_DEFAULT_PARAMS = {
    "length_m": 72.0,
    "diameter_m": 14.4,
    "fin_tip_radius_m": 11.2,
    "gondola_length_m": 16.0,
    "gondola_width_m": 3.4,
    "main_propeller_diameter_m": 3.4,
    "aft_propeller_diameter_m": 2.7,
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
AFT_PROP_DIAMETER = float(PARAMS["aft_propeller_diameter_m"])

if not (3.0 <= LENGTH / DIAMETER <= 8.0):
    raise ValueError(f"fineness ratio {LENGTH / DIAMETER:.2f} outside "
                     "plausible 3-8 band; adjust concept_params.json")
if FIN_TIP_RADIUS <= RADIUS:
    raise ValueError("fin_tip_radius_m must exceed hull radius")

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def log(message: str) -> None:
    print(f"[ConceptA] {message}", flush=True)


def _srgb_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def srgb(hex_value: str) -> tuple[float, float, float, float]:
    """Convert a '#rrggbb' sRGB colour to a linear RGBA tuple for Blender."""
    hex_value = hex_value.lstrip("#")
    r, g, b = (int(hex_value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_srgb_to_linear(r), _srgb_to_linear(g),
            _srgb_to_linear(b), 1.0)


def x_from_station(s: float) -> float:
    """World X for a station measured in metres from the nose.

    Origin at hull centre, nose at +LENGTH/2, tail at -LENGTH/2,
    hull axis along X, +Z up.
    """
    return LENGTH * 0.5 - s


def u_from_station(s: float) -> float:
    return s / LENGTH


def hull_radius_at_u(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    return float(np.interp(u, _HULL_U, _HULL_R)) * RADIUS


def hull_radius_at_x(x: float) -> float:
    return hull_radius_at_u(u_from_station(LENGTH * 0.5 - x))


# Hull profile control points: (u from nose, r / RADIUS). Blunt nose,
# maximum diameter near 42% length, long tapered tail (modern blimp).
_HULL_CTRL = [
    (0.000, 0.000),
    (0.006, 0.095),
    (0.015, 0.185),
    (0.030, 0.295),
    (0.050, 0.410),
    (0.080, 0.535),
    (0.115, 0.650),
    (0.160, 0.755),
    (0.215, 0.845),
    (0.280, 0.918),
    (0.350, 0.970),
    (0.420, 1.000),
    (0.500, 0.997),
    (0.580, 0.978),
    (0.660, 0.945),
    (0.730, 0.900),
    (0.800, 0.835),
    (0.860, 0.748),
    (0.910, 0.635),
    (0.945, 0.520),
    (0.970, 0.390),
    (0.986, 0.230),
    (0.995, 0.110),
    (1.000, 0.000),
]


def _smooth_profile(points, samples: int = 1200):
    """Cubic Hermite through the non-uniform control points."""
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
        rr[mask] = (
            h00 * r[i]
            + h10 * du * m[i]
            + h01 * r[i + 1]
            + h11 * du * m[i + 1]
        )
    rr = np.clip(rr, 0.0, 1.002)
    return uu, rr


_HULL_U, _HULL_R = _smooth_profile(_HULL_CTRL)


def hull_volume_and_surface() -> tuple[float, float]:
    """First-order volume (m3) and wetted surface (m2) of the hull profile."""
    # x ascending = tail to nose; u descending is fine for np.trapz signs
    # if we integrate over u directly: dx = LENGTH * du.
    r = _HULL_R * RADIUS
    du = np.diff(_HULL_U)
    r_mid = 0.5 * (r[:-1] + r[1:])
    dx = LENGTH * du
    volume = float(np.sum(math.pi * r_mid**2 * np.abs(dx)))
    ds = np.sqrt(dx**2 + np.diff(r) ** 2)
    surface = float(np.sum(2.0 * math.pi * r_mid * ds))
    return volume, surface


def isa_density(alt_m: float) -> float:
    """ISA troposphere density (kg/m3), valid below ~11 km."""
    return 1.225 * (1.0 - 2.25577e-5 * alt_m) ** 4.255879


def net_lift_helium_kg(volume_m3: float, alt_m: float) -> float:
    """Net helium lift in kg at altitude (first-order estimate).

    Helium density scales with air density at the same temperature ratio:
    rho_He / rho_air = 0.169 / 1.225 at sea level.
    """
    rho_air = isa_density(alt_m)
    return (rho_air - rho_air * 0.169 / 1.225) * volume_m3


def new_collection(name: str, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def mesh_object(name: str, verts, faces, collection, material=None,
                smooth: bool = True):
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
        obj.data.auto_smooth_angle = math.radians(angle_deg)


def recalc_normals(obj) -> None:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def lathe_x(profile, segments: int, name: str, collection, material=None):
    """Surface of revolution about the X axis at y=z=0.

    profile: iterable of (x, radius) sorted by x. Radius 0 -> pole vertex.
    """
    prof = [(float(x), max(0.0, float(r))) for x, r in profile]
    verts = []
    rings = []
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


def add_cylinder_between(p1, p2, radius: float, name: str, collection,
                         material=None, segments: int = 12):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    length = d.length
    if length < 1e-6:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segments,
        radius1=radius, radius2=radius, depth=length,
    )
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
                  scale=(1.0, 1.0, 1.0), segments: int = 24,
                  rings: int = 12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm, u_segments=segments, v_segments=rings, radius=radius,
    )
    mat = Matrix.Translation(Vector(location)) @ Matrix.Diagonal(
        Vector((*scale, 1.0))
    )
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


def parent_keep_transform(obj, parent) -> None:
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()


def setup_scene_units():
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def hull_bottom_z(x: float, y: float = 0.0) -> float:
    u = u_from_station(LENGTH * 0.5 - x)
    r = hull_radius_at_u(u)
    return -math.sqrt(max(r * r - y * y, 1e-6))


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

MAT: dict[str, bpy.types.Material] = {}


def make_material(name, base_hex, metallic=0.0, roughness=0.5,
                  coat=0.0, coat_roughness=0.1, bump_strength=0.0,
                  bump_scale=1.0, bump_detail=4.0) -> bpy.types.Material:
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
    if bump_strength > 0.0:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = bump_scale
        tex.inputs["Detail"].default_value = bump_detail
        tex.inputs["Roughness"].default_value = 0.55
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.15
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mat.diffuse_color = srgb(base_hex)
    return mat


def build_materials() -> None:
    MAT["hull"] = make_material(
        "Hull_Laminate_WhiteGrey", "#d9dee3", metallic=0.18,
        roughness=0.38, coat=0.25, bump_strength=0.04, bump_scale=0.5,
    )
    MAT["fin"] = make_material(
        "Fin_Laminate", "#ccd2d8", metallic=0.18, roughness=0.42,
        coat=0.2, bump_strength=0.03, bump_scale=0.7,
    )
    MAT["accent"] = make_material(
        "Accent_Teal", "#0f6f78", metallic=0.25, roughness=0.42, coat=0.3,
    )
    MAT["seam"] = make_material(
        "Hull_Seam", "#9aa1a7", metallic=0.3, roughness=0.6,
    )
    MAT["gondola"] = make_material(
        "Gondola_White", "#dfe3e7", metallic=0.35, roughness=0.42, coat=0.2,
    )
    MAT["cargo_door"] = make_material(
        "CargoDoor_Grey", "#8d959c", metallic=0.6, roughness=0.45,
    )
    MAT["frame"] = make_material(
        "WindowFrame_Metal", "#aeb4ba", metallic=0.75, roughness=0.3,
    )
    MAT["glass"] = make_material(
        "Glass_Dark", "#132433", metallic=0.3, roughness=0.08,
        coat=1.0, coat_roughness=0.03,
    )
    MAT["pod"] = make_material(
        "PropulsionPod_White", "#dde1e5", metallic=0.5, roughness=0.35,
        coat=0.25,
    )
    MAT["pod_dark"] = make_material(
        "PropulsionPod_Dark", "#2c2f33", metallic=0.5, roughness=0.5,
    )
    MAT["prop"] = make_material(
        "Propeller_Carbon", "#222426", metallic=0.35, roughness=0.42,
    )
    MAT["solar"] = make_material(
        "SolarPanel_DarkBlue", "#182b42", metallic=0.65, roughness=0.28,
        coat=1.0, coat_roughness=0.08,
    )
    MAT["metal_dark"] = make_material(
        "Metal_Dark", "#5d6165", metallic=0.8, roughness=0.32,
    )
    MAT["tyre"] = make_material(
        "Tyre_Rubber", "#17181a", metallic=0.0, roughness=0.9,
    )
    MAT["text_dark"] = make_material(
        "Marking_DarkTeal", "#123f45", metallic=0.0, roughness=0.55,
    )


# ---------------------------------------------------------------------------
# Hull, seams, accent bands and end fittings
# ---------------------------------------------------------------------------


def build_hull(col_hull):
    n = 180
    profile = [
        (x_from_station(u * LENGTH), hull_radius_at_u(u))
        for u in np.linspace(0.0, 1.0, n + 1)
    ]
    hull = lathe_x(profile, 96, "Hull_Envelope", col_hull, MAT["hull"])
    set_smooth(hull)
    log(f"hull: {len(hull.data.vertices)} verts, "
        f"{len(hull.data.polygons)} faces")
    return [hull]


def build_hull_seams(col_hull):
    segments = 96
    verts, faces = [], []
    ring_count = 16
    for k in range(ring_count):
        u = 0.06 + k * (0.88 / (ring_count - 1))
        x = x_from_station(u * LENGTH)
        r = hull_radius_at_u(u) + 0.015
        base = len(verts)
        for xoff in (-0.035, 0.035):
            for i in range(segments):
                a = 2.0 * math.pi * i / segments
                verts.append((x + xoff, r * math.sin(a), r * math.cos(a)))
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((base + i, base + segments + i,
                          base + segments + j, base + j))
    return [mesh_object("Hull_FrameSeams", verts, faces, col_hull,
                        material=MAT["seam"], smooth=True)]


def _band(name, u0, u1, material, col, offset=0.02):
    profile = []
    for u in np.linspace(u0, u1, 10):
        profile.append((x_from_station(u * LENGTH),
                        hull_radius_at_u(float(u)) + offset))
    # lathe_x wants x-sorted profile; reverse to ascending x.
    profile.sort(key=lambda p: p[0])
    obj = lathe_x(profile, 96, name, col, material)
    set_smooth(obj)
    return obj


def build_accent_bands(col_hull):
    return [
        _band("AccentBand_Teal", 0.165, 0.190, MAT["accent"], col_hull),
        _band("AccentBand_Dark", 0.196, 0.203, MAT["text_dark"], col_hull),
    ]


def build_end_fittings(col_hull):
    objs = []
    nose_profile = [
        (LENGTH * 0.5 + 0.05, 0.0),
        (LENGTH * 0.5 + 0.08, 0.30),
        (LENGTH * 0.5 + 0.38, 0.34),
        (LENGTH * 0.5 + 0.72, 0.16),
        (LENGTH * 0.5 + 0.95, 0.05),
        (LENGTH * 0.5 + 1.00, 0.0),
    ]
    nose_profile = sorted(nose_profile, key=lambda p: p[0])
    objs.append(lathe_x(nose_profile, 24, "Nose_MooringCap", col_hull,
                        MAT["metal_dark"]))
    objs.append(add_uv_sphere(
        (LENGTH * 0.5 + 0.98, 0.0, 0.0), 0.09, "Nose_Tip", col_hull,
        MAT["metal_dark"], segments=16, rings=8,
    ))
    tail_profile = [
        (-LENGTH * 0.5 + 0.25, 0.0),
        (-LENGTH * 0.5 + 0.25, 0.16),
        (-LENGTH * 0.5 + 0.02, 0.10),
        (-LENGTH * 0.5 - 0.04, 0.03),
        (-LENGTH * 0.5 - 0.05, 0.0),
    ]
    tail_profile = sorted(tail_profile, key=lambda p: p[0])
    objs.append(lathe_x(tail_profile, 20, "Tail_Cap", col_hull,
                        MAT["metal_dark"]))
    for obj in objs:
        set_smooth(obj)
    return objs


# ---------------------------------------------------------------------------
# Tail fins: X-configuration (45 deg), fixed part + teal control surface
# ---------------------------------------------------------------------------

FIN_LE_ROOT_U = 0.700
FIN_LE_TIP_U = 0.800
FIN_TIP_END_U = 0.940
FIN_TE_ROOT_U = 0.955
FIN_HINGE_U = 0.890
FIN_ROOT_INSET = 0.18


def _root_radius_at_u(u: float) -> float:
    return max(0.0, hull_radius_at_u(u) - FIN_ROOT_INSET)


def _fin_outline(part: str):
    r0 = _root_radius_at_u(FIN_LE_ROOT_U)
    points = []
    if part == "fixed":
        n_le = 26
        for i in range(n_le):
            t = i / (n_le - 1)
            s = FIN_LE_ROOT_U + (FIN_LE_TIP_U - FIN_LE_ROOT_U) * t ** 1.15
            r = r0 + (FIN_TIP_RADIUS - r0) * t ** 0.92
            points.append((s, r))
        points.append((FIN_LE_TIP_U + 0.006, FIN_TIP_RADIUS * 0.998))
        points.append((FIN_LE_TIP_U + 0.014, FIN_TIP_RADIUS))
        points.append((FIN_HINGE_U, FIN_TIP_RADIUS))
        r_h = _root_radius_at_u(FIN_HINGE_U)
        for i in range(1, 5):
            t = i / 4
            points.append((FIN_HINGE_U,
                           FIN_TIP_RADIUS + (r_h - FIN_TIP_RADIUS) * t))
        n_root = 34
        for i in range(1, n_root):
            t = i / n_root
            s = FIN_HINGE_U + (FIN_LE_ROOT_U - FIN_HINGE_U) * t
            points.append((s, hull_radius_at_u(s) - FIN_ROOT_INSET))
    else:
        h = FIN_HINGE_U
        r_h = _root_radius_at_u(h)
        for i in range(0, 5):
            t = i / 4
            points.append((h, r_h + (FIN_TIP_RADIUS * 0.985 - r_h) * t))
        points.append((h + 0.001, FIN_TIP_RADIUS * 0.997))
        points.append((h + 0.006, FIN_TIP_RADIUS))
        points.append((FIN_TIP_END_U - 0.004, FIN_TIP_RADIUS * 0.998))
        points.append((FIN_TIP_END_U, FIN_TIP_RADIUS * 0.970))
        n_te = 12
        r_te = _root_radius_at_u(FIN_TE_ROOT_U)
        for i in range(1, n_te + 1):
            t = i / n_te
            s = FIN_TIP_END_U + (FIN_TE_ROOT_U - FIN_TIP_END_U) * t ** 1.10
            r = FIN_TIP_RADIUS * 0.965 + (r_te - FIN_TIP_RADIUS * 0.965) * t ** 0.9
            points.append((s, r))
        for i in range(1, 10):
            t = i / 10
            s = FIN_TE_ROOT_U + (h - FIN_TE_ROOT_U) * t
            points.append((s, hull_radius_at_u(s) - FIN_ROOT_INSET))

    clean = [points[0]]
    for p in points[1:]:
        if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    if abs(clean[0][0] - clean[-1][0]) < 1e-6 and \
            abs(clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    return clean


def _make_fin_plate(name, outline, thickness, material, collection):
    verts = [(x_from_station(s * LENGTH), 0.0, r) for s, r in outline]
    bm = bmesh.new()
    bmverts = [bm.verts.new(v) for v in verts]
    edges = []
    for i in range(len(bmverts)):
        edges.append(bm.edges.new((bmverts[i], bmverts[(i + 1) % len(bmverts)])))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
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


def build_fins(col_fins):
    fixed = _make_fin_plate("Fin_Fixed_Base", _fin_outline("fixed"), 0.45,
                            MAT["fin"], col_fins)
    control = _make_fin_plate("Fin_Control_Base", _fin_outline("rudder"),
                              0.30, MAT["accent"], col_fins)
    objects = []
    # X-configuration: fins at 45, 135, 225, 315 degrees in the YZ plane.
    for label, deg in (("NE45", 45.0), ("SE135", 135.0),
                       ("SW225", 225.0), ("NW315", 315.0)):
        rot = math.radians(deg)
        for base, suffix in ((fixed, "Fixed"), (control, "Control")):
            copy = base.copy()
            copy.data = base.data.copy()
            copy.name = f"Fin_{label}_{suffix}"
            copy.rotation_euler = (rot, 0.0, 0.0)
            col_fins.objects.link(copy)
            objects.append(copy)
    for base in (fixed, control):
        bpy.data.objects.remove(base, do_unlink=True)
    log(f"fins (X-config): {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Dorsal solar panels (concept feature, not sized)
# ---------------------------------------------------------------------------


def add_rounded_box(name, size, location, collection, material,
                    bevel=0.3, segments=3, rot_y=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    mat = (Matrix.Translation(Vector(location))
           @ Matrix.Rotation(rot_y, 4, "Y"))
    bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    recalc_normals(obj)

    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = bevel
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30.0)
    mod.use_clamp_overlap = True
    apply_modifier(obj, mod)
    set_smooth(obj, angle_deg=40.0)
    return obj


def build_solar_panels(col_solar):
    objects = []
    panel_len, gap, width, thick = 3.4, 0.45, 2.0, 0.07
    s = 0.30 * LENGTH
    s_end = 0.64 * LENGTH
    idx = 0
    while s + panel_len <= s_end:
        s_mid = s + panel_len / 2.0
        x_mid = x_from_station(s_mid)
        r_mid = hull_radius_at_x(x_mid)
        ds = 0.6
        dr_dx = (hull_radius_at_x(x_mid + ds)
                 - hull_radius_at_x(x_mid - ds)) / (2.0 * ds)
        rot_y = -math.atan(dr_dx)
        # Light metal frame slightly larger than the panel, so each unit
        # reads as a framed PV module rather than a dark skylight slab.
        objects.append(add_rounded_box(
            f"SolarPanelFrame_{idx:02d}",
            (panel_len + 0.18, width + 0.18, 0.05),
            (x_mid, 0.0, r_mid + 0.010), col_solar, MAT["cargo_door"],
            bevel=0.03, segments=2, rot_y=rot_y,
        ))
        objects.append(add_rounded_box(
            f"SolarPanel_{idx:02d}", (panel_len, width, thick),
            (x_mid, 0.0, r_mid + 0.055), col_solar, MAT["solar"],
            bevel=0.03, segments=2, rot_y=rot_y,
        ))
        s += panel_len + gap
        idx += 1
    log(f"solar panels: {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Gondola / cargo body with cockpit glazing, window band, cargo door,
# keel beam, support struts and landing wheels
# ---------------------------------------------------------------------------

GONDOLA_S0 = 0.30 * LENGTH  # station of gondola front, metres from nose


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


def loft_sections(sections, name, collection, material=None,
                  cap_start=False, cap_end=False):
    m = len(sections[0])
    verts = []
    for ring in sections:
        if len(ring) != m:
            raise ValueError("all loft rings must have the same length")
        verts.extend(ring)

    faces = []
    for k in range(len(sections) - 1):
        a, b = k * m, (k + 1) * m
        for i in range(m):
            j = (i + 1) % m
            faces.append((a + i, a + j, b + j, b + i))

    if cap_start:
        c = len(verts)
        verts.append(tuple(
            sum(p[d] for p in sections[0]) / m for d in range(3)
        ))
        for i in range(m):
            faces.append((c, i, (i + 1) % m))
    if cap_end:
        c = len(verts)
        base = (len(sections) - 1) * m
        verts.append(tuple(
            sum(p[d] for p in sections[-1]) / m for d in range(3)
        ))
        for i in range(m):
            faces.append((c, base + (i + 1) % m, base + i))

    obj = mesh_object(name, verts, faces, collection, material=material)
    recalc_normals(obj)
    return obj


def _gondola_section(t: float):
    """Return (x, half_width, half_height, z_centre) at gondola fraction t."""
    station = GONDOLA_S0 + t * GONDOLA_LENGTH
    x = x_from_station(station)
    # Short end tapers: blunt gondola nose/tail faces rather than a
    # long pointed wedge.
    q = smoothstep(0.0, 0.035, t) * smoothstep(0.0, 0.035, 1.0 - t)
    q = max(q, 0.03)
    a = 0.5 * GONDOLA_WIDTH * q
    b = 1.35 * q
    zc = hull_bottom_z(x) - 0.82 * b
    return x, a, b, zc


def build_gondola(col_gondola):
    n, seg = 73, 40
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
            cz = min(cz, hull_bottom_z(x, cy) - 0.03)
            ring.append((x, cy, cz))
        rings.append(ring)
    body = loft_sections(rings, "Gondola_Body", col_gondola,
                         MAT["gondola"], cap_start=True, cap_end=True)
    set_smooth(body)
    objects = [body]

    # Cockpit glazing: ellipsoid whose front tip is flush with the
    # blunt gondola nose, breaking out only over the front cone as a
    # dark tinted cap (windshield) seen from front/quarter views.
    x_f, a_f, b_f, zc_f = _gondola_section(0.07)
    objects.append(add_uv_sphere(
        (x_f - 0.35, 0.0, zc_f + 0.48), 1.0, "Gondola_CockpitGlazing",
        col_gondola, MAT["glass"], scale=(1.50, a_f * 0.89, 0.74),
        segments=32, rings=16,
    ))

    # Individual cabin window panes over the forward section only
    # (t 0.13-0.50); the aft section is the cargo bay with blank sides
    # and a cargo door. Separate panes with body-colour gaps between
    # them read as windows, unlike a continuous dark band.
    pane_boxes = []
    t = 0.13
    while t <= 0.50:
        x, a, b, zc = _gondola_section(t)
        for side in (-1.0, 1.0):
            pane_boxes.append(((1.05, 0.10, 0.66),
                               (x, side * (a + 0.01), zc + 0.18)))
        t += 1.55 / GONDOLA_LENGTH
    # One mesh object for all panes, with the glass material.
    bm = bmesh.new()
    for size, loc in pane_boxes:
        created = bmesh.ops.create_cube(bm, size=1.0)
        verts = created["verts"]
        bmesh.ops.scale(bm, vec=Vector(size), verts=verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=verts)
    pane_mesh = bpy.data.meshes.new("Gondola_WindowPanes")
    bm.to_mesh(pane_mesh)
    bm.free()
    pane_mesh.materials.append(MAT["glass"])
    panes_obj = bpy.data.objects.new("Gondola_WindowPanes", pane_mesh)
    col_gondola.objects.link(panes_obj)
    recalc_normals(panes_obj)
    bevel = panes_obj.modifiers.new("Bevel", "BEVEL")
    bevel.width = 0.04
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(30.0)
    bevel.use_clamp_overlap = True
    apply_modifier(panes_obj, bevel)
    objects.append(panes_obj)

    # Cargo door on the starboard (+Y) side of the aft bay.
    x_d, a_d, b_d, zc_d = _gondola_section(0.72)
    objects.append(add_rounded_box(
        "Gondola_CargoDoor", (4.6, 0.08, 1.75), (x_d, a_d + 0.02, zc_d),
        col_gondola, MAT["cargo_door"], bevel=0.06, segments=2,
    ))
    objects.append(add_boxes(
        "Gondola_CargoDoorHandle",
        [((0.55, 0.10, 0.14), (x_d - 1.9, a_d + 0.07, zc_d))],
        col_gondola, MAT["metal_dark"],
    ))

    # Teal keel beam under the gondola.
    x_k, a_k, b_k, zc_k = _gondola_section(0.50)
    objects.append(add_rounded_box(
        "Gondola_KeelBeam", (GONDOLA_LENGTH * 0.70, 0.55, 0.30),
        (x_k, 0.0, zc_k - b_k - 0.10), col_gondola, MAT["accent"],
        bevel=0.12, segments=3,
    ))

    # Support struts from gondola roof into the hull.
    counter = 0
    for t in (0.15, 0.50, 0.85):
        x, a, b, zc = _gondola_section(t)
        for side in (-1.0, 1.0):
            p_gond = (x, side * a * 0.65, zc + b * 0.72)
            p_hull = (x, side * a * 0.65,
                      hull_bottom_z(x, side * a * 0.65) + 0.05)
            strut = add_cylinder_between(
                p_gond, p_hull, 0.07, f"GondolaStrut_{counter}",
                col_gondola, MAT["metal_dark"], segments=10,
            )
            if strut is not None:
                objects.append(strut)
            counter += 1

    # Landing wheels: two axles (fwd/aft), wheel each side.
    wheel_objs = []
    wi = 0
    for t in (0.18, 0.82):
        x, a, b, zc = _gondola_section(t)
        bottom_z = zc - b
        for side in (-1.0, 1.0):
            wy = side * (a + 0.30)
            wz = bottom_z - 0.55
            strut = add_cylinder_between(
                (x, side * a * 0.72, bottom_z + 0.28), (x, wy, wz),
                0.11, f"LandingStrut_{wi}", col_gondola,
                MAT["metal_dark"], segments=10,
            )
            wheel = add_cylinder_between(
                (x, wy - 0.16, wz), (x, wy + 0.16, wz), 0.38,
                f"LandingWheel_{wi}", col_gondola, MAT["tyre"],
                segments=20,
            )
            hub = add_cylinder_between(
                (x, wy - 0.19, wz), (x, wy + 0.19, wz), 0.18,
                f"LandingHub_{wi}", col_gondola, MAT["metal_dark"],
                segments=16,
            )
            wheel_objs.extend(o for o in (strut, wheel, hub) if o)
            wi += 1
    objects.extend(wheel_objs)

    log(f"gondola: body {len(body.data.vertices)} verts, "
        f"{len(objects)} objects total")
    return objects


# ---------------------------------------------------------------------------
# Propulsion: three electric pusher pods (port, starboard, aft centreline)
# ---------------------------------------------------------------------------


def build_propeller(name, hub, radius_m, spin_deg, collection):
    """Three-bladed pusher propeller in the YZ plane at hub."""
    bm = bmesh.new()
    for k in range(3):
        created = bmesh.ops.create_uvsphere(
            bm, u_segments=16, v_segments=10, radius=1.0,
        )
        verts = created["verts"]
        bmesh.ops.scale(bm, vec=Vector((0.055, radius_m * 0.11,
                                        radius_m * 0.47)), verts=verts)
        bmesh.ops.translate(bm, vec=Vector((0.0, 0.0, radius_m * 0.53)),
                            verts=verts)
        ang = math.radians(spin_deg + 120.0 * k)
        mat = (Matrix.Translation(Vector(hub))
               @ Matrix.Rotation(ang, 4, "X"))
        bmesh.ops.transform(bm, matrix=mat, verts=verts)
    # Spinner cone.
    created = bmesh.ops.create_uvsphere(
        bm, u_segments=16, v_segments=10, radius=1.0,
    )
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


def _build_pod(idx, label, station_u, y, z, nac_scale, prop_radius_m,
               spin_deg, col_pods):
    objects = []
    x = x_from_station(station_u * LENGTH)
    r_h = hull_radius_at_u(station_u)

    nacelle = add_uv_sphere(
        (x, y, z), 1.0, f"Pod_{idx}_{label}_Nacelle", col_pods, MAT["pod"],
        scale=nac_scale, segments=32, rings=16,
    )
    objects.append(nacelle)

    # Dark intake disc at the nose of the nacelle.
    objects.append(add_cylinder_between(
        (x + nac_scale[0] - 0.25, y, z), (x + nac_scale[0] + 0.03, y, z),
        nac_scale[1] * 0.58, f"Pod_{idx}_{label}_Intake", col_pods,
        MAT["pod_dark"], segments=20,
    ))
    # Teal nose tip accent.
    objects.append(add_uv_sphere(
        (x + nac_scale[0] - 0.55, y, z), 1.0, f"Pod_{idx}_{label}_NoseTip",
        col_pods, MAT["accent"], scale=(0.55, nac_scale[1] * 0.72,
                                        nac_scale[2] * 0.72),
        segments=24, rings=12,
    ))

    # Pylon struts: two per pod, from the hull surface to the nacelle.
    yz_len = math.hypot(y, z)
    if yz_len > 1e-6:
        ay, az = y / yz_len, z / yz_len
    else:
        ay, az = 0.0, -1.0
    for j, dx in enumerate((-1.2, 1.2)):
        p_hull = (x + dx, (r_h - 0.12) * ay, (r_h - 0.12) * az)
        p_pod = (x + dx, y - ay * 0.25, z - az * 0.25)
        strut = add_cylinder_between(
            p_pod, p_hull, 0.16, f"Pod_{idx}_{label}_Strut{j}", col_pods,
            MAT["pod_dark"], segments=12,
        )
        if strut is not None:
            objects.append(strut)

    hub = (x - nac_scale[0] - 0.30, y, z)
    objects.append(build_propeller(
        f"Propeller_{idx}_{label}", hub, prop_radius_m, spin_deg, col_pods,
    ))
    objects.append(add_cylinder_between(
        (x - nac_scale[0] + 0.2, y, z), (hub[0] + 0.1, y, z), 0.15,
        f"Pod_{idx}_{label}_Shaft", col_pods, MAT["pod_dark"], segments=12,
    ))
    return objects, nacelle


def build_propulsion(col_pods):
    all_objects = []
    nacelles = []

    u_main = 0.545
    r_main = hull_radius_at_u(u_main)
    for idx, (label, side, spin) in enumerate(
            (("Port", -1.0, 15.0), ("Starboard", 1.0, 55.0))):
        y = side * (r_main * 0.98 + 1.70)
        objs, nac = _build_pod(
            idx, label, u_main, y, -2.0, (2.6, 0.60, 0.60),
            MAIN_PROP_DIAMETER / 2.0, spin, col_pods,
        )
        all_objects.extend(objs)
        nacelles.append(nac)

    # Aft centreline pod below the tail, clear of the X fins.
    u_aft = 0.74
    r_aft = hull_radius_at_u(u_aft)
    objs, nac = _build_pod(
        2, "AftCentre", u_aft, 0.0, -(r_aft + 1.55), (2.1, 0.52, 0.52),
        AFT_PROP_DIAMETER / 2.0, 35.0, col_pods,
    )
    all_objects.extend(objs)
    nacelles.append(nac)

    log(f"propulsion pods: {len(all_objects)} objects (3 pods)")
    return all_objects, nacelles


# ---------------------------------------------------------------------------
# Markings (hull lettering, both sides)
# ---------------------------------------------------------------------------


def _font():
    try:
        return bpy.data.fonts.load(FONT_PATH)
    except Exception as exc:  # pragma: no cover - fallback only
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


def build_markings(col_mark):
    specs = [
        ("OPEN AIRSHIP", 3.0, 0.36, 2.0, "Name"),
        # Aft of the main pods (u=0.545) so lettering is not crossed by
        # a propeller in side view.
        ("OA-01 CONCEPT A", 1.15, 0.655, -2.4, "Model"),
    ]
    objects = []
    for body, size, station_frac, z_centre, tag in specs:
        flat = _flat_text(body, size, f"Marking_{tag}_Base", col_mark,
                          MAT["text_dark"])
        x_centre = x_from_station(station_frac * LENGTH)
        for side, suffix in ((-1, ""), (1, "_Mirror")):
            objects.append(_side_text(
                flat, f"Marking_{tag}{suffix}", col_mark,
                x_centre, z_centre, side,
            ))
        bpy.data.objects.remove(flat, do_unlink=True)
    log(f"markings: {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Scene: world, lights, cameras
# ---------------------------------------------------------------------------


def build_world():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("ConceptA_StudioSky")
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
    elements[0].color = (0.70, 0.78, 0.86, 1.0)
    elements[1].position = 1.0
    elements[1].color = (0.07, 0.17, 0.36, 1.0)
    mid = elements.new(0.55)
    mid.color = (0.30, 0.47, 0.67, 1.0)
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
                  (math.radians(48.0), 0.0, math.radians(135.0)), 3.4,
                  angle_deg=0.8)
    fill = add_sun("Sun_Fill",
                   (math.radians(62.0), 0.0, math.radians(-40.0)), 0.8,
                   colour=(0.82, 0.88, 1.0))
    rim = add_sun("Sun_Rim",
                  (math.radians(72.0), 0.0, math.radians(-90.0)), 1.2)
    return [key, fill, rim]


def add_camera(name, location, target, lens=50.0, ortho=None):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_start = 0.5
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
    # Gondola centre for the close-up at t=0.5.
    gx, ga, gb, gzc = _gondola_section(0.5)
    cameras = {
        "hero": add_camera("Cam_Hero", (78.0, 70.0, 28.0),
                           (0.0, 0.0, 0.0), lens=45.0),
        "side": add_camera("Cam_Side", (0.0, 180.0, 4.0),
                           (0.0, 0.0, 0.0), ortho=86.0),
        "front": add_camera("Cam_Front", (180.0, 0.0, 0.0),
                            (0.0, 0.0, 0.0), ortho=34.0),
        "top": add_camera("Cam_Top", (0.0, 0.0, 170.0),
                          (0.0, 0.0, 0.0), ortho=92.0),
        "gondola": add_camera("Cam_Gondola", (gx + 26.0, 30.0, gzc + 7.0),
                              (gx, 0.0, gzc), lens=55.0),
        "tail": add_camera("Cam_Tail", (-68.0, 52.0, 22.0),
                           (-26.0, 0.0, 0.0), lens=55.0),
        "rear": add_camera("Cam_Rear", (-82.0, 58.0, 25.0),
                           (-4.0, 0.0, 0.0), lens=50.0),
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
    scene.eevee.taa_render_samples = 48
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
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_apply=True,
        export_cameras=False,
        export_lights=False,
        export_yup=True,
    )
    log(f"wrote {path.name}")


def export_stl(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_mesh.stl(
        filepath=str(path),
        use_selection=True,
        use_mesh_modifiers=True,
    )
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
            tuple(round(float(v), 3) for v in maxs),
            tuple(round(float(v), 3) for v in size))


def write_manifest(model_objects, cfd_objects):
    triangles = 0
    vertices = 0
    for obj in model_objects:
        if obj.type != "MESH":
            continue
        mesh = obj.data
        triangles += sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
        vertices += len(mesh.vertices)

    volume, surface = hull_volume_and_surface()
    lift_table = {
        f"{h}_m": round(net_lift_helium_kg(volume, h), 1)
        for h in (0, 1000, 2000, 3000, 4000)
    }
    bbox_min, bbox_max, bbox_size = world_bbox(model_objects)

    payload = {
        "name": "OpenAirship Concept A (OA-01)",
        "type": "Conceptual conventional commercial airship (Scope A)",
        "model_type": "procedural Blender artist's rendition",
        "generated": date.today().isoformat(),
        "blender_version": bpy.app.version_string,
        "author": {
            "role": "AI agent",
            "model": "Muse Ember 1.1 Free",
            "provider": "opencode",
            "note": "Geometry generated procedurally with a bpy script "
                    "from concept_params.json. Artist's rendition of an "
                    "unbuilt concept; not a certified engineering, mass, "
                    "or CFD model.",
        },
        "units": "metres",
        "coordinate_system": {
            "origin": "hull centre",
            "x": "longitudinal, +X = nose, -X = tail",
            "y": "lateral, +Y = starboard",
            "z": "vertical, +Z = up",
        },
        "scope": {
            "definition": "Scope (A) per README.md / checklist.md T1.1: "
                          "conventional commercial airship, cruise "
                          "1-4 km, payload capability >= 500 kg, range "
                          "2,000 km, cruise speed 30-40 m/s. Scope (B) "
                          "stratospheric demonstrator is a different "
                          "vehicle and is not shown.",
            "lift_gas": "helium (baseline)",
            "status": "concept phase; no vehicle built; nothing "
                      "certified; dimensions illustrative and NOT "
                      "mass-closed",
        },
        "parameters": {k: PARAMS[k] for k in _DEFAULT_PARAMS},
        "dimensions": {
            "length_m": LENGTH,
            "diameter_m": DIAMETER,
            "fineness_ratio_L_over_D": round(LENGTH / DIAMETER, 3),
            "bbox_min_m": list(bbox_min),
            "bbox_max_m": list(bbox_max),
            "bbox_size_m": list(bbox_size),
            "gondola_length_m": GONDOLA_LENGTH,
            "gondola_width_m": GONDOLA_WIDTH,
            "fin_configuration": "X (45 deg cruciform), fixed + teal "
                                 "control surfaces",
            "propulsion": "3 electric pusher pods (port, starboard, "
                          "aft centreline), sizes illustrative",
        },
        "first_order_estimates": {
            "hull_volume_m3": round(volume, 1),
            "hull_surface_m2": round(surface, 1),
            "net_helium_lift_kg_by_altitude_ISA": lift_table,
            "note": "Volume/surface integrated from the hull profile; "
                    "lift from airship-equation.md relations with ISA "
                    "densities. Structure+systems mass budget (Phase 1) "
                    "is still open, so payload capability cannot be "
                    "closed from this model.",
        },
        "statistics": {
            "objects": len(model_objects),
            "mesh_vertices": vertices,
            "triangles": triangles,
        },
        "files": {
            "blend": BLEND_PATH.name,
            "glb": GLB_PATH.name,
            "cfd_stl": STL_PATH.name,
            "renders": [f"renders/{name}.png" for name, _, _, _ in VIEWS],
        },
        "cfd_export": {
            "file": STL_PATH.name,
            "objects": len(cfd_objects),
            "note": "Separate overlapping shells (hull, fins, gondola "
                    "body, pod nacelles); no boolean union. Intended "
                    "for external-flow CFD after repair/union in a "
                    "meshing tool.",
        },
        "limitations": [
            "Artist's rendition of an unbuilt concept vehicle; "
            "dimensions are Phase-1 starting points, not a closed "
            "design (checklist.md T1.1-T1.3 still open).",
            "Not mass-closed: no structure/systems mass budget, so the "
            ">= 500 kg payload capability of Scope (A) is a target, "
            "not a demonstrated result of this model.",
            "Internal structure, ballonets, gas cells, cabling and "
            "cargo handling equipment are not modelled.",
            "Solar panels and electric pods are concept features drawn "
            "at illustrative size; neither is sized for the 2,000 km / "
            "20 h mission.",
            "Colours, markings and details are design intent only. "
            "Not a certified engineering or aerodynamic dataset; the "
            "game's reduced-order model is likewise not CFD.",
        ],
    }
    MANIFEST_PATH.write_text(json.dumps(payload, indent=2) + "\n",
                             encoding="utf-8")
    log(f"wrote {MANIFEST_PATH.name}")
    log(f"hull volume {volume:.1f} m3, surface {surface:.1f} m2, "
        f"fineness {LENGTH / DIAMETER:.2f}")
    log(f"bbox size {bbox_size}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_scene_units()
    build_materials()

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"

    root = bpy.data.objects.new("ConceptA_Root", None)
    root.empty_display_size = 8.0
    scene.collection.objects.link(root)

    col_hull = new_collection("Hull")
    col_fins = new_collection("TailFins")
    col_gondola = new_collection("Gondola")
    col_pods = new_collection("Propulsion")
    col_solar = new_collection("SolarPanels")
    col_mark = new_collection("Markings")

    log("building hull")
    hull = build_hull(col_hull)
    seams = build_hull_seams(col_hull)
    bands = build_accent_bands(col_hull)
    ends = build_end_fittings(col_hull)

    log("building X tail fins")
    fins = build_fins(col_fins)

    log("building gondola")
    gondola = build_gondola(col_gondola)

    log("building propulsion pods")
    pods, nacelles = build_propulsion(col_pods)

    log("building dorsal solar panels")
    solar = build_solar_panels(col_solar)

    log("building markings")
    marks = build_markings(col_mark)

    model_objects = hull + seams + bands + ends + fins + gondola + pods \
        + solar + marks
    for obj in model_objects:
        parent_keep_transform(obj, root)

    build_world()
    build_lights()
    cameras = build_cameras()

    render_views(cameras)

    export_glb(GLB_PATH)
    cfd_objects = hull[:1] + ends + fins + gondola[:1] + nacelles
    export_stl(cfd_objects, STL_PATH)
    write_manifest(model_objects, cfd_objects)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    log(f"wrote {BLEND_PATH.name}")
    log("done")


if __name__ == "__main__":
    main()
