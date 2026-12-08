#!/usr/bin/env python3
"""
Build a procedural Blender model of the LZ 127 "Graf Zeppelin".

Run with Blender in background mode:

    blender --background --python build_lz127.py

The script writes the following into the directory that contains it
(examples/LZ127GrafZeppelin/):

    LZ127_GrafZeppelin.blend      editable model + render scene
    LZ127_GrafZeppelin.glb        glTF binary for web/real-time viewers
    LZ127_GrafZeppelin_CFD.stl    simplified surface for external-flow CFD
    model_manifest.json           machine readable summary
    renders/*.png                 preview renders

All geometry is generated from code; no external meshes or textures are used.
Dimensions follow the historical LZ 127 data in lz127_graf_zeppelin.json
(length 236.6 m, diameter 30.5 m, height 33.5 m, 5 x Maybach VL II engines,
3.4 m two-bladed pusher propellers, 30 m x 6 m passenger gondola).

Author: AI agent (DeepSeek V4.1 Flash Free), generated with Blender 4.0.2.
This is an artistic reconstruction, not a certified engineering model.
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
from mathutils.geometry import tessellate_polygon

# ---------------------------------------------------------------------------
# Output paths
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
RENDER_DIR = HERE / "renders"
BLEND_PATH = HERE / "LZ127_GrafZeppelin.blend"
GLB_PATH = HERE / "LZ127_GrafZeppelin.glb"
STL_PATH = HERE / "LZ127_GrafZeppelin_CFD.stl"
MANIFEST_PATH = HERE / "model_manifest.json"
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ---------------------------------------------------------------------------
# Historical dimensions (metres)
# ---------------------------------------------------------------------------
LENGTH = 236.6          # overall hull length
RADIUS = 15.25          # maximum hull radius (30.5 m diameter)
FIN_TIP_RADIUS = 16.75  # fin tip radius -> 33.5 m overall height
GONDOLA_LENGTH = 30.0
GONDOLA_WIDTH = 6.0
PROP_DIAMETER = 3.4
PROP_RADIUS = PROP_DIAMETER / 2.0

# Engine car stations, as fraction of hull length from the nose.
# Two port + two starboard cars in two pairs, plus one centreline car aft.
ENGINE_STATIONS_SIDE = (0.380, 0.510)
ENGINE_STATION_CENTRE = 0.700

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def log(message: str) -> None:
    print(f"[LZ127] {message}", flush=True)


def _srgb_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def srgb(hex_value: str) -> tuple[float, float, float, float]:
    """Convert a '#rrggbb' sRGB colour to a linear RGBA tuple for Blender."""
    hex_value = hex_value.lstrip("#")
    r, g, b = (int(hex_value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b), 1.0)


def x_from_station(s: float) -> float:
    """World X for a station measured in metres from the nose.

    The model is centred on the origin, nose at +LENGTH/2 and tail at
    -LENGTH/2, with the hull axis along world X and +Z up.
    """
    return LENGTH * 0.5 - s


def u_from_station(s: float) -> float:
    return s / LENGTH


def hull_radius_at_u(u: float) -> float:
    """Hull radius (metres) as a smooth function of normalised length u."""
    u = min(max(u, 0.0), 1.0)
    return float(np.interp(u, _HULL_U, _HULL_R)) * RADIUS


# Hull profile control points: (u from nose, r / RADIUS).  The nose is
# comparatively blunt and the tail is long and slender, as on the LZ 127.
_HULL_CTRL = [
    (0.000, 0.000),
    (0.006, 0.095),
    (0.015, 0.180),
    (0.030, 0.290),
    (0.050, 0.405),
    (0.080, 0.530),
    (0.115, 0.645),
    (0.160, 0.750),
    (0.215, 0.840),
    (0.280, 0.915),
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
    """Catmull-Rom style cubic Hermite through the non-uniform control points."""
    p = np.asarray(points, dtype=float)
    u, r = p[:, 0], p[:, 1]
    # Tangents by central differences, one-sided at the ends.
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
    """Make face normals point consistently outwards on a closed mesh."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def lathe_x(profile, segments: int, name: str, collection, material=None):
    """Surface of revolution about the X axis.

    profile: iterable of (x, radius) sorted by x. Radius may be 0 at the ends;
    such points become pole vertices.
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


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

MAT: dict[str, bpy.types.Material] = {}


def make_material(name, base_hex, metallic=0.0, roughness=0.5,
                  coat=0.0, coat_roughness=0.1, emission_hex=None,
                  emission_strength=0.0, bump_strength=0.0,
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
    if emission_hex is not None:
        bsdf.inputs["Emission Color"].default_value = srgb(emission_hex)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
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
    mat.diffuse_color = srgb(base_hex)  # viewport fallback colour
    return mat


def build_materials() -> None:
    MAT["hull"] = make_material(
        "Hull_DopedCotton_Silver", "#b7bbc2", metallic=0.35,
        roughness=0.44, coat=0.12, bump_strength=0.05, bump_scale=0.6,
    )
    MAT["fin"] = make_material(
        "Fin_DopedCotton_Silver", "#c2c5ca", metallic=0.32,
        roughness=0.48, bump_strength=0.03, bump_scale=0.8,
    )
    MAT["seam"] = make_material(
        "Hull_Seam", "#6f7176", metallic=0.25, roughness=0.62,
    )
    MAT["gondola"] = make_material(
        "Gondola_PaintedMetal", "#c0c2c6", metallic=0.45, roughness=0.48,
        bump_strength=0.02, bump_scale=1.0,
    )
    MAT["frame"] = make_material(
        "Gondola_WindowFrame", "#aeb1b6", metallic=0.75, roughness=0.30,
    )
    MAT["glass"] = make_material(
        "Gondola_WindowGlass", "#1b2a3a", metallic=0.30, roughness=0.08,
        coat=1.0, coat_roughness=0.03,
    )
    MAT["engine"] = make_material(
        "EngineCar_SheetMetal", "#a8acb2", metallic=0.72, roughness=0.34,
        bump_strength=0.02, bump_scale=1.2,
    )
    MAT["engine_dark"] = make_material(
        "EngineCar_DarkDetails", "#2b2d30", metallic=0.45, roughness=0.55,
    )
    MAT["prop"] = make_material(
        "Propeller_VarnishedWood", "#7c4a26", metallic=0.0, roughness=0.48,
        bump_strength=0.03, bump_scale=4.0, bump_detail=2.0,
    )
    MAT["flag_black"] = make_material(
        "Flag_Black", "#151515", metallic=0.0, roughness=0.55,
    )
    MAT["flag_white"] = make_material(
        "Flag_White", "#e9e7e1", metallic=0.0, roughness=0.55,
    )
    MAT["flag_red"] = make_material(
        "Flag_Red", "#9d1c1c", metallic=0.0, roughness=0.55,
    )
    MAT["text_red"] = make_material(
        "Marking_DarkRed", "#741a16", metallic=0.0, roughness=0.55,
    )
    MAT["text_black"] = make_material(
        "Marking_Black", "#121212", metallic=0.0, roughness=0.55,
    )
    MAT["metal_dark"] = make_material(
        "NoseAndTail_Metal", "#66686c", metallic=0.80, roughness=0.30,
    )


# ---------------------------------------------------------------------------
# Hull, seams and end fittings
# ---------------------------------------------------------------------------

def build_hull(col_hull):
    n = 240
    profile = [
        (x_from_station(u * LENGTH), hull_radius_at_u(u))
        for u in np.linspace(0.0, 1.0, n + 1)
    ]
    hull = lathe_x(profile, 128, "Hull_Envelope", col_hull, MAT["hull"])
    set_smooth(hull)
    log(f"hull: {len(hull.data.vertices)} verts, {len(hull.data.polygons)} faces")
    return [hull]


def build_hull_seams(col_hull):
    segments = 128
    verts, faces = [], []
    ring_count = 18
    for k in range(ring_count):
        u = 0.05 + k * (0.90 / (ring_count - 1))
        x = x_from_station(u * LENGTH)
        r = hull_radius_at_u(u) + 0.02
        base = len(verts)
        for xoff in (-0.05, 0.05):
            for i in range(segments):
                a = 2.0 * math.pi * i / segments
                verts.append((x + xoff, r * math.sin(a), r * math.cos(a)))
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((base + i, base + segments + i,
                          base + segments + j, base + j))
    seams = mesh_object("Hull_FrameSeams", verts, faces, col_hull,
                        material=MAT["seam"], smooth=True)
    return [seams]


def build_end_fittings(col_hull):
    objs = []
    nose_profile = [
        (LENGTH * 0.5 - 0.25, 0.0),
        (LENGTH * 0.5 - 0.25, 0.58),
        (LENGTH * 0.5 + 0.15, 0.62),
        (LENGTH * 0.5 + 0.70, 0.30),
        (LENGTH * 0.5 + 1.00, 0.10),
        (LENGTH * 0.5 + 1.05, 0.0),
    ]
    objs.append(lathe_x(nose_profile, 24, "Nose_MooringCap", col_hull,
                        MAT["metal_dark"]))
    objs.append(add_uv_sphere(
        (LENGTH * 0.5 + 1.02, 0.0, 0.0), 0.12, "Nose_Tip", col_hull,
        MAT["metal_dark"], segments=16, rings=8,
    ))
    tail_profile = [
        (-LENGTH * 0.5 + 0.55, 0.0),
        (-LENGTH * 0.5 + 0.55, 0.22),
        (-LENGTH * 0.5 + 0.10, 0.18),
        (-LENGTH * 0.5 - 0.05, 0.05),
        (-LENGTH * 0.5 - 0.08, 0.0),
    ]
    objs.append(lathe_x(tail_profile, 20, "Tail_Cap", col_hull,
                        MAT["metal_dark"]))
    for obj in objs:
        set_smooth(obj)
    return objs


# ---------------------------------------------------------------------------
# Tail fins (four surfaces, each with a separate control surface)
# ---------------------------------------------------------------------------

FIN_LE_ROOT_U = 0.700
FIN_LE_TIP_U = 0.800
FIN_TIP_END_U = 0.940
FIN_TE_ROOT_U = 0.955
FIN_HINGE_FIXED_U = 0.8900
FIN_HINGE_RUDDER_U = 0.8905
FIN_ROOT_INSET = 0.25


def _root_radius_at_u(u: float) -> float:
    return max(0.0, hull_radius_at_u(u) - FIN_ROOT_INSET)


def _fin_outline(part: str):
    """Return a closed (u, radial) outline for the fixed part or the rudder."""
    r0 = _root_radius_at_u(FIN_LE_ROOT_U)
    points = []

    if part == "fixed":
        # Leading edge, root to tip, gently swept back.
        n_le = 26
        for i in range(n_le):
            t = i / (n_le - 1)
            s = FIN_LE_ROOT_U + (FIN_LE_TIP_U - FIN_LE_ROOT_U) * t ** 1.15
            r = r0 + (FIN_TIP_RADIUS - r0) * t ** 0.92
            points.append((s, r))
        # Rounded leading corner at the tip, then the hinge line.
        points.append((FIN_LE_TIP_U + 0.006, FIN_TIP_RADIUS * 0.998))
        points.append((FIN_LE_TIP_U + 0.014, FIN_TIP_RADIUS))
        points.append((FIN_HINGE_FIXED_U, FIN_TIP_RADIUS))
        r_h = _root_radius_at_u(FIN_HINGE_FIXED_U)
        for i in range(1, 5):
            t = i / 4
            points.append((FIN_HINGE_FIXED_U,
                           FIN_TIP_RADIUS + (r_h - FIN_TIP_RADIUS) * t))
        # Root edge back along the hull towards the leading-edge root.
        n_root = 34
        for i in range(1, n_root):
            t = i / n_root
            s = FIN_HINGE_FIXED_U + (FIN_LE_ROOT_U - FIN_HINGE_FIXED_U) * t
            points.append((s, hull_radius_at_u(s) - FIN_ROOT_INSET))
    else:
        h = FIN_HINGE_RUDDER_U
        r_h = _root_radius_at_u(h)
        # Hinge line, root to tip.
        for i in range(0, 5):
            t = i / 4
            points.append((h, r_h + (FIN_TIP_RADIUS * 0.985 - r_h) * t))
        points.append((h + 0.001, FIN_TIP_RADIUS * 0.997))
        points.append((h + 0.006, FIN_TIP_RADIUS))
        # Rounded trailing tip.
        points.append((FIN_TIP_END_U - 0.004, FIN_TIP_RADIUS * 0.998))
        points.append((FIN_TIP_END_U, FIN_TIP_RADIUS * 0.970))
        # Trailing edge down to the hull.
        n_te = 12
        r_te = _root_radius_at_u(FIN_TE_ROOT_U)
        for i in range(1, n_te + 1):
            t = i / n_te
            s = FIN_TIP_END_U + (FIN_TE_ROOT_U - FIN_TIP_END_U) * t ** 1.10
            r = FIN_TIP_RADIUS * 0.965 + (r_te - FIN_TIP_RADIUS * 0.965) * t ** 0.9
            points.append((s, r))
        # Root edge back along the hull to the hinge.
        for i in range(1, 10):
            t = i / 10
            s = FIN_TE_ROOT_U + (h - FIN_TE_ROOT_U) * t
            points.append((s, hull_radius_at_u(s) - FIN_ROOT_INSET))

    # Drop duplicated consecutive points and make sure the loop is closed.
    clean = [points[0]]
    for p in points[1:]:
        if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    if abs(clean[0][0] - clean[-1][0]) < 1e-6 and \
            abs(clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    return clean


def _make_fin_plate(name, outline, thickness, material, collection,
                    uv_flag=False):
    verts = [
        (x_from_station(s * LENGTH), 0.0, r) for s, r in outline
    ]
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
    bevel.width = 0.18
    bevel.segments = 4
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(30.0)
    bevel.use_clamp_overlap = True
    apply_modifier(obj, bevel)
    set_smooth(obj, angle_deg=42.0)

    if uv_flag:
        # Compute the flag UVs after every modifier has run, so the colour
        # bands stay exactly horizontal instead of following the bevel ring.
        z_min = min(v.co.z for v in mesh.vertices)
        z_max = max(v.co.z for v in mesh.vertices)
        span = max(1e-6, z_max - z_min)
        uv = mesh.uv_layers.new(name="UVMap")
        for loop in mesh.loops:
            co = mesh.vertices[loop.vertex_index].co
            u = (0.5 * LENGTH - co.x) / LENGTH
            v = (co.z - z_min) / span
            uu = max(0.0, min(1.0, (u - FIN_HINGE_RUDDER_U) /
                             max(1e-6, FIN_TE_ROOT_U - FIN_HINGE_RUDDER_U)))
            uv.data[loop.index].uv = (uu, v)
    return obj


def make_flag_material():
    """A tiny packed image texture with black/white/red horizontal bands."""
    width, height = 8, 96
    image = bpy.data.images.new("Flag_BlackWhiteRed", width=width,
                                height=height, alpha=False)
    pixels = np.zeros((height, width, 4), dtype=np.float32)
    red = (0.62, 0.03, 0.03, 1.0)
    white = (0.91, 0.89, 0.84, 1.0)
    black = (0.03, 0.03, 0.03, 1.0)
    for y in range(height):
        v = (y + 0.5) / height
        colour = red if v < 1 / 3 else (white if v < 2 / 3 else black)
        pixels[y, :, :] = colour
    image.pixels = pixels.ravel().tolist()
    image.pack()

    mat = bpy.data.materials.new("Rudder_Flag_BlackWhiteRed")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Metallic"].default_value = 0.0
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def build_fins(col_fins):
    fixed_outline = _fin_outline("fixed")
    rudder_outline = _fin_outline("rudder")
    flag_mat = make_flag_material()
    fixed = _make_fin_plate("Fin_Fixed", fixed_outline, 0.70, MAT["fin"],
                            col_fins)
    rudder_flag = _make_fin_plate("Rudder", rudder_outline, 0.45, flag_mat,
                                  col_fins, uv_flag=True)
    rudder_plain = _make_fin_plate("Elevator", rudder_outline, 0.45,
                                   MAT["fin"], col_fins)

    objects = []
    configs = [
        ("Upper", 0.0, "flag"),
        ("Lower", math.pi, "flag"),
        ("Port", -math.pi / 2.0, "plain"),
        ("Starboard", math.pi / 2.0, "plain"),
    ]
    for label, rot, rudder_type in configs:
        f = fixed.copy()
        f.data = fixed.data.copy()
        f.name = f"Fin_{label}_Fixed"
        f.rotation_euler = (rot, 0.0, 0.0)
        col_fins.objects.link(f)
        r = (rudder_flag if rudder_type == "flag" else rudder_plain).copy()
        r.data = (rudder_flag if rudder_type == "flag" else rudder_plain).data.copy()
        r.name = f"Rudder_{label}" if rudder_type == "flag" else f"Elevator_{label}"
        r.rotation_euler = (rot, 0.0, 0.0)
        col_fins.objects.link(r)
        objects.extend([f, r])
    # The four rotated copies replace the temporary base plates.
    for base in (fixed, rudder_flag, rudder_plain):
        bpy.data.objects.remove(base, do_unlink=True)
    log(f"fins: {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Passenger gondola
# ---------------------------------------------------------------------------

GONDOLA_S0 = 0.235 * LENGTH


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def hull_bottom_z(x: float, y: float = 0.0) -> float:
    """Z of the lower hull surface at world x and lateral offset y."""
    u = u_from_station(LENGTH * 0.5 - x)
    r = hull_radius_at_u(u)
    return -math.sqrt(max(r * r - y * y, 1e-6))


def loft_sections(sections, name, collection, material=None,
                  cap_start=False, cap_end=False):
    """Loft a list of equally sized rings of (x, y, z) points."""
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


def add_boxes(name, boxes, collection, material):
    """Create many axis-aligned boxes (size, location) as one mesh."""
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


def _gondola_section(t: float):
    """Return (x, half_width, half_height, z_centre) of the gondola at t."""
    station = GONDOLA_S0 + t * GONDOLA_LENGTH
    x = x_from_station(station)
    q = smoothstep(0.0, 0.06, t) * smoothstep(0.0, 0.06, 1.0 - t)
    q = max(q, 0.03)
    a = 0.5 * GONDOLA_WIDTH * q
    b = 1.70 * q
    zc = hull_bottom_z(x) - 0.82 * b
    return x, a, b, zc


def build_gondola(col_gondola):
    n, seg = 97, 44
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
            # Flatten the top against the lower hull surface.
            cz = min(cz, hull_bottom_z(x, cy) - 0.03)
            ring.append((x, cy, cz))
        rings.append(ring)
    body = loft_sections(rings, "Gondola_Body", col_gondola,
                         MAT["gondola"], cap_start=True, cap_end=True)
    set_smooth(body)

    # Dark window band on both sides.
    band_rings = []
    n_band = 60
    for k in range(n_band):
        t = 0.10 + 0.80 * k / (n_band - 1)
        x, a, b, zc = _gondola_section(t)
        z_lo, z_hi = zc - 0.52, zc + 0.52
        band_rings.append((x, a, zc))
    # Build one closed band per side.
    all_bands = []
    for side in (-1.0, 1.0):
        sections = []
        for x, a, zc in band_rings:
            y_out = side * (a + 0.035)
            y_in = side * (a - 0.05)
            lo, hi = zc - 0.52, zc + 0.52
            sections.append([
                (x, y_out, lo), (x, y_out, hi),
                (x, y_in, hi), (x, y_in, lo),
            ])
        all_bands.append(sections)
    band_objects = []
    for idx, sections in enumerate(all_bands):
        band = loft_sections(sections, f"Gondola_WindowBand_{idx}", col_gondola,
                             MAT["glass"], cap_start=True, cap_end=True)
        band_objects.append(band)

    # Window mullions and rails.
    boxes = []
    step = 1.05
    s_start = GONDOLA_S0 + 0.10 * GONDOLA_LENGTH
    s_end = GONDOLA_S0 + 0.90 * GONDOLA_LENGTH
    s = s_start + 0.5
    while s < s_end - 0.5:
        t = (s - GONDOLA_S0) / GONDOLA_LENGTH
        x, a, b, zc = _gondola_section(t)
        for side in (-1.0, 1.0):
            boxes.append(((0.07, 0.08, 1.16),
                          (x, side * (a + 0.05), zc)))
        s += step
    for side in (-1.0, 1.0):
        for z_off in (-0.57, 0.57):
            # Follow the sloping centre line with short rail segments.
            for k in range(8):
                t0 = 0.10 + 0.80 * k / 8
                t1 = 0.10 + 0.80 * (k + 1) / 8
                x0 = x_from_station(GONDOLA_S0 + t0 * GONDOLA_LENGTH)
                x1 = x_from_station(GONDOLA_S0 + t1 * GONDOLA_LENGTH)
                _, a0, _, zc0 = _gondola_section(t0)
                _, a1, _, zc1 = _gondola_section(t1)
                xm = 0.5 * (x0 + x1)
                am = 0.5 * (a0 + a1)
                zm = 0.5 * (zc0 + zc1) + z_off
                length = abs(x0 - x1) + 0.02
                boxes.append(((length, 0.07, 0.07),
                              (xm, side * (am + 0.05), zm)))
    frames = add_boxes("Gondola_WindowFrames", boxes, col_gondola,
                       MAT["frame"])

    log(f"gondola: {len(body.data.vertices)} verts, "
        f"{len(frames.data.polygons)} frame faces")
    return [body, frames] + band_objects


# ---------------------------------------------------------------------------
# Engine cars and propellers
# ---------------------------------------------------------------------------

ENGINE_CAR_LEN = 8.0
ENGINE_CAR_W = 2.0
ENGINE_CAR_H = 2.05
ENGINE_LATERAL = 5.6


def add_rounded_box(name, size, location, collection, material,
                    bevel=0.3, segments=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(location), verts=bm.verts)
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


def build_propeller(name, hub, spin, collection):
    """Two-bladed wooden pusher propeller in the YZ plane."""
    bm = bmesh.new()
    for sign in (-1.0, 1.0):
        created = bmesh.ops.create_uvsphere(
            bm, u_segments=16, v_segments=10, radius=1.0,
        )
        verts = created["verts"]
        bmesh.ops.scale(bm, vec=Vector((0.045, 0.17, 0.82)), verts=verts)
        bmesh.ops.translate(bm, vec=Vector((0.0, 0.0, sign * 0.88)),
                            verts=verts)
    created = bmesh.ops.create_uvsphere(
        bm, u_segments=16, v_segments=8, radius=0.22,
    )
    rot = Matrix.Rotation(spin, 4, "X")
    bmesh.ops.transform(
        bm, matrix=Matrix.Translation(Vector(hub)) @ rot, verts=bm.verts,
    )
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(MAT["prop"])
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def build_engine_cars(col_eng):
    objects = []
    configs = []
    for frac in ENGINE_STATIONS_SIDE:
        configs.append((frac, 1.0))
        configs.append((frac, -1.0))
    configs.append((ENGINE_STATION_CENTRE, 0.0))

    for idx, (frac, side) in enumerate(configs):
        station = frac * LENGTH
        x = x_from_station(station)
        y = side * ENGINE_LATERAL
        hull_z = hull_bottom_z(x, abs(y))
        car_z = hull_z - (1.65 if side else 2.15)
        label = ("Centre" if side == 0 else
                 ("Starboard" if side > 0 else "Port"))

        body = add_rounded_box(
            f"EngineCar_{idx}_{label}",
            (ENGINE_CAR_LEN, ENGINE_CAR_W, ENGINE_CAR_H),
            (x, y, car_z), col_eng, MAT["engine"], bevel=0.38,
        )
        objects.append(body)

        top_z = car_z + 0.5 * ENGINE_CAR_H
        for dx in (-2.6, 2.6):
            for dy in (-0.65, 0.65):
                p_car = (x + dx, y + dy, top_z - 0.05)
                if side:
                    px, py = x + 0.8 * dx, 0.80 * y
                else:
                    px, py = x + 0.8 * dx, 2.4 * dy
                p_hull = (px, py, hull_bottom_z(px, abs(py)) + 0.05)
                strut = add_cylinder_between(
                    p_car, p_hull, 0.095, f"Strut_{idx}_{dx:+.0f}_{dy:+.0f}",
                    col_eng, MAT["engine_dark"], segments=10,
                )
                if strut is not None:
                    objects.append(strut)

        hub = (x - 0.5 * ENGINE_CAR_LEN - 0.32, y, car_z)
        objects.append(build_propeller(
            f"Propeller_{idx}_{label}", hub,
            math.radians(18.0 + 27.0 * idx), col_eng,
        ))

        # Short tail cone and exhaust stack for a little mechanical detail.
        objects.append(add_cylinder_between(
            (x - 0.5 * ENGINE_CAR_LEN + 0.1, y, car_z),
            (x - 0.5 * ENGINE_CAR_LEN - 0.42, y, car_z),
            0.19, f"PropShaft_{idx}_{label}", col_eng, MAT["engine_dark"],
            segments=12,
        ))
        objects.append(add_cylinder_between(
            (x + 1.4, y + side * 0.55 if side else y + 0.55, top_z + 0.02),
            (x - 0.4, y + side * 0.55 if side else y + 0.55, top_z + 0.42),
            0.075, f"Exhaust_{idx}_{label}", col_eng, MAT["engine_dark"],
            segments=8,
        ))

    log(f"engine cars: {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Markings (hull lettering and fin registration)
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
    curve.extrude = 0.035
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
    """Create a text mesh standing in the XZ plane, reading along +X."""
    obj = _text_object(body, size, name, collection, material)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)
    return obj


def _side_text(flat, name, collection, x_centre, z_centre, side, hull):
    """Place a flat text on one side of the hull or fin.

    side = -1 puts it on -Y with reading direction +X; side = +1 mirrors the
    glyphs in X and places them on +Y so that they read correctly from there.
    """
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
        if hull:
            u = u_from_station(LENGTH * 0.5 - x)
            r = hull_radius_at_u(u)
            y_surf = math.sqrt(max(r * r - z * z, 0.0))
            y = side * (y_surf + 0.055) + thickness
        else:
            y = side * 0.46 + thickness
        vert.co = (x, y, z)
    obj.data.update()
    recalc_normals(obj)
    return obj


def build_markings(col_mark):
    specs = [
        ("GRAF ZEPPELIN", 4.0, 0.245, -5.8, MAT["text_red"], "Name", True),
        ("D-LZ127", 3.4, 0.780, -5.0, MAT["text_black"], "Registration", True),
        ("D-LZ127", 2.4, 0.845, 14.2, MAT["text_black"], "FinRegistration", False),
    ]
    objects = []
    for body, size, station_frac, z_centre, material, tag, hull in specs:
        flat = _flat_text(body, size, f"Marking_{tag}_Base", col_mark, material)
        x_centre = x_from_station(station_frac * LENGTH)
        for side, suffix in ((-1, ""), (1, "_Mirror")):
            objects.append(_side_text(
                flat, f"Marking_{tag}{suffix}", col_mark,
                x_centre, z_centre, side, hull,
            ))
        bpy.data.objects.remove(flat, do_unlink=True)
    log(f"markings: {len(objects)} objects")
    return objects


# ---------------------------------------------------------------------------
# Scene: world, lights, cameras
# ---------------------------------------------------------------------------

def build_world():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("LZ127_StudioSky")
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
    cameras = {
        "hero": add_camera("Cam_Hero", (250.0, 230.0, 85.0),
                           (0.0, 0.0, 0.0), lens=45.0),
        "side": add_camera("Cam_Side", (0.0, 450.0, 14.0),
                           (0.0, 0.0, 0.0), ortho=255.0),
        "front": add_camera("Cam_Front", (450.0, 0.0, 0.0),
                            (0.0, 0.0, 0.0), ortho=70.0),
        "top": add_camera("Cam_Top", (0.0, 0.0, 400.0),
                          (0.0, 0.0, 0.0), ortho=260.0),
        "gondola": add_camera("Cam_Gondola", (150.0, 100.0, 2.0),
                              (50.0, 6.0, -7.0), lens=60.0),
        "tail": add_camera("Cam_Tail", (-165.0, 135.0, 55.0),
                           (-86.0, 0.0, 5.0), lens=55.0),
        "rear": add_camera("Cam_Rear", (-250.0, 180.0, 78.0),
                           (-10.0, 0.0, 0.0), lens=50.0),
    }
    return cameras


VIEWS = [
    ("01_hero", "hero", 1600, 900),
    ("02_side_starboard", "side", 1600, 900),
    ("03_front", "front", 1600, 900),
    ("04_top", "top", 1600, 900),
    ("05_nose_gondola", "gondola", 1600, 900),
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
    scene.eevee.gtao_distance = 12.0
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
# Exports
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


def write_manifest(model_objects, cfd_objects):
    triangles = 0
    vertices = 0
    for obj in model_objects:
        if obj.type != "MESH":
            continue
        mesh = obj.data
        triangles += sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
        vertices += len(mesh.vertices)

    payload = {
        "name": "LZ 127 Graf Zeppelin",
        "registration": "D-LZ127",
        "type": "German rigid passenger airship",
        "model_type": "procedural Blender reconstruction",
        "generated": date.today().isoformat(),
        "blender_version": bpy.app.version_string,
        "author": {
            "role": "AI agent",
            "model": "DeepSeek V4.1 Flash Free",
            "note": "Geometry generated procedurally with a bpy script; "
                    "artistic reconstruction, not a certified engineering model.",
        },
        "units": "metres",
        "coordinate_system": {
            "origin": "hull centre",
            "x": "longitudinal, +X = nose, -X = tail",
            "y": "lateral, +Y = starboard",
            "z": "vertical, +Z = up",
        },
        "dimensions": {
            "length_m": LENGTH,
            "diameter_m": 2.0 * RADIUS,
            "overall_height_m": 2.0 * FIN_TIP_RADIUS,
            "gondola_length_m": GONDOLA_LENGTH,
            "gondola_width_m": GONDOLA_WIDTH,
            "propeller_diameter_m": PROP_DIAMETER,
            "engine_count": 5,
            "engine_type": "Maybach VL II",
        },
        "engine_stations_fraction_of_length": {
            "side_pairs": list(ENGINE_STATIONS_SIDE),
            "centre": ENGINE_STATION_CENTRE,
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
            "note": "Separate overlapping shells (hull, fins, gondola, engine "
                    "cars); no boolean union. Intended for external-flow CFD "
                    "after repair/union in a meshing tool.",
        },
        "limitations": [
            "Hull shape is a smooth body of revolution; internal structure, "
            "gas cells and wiring are not modelled.",
            "Colours and markings are based on period photographs and are "
            "approximate.",
            "Not a certified engineering or aerodynamic dataset.",
        ],
    }
    MANIFEST_PATH.write_text(json.dumps(payload, indent=2) + "\n",
                             encoding="utf-8")
    log(f"wrote {MANIFEST_PATH.name}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_scene_units()
    build_materials()

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"

    root = bpy.data.objects.new("LZ127_Root", None)
    root.empty_display_size = 12.0
    scene.collection.objects.link(root)

    col_hull = new_collection("Hull")
    col_fins = new_collection("TailFins")
    col_gondola = new_collection("Gondola")
    col_eng = new_collection("EngineCars")
    col_mark = new_collection("Markings")

    log("building hull")
    hull = build_hull(col_hull)
    seams = build_hull_seams(col_hull)
    ends = build_end_fittings(col_hull)

    log("building tail fins")
    fins = build_fins(col_fins)

    log("building gondola")
    gondola = build_gondola(col_gondola)

    log("building engine cars")
    engines = build_engine_cars(col_eng)

    log("building markings")
    marks = build_markings(col_mark)

    model_objects = hull + seams + ends + fins + gondola + engines + marks
    for obj in model_objects:
        parent_keep_transform(obj, root)

    build_world()
    build_lights()
    cameras = build_cameras()

    render_views(cameras)

    export_glb(GLB_PATH)
    cfd_objects = (hull[:1] + ends + fins + gondola[:1] + engines)
    export_stl(cfd_objects, STL_PATH)
    write_manifest(model_objects, cfd_objects)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    log(f"wrote {BLEND_PATH.name}")
    log("done")


if __name__ == "__main__":
    main()

