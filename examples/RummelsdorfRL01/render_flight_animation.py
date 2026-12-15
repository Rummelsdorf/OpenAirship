#!/usr/bin/env python3
"""
Render the RL 01 flight-path promotional animation from the saved
RummelsdorfRL01.blend (run build_rl01.py first):

    blender --background RummelsdorfRL01.blend --python render_flight_animation.py
    ffmpeg -y -framerate 24 -i renders/flight_frames/frame_%04d.png \
      -c:v libx264 -pix_fmt yuv420p -crf 18 RummelsdorfRL01_flight.mp4

12 s at 24 fps (288 frames), 960x540 Eevee:
  1. Camera rises from the gondola aft roof hatch up the narrow
     staircase (between the opaque gas-cell crowns) to the sun deck.
  2. Camera walks forward along the sun deck under the solar shell.
  3. Camera rises through the centre skylight strip and out through
     the transparent canopy, then pulls back and orbits outside,
     showing the ship cruising with a cloud layer below (clouds
     drift aft for the sense of forward flight) and all
     propellers/ducted fans spinning.

Ship motion: gentle bob/pitch/yaw of the whole ship root throughout.
Propellers are re-origined to their hubs (geometry is baked at world
coordinates) and spun about their thrust axis (X).

Author: AI agent (Muse Ember 1.1 Free, OpenCode), Blender 4.0.2.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
FRAMES_DIR = HERE / "renders" / "flight_frames"
FRAMES = 288
FPS = 24
DECK_Z = 3.05


def smootherstep(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def lerp(a, b, t):
    return a + (b - a) * t


def tread_z(x: float) -> float:
    """Staircase tread line (build_staircase): z=2.67 at x=-10,
    descending 0.378 per 0.43 m toward +x."""
    xc = min(max(x, -10.0), 1.18)
    return 2.67 - (xc + 10.0) / 0.43 * 0.378


def catmull_rom(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return tuple(
        0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t
               + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t2
               + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t3)
        for i in range(3))


# Outside-orbit control points (frame, position); Catmull-Rom through.
ORBIT_KEYS = [
    (170, Vector((6.5, 0.0, 4.5))),
    (192, Vector((8.5, 0.5, 7.4))),
    (214, Vector((16.0, 8.0, 12.0))),
    (242, Vector((31.0, 35.0, 20.0))),
    (266, Vector((14.0, 64.0, 24.0))),
    (288, Vector((-16.0, 84.0, 26.0))),
]


def orbit_pos(frame):
    if frame <= ORBIT_KEYS[0][0]:
        return ORBIT_KEYS[0][1].copy()
    for k in range(len(ORBIT_KEYS) - 1):
        f0, p1 = ORBIT_KEYS[k]
        f1, p2 = ORBIT_KEYS[k + 1]
        if f0 <= frame <= f1:
            p0 = ORBIT_KEYS[max(k - 1, 0)][1]
            p3 = ORBIT_KEYS[min(k + 2, len(ORBIT_KEYS) - 1)][1]
            return Vector(catmull_rom(p0, p1, p2, p3,
                                      (frame - f0) / (f1 - f0)))
    return ORBIT_KEYS[-1][1].copy()


def camera_pose(frame: int):
    """Return (camera location, target location) for a frame."""
    if frame <= 105:
        # A: ascend the staircase from the gondola aft hatch.
        s = smootherstep((frame - 1) / 104.0)
        x = lerp(2.8, -10.2, s)
        eye = tread_z(x) + 1.55 + 0.035 * math.sin(s * math.pi * 26.0)
        if s > 0.9:  # settle to deck eye height at the top
            eye = lerp(eye, DECK_Z + 1.45,
                       smootherstep((s - 0.9) / 0.1))
        y = 0.12 * math.sin(s * math.pi * 2.0)
        tx = max(x - 3.5, -11.0)
        target = Vector((tx, y * 0.5, tread_z(tx) + 1.35))
        if s > 0.78:
            # Turn around at the top of the flight toward the deck
            # ahead (avoids pitching up into the tail canopy, then
            # whipping around at the A/B phase boundary).
            turn = smootherstep((s - 0.78) / 0.22)
            deck_ahead = Vector((x + 6.5, 0.0, DECK_Z + 0.8))
            target = target.lerp(deck_ahead, turn)
        return Vector((x, y, eye)), target
    if frame <= 170:
        # B: walk forward along the sun deck.
        w = (frame - 105) / 65.0
        x = lerp(-10.2, 6.5, smootherstep(w))
        y = 0.35 * math.sin(w * math.pi * 1.5)
        z = DECK_Z + 1.45 + 0.05 * math.sin(w * math.pi * 12.0)
        return Vector((x, y, z)), Vector((x + 7.0, y * 0.5, DECK_Z + 0.7))
    # C: exit through the canopy, pull back and orbit outside.
    pos = orbit_pos(frame)
    blend = smootherstep((frame - 170) / 42.0)
    ahead = Vector((pos.x + 4.0, pos.y, DECK_Z + 0.7))
    target = ahead.lerp(Vector((0.0, 0.0, 1.0)), blend)
    return pos, target


def make_cloud_material():
    mat = bpy.data.materials.new("CloudLayer_White")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.92, 0.95, 0.98, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Metallic"].default_value = 0.0
    mat.diffuse_color = (0.92, 0.95, 0.98, 1.0)
    return mat


def add_cloud_sphere(location, scale, name, collection, material):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=1.0)
    mat = (Matrix.Translation(Vector(location))
           @ Matrix.Diagonal(Vector((*scale, 1.0))))
    bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def build_clouds(col):
    """Flattened puff clusters far below the ship; the collection
    root drifts aft (-X) during the shot for forward-flight feel."""
    rng = random.Random(7)
    mat = make_cloud_material()
    count = 0
    for ci in range(44):
        cx = rng.uniform(-270, 270)
        cy = rng.uniform(-240, 240)
        cz = rng.uniform(-108, -68)
        sx = rng.uniform(18, 38)
        sy = sx * rng.uniform(0.6, 0.85)
        sz = rng.uniform(5.0, 9.0)
        for pi, (ox, oy, oz, ps) in enumerate((
                (0.0, 0.0, 0.0, 1.0),
                (sx * 0.45, sy * 0.3, sz * 0.5, 0.65),
                (-sx * 0.5, -sy * 0.25, -sz * 0.3, 0.55),
                (sx * 0.1, -sy * 0.1, sz * 0.75, 0.5))):
            add_cloud_sphere((cx + ox, cy + oy, cz + oz),
                             (sx * ps, sy * ps, sz * ps),
                             f"Cloud_{ci:02d}_{pi}", col, mat)
            count += 1
    print(f"[RL01-flight] clouds: {count} puffs", flush=True)


def spin_rotors_and_collect():
    """Re-origin each propeller/fan mesh to its hub and return the
    list of (object, revolutions over the shot)."""
    spinners = []
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            continue
        name = obj.name
        is_main = name.startswith("Propeller_")
        is_fan = (name.startswith("Fan_") and "Duct" not in name
                  and "Motor" not in name and "Pylon" not in name)
        if not (is_main or is_fan):
            continue
        bpy.context.view_layer.update()
        corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        hub = sum(corners, Vector((0, 0, 0))) / 8.0
        obj.data.transform(Matrix.Translation(-hub))
        obj.location = hub
        revs = 24.0 if is_main else 36.0  # 2 rev/s main, 3 rev/s fans
        spinners.append((obj, revs))
    print(f"[RL01-flight] spinning rotors: {len(spinners)}", flush=True)
    return spinners


def set_linear(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def main():
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = FRAMES
    scene.render.fps = FPS

    spinners = spin_rotors_and_collect()
    for obj, revs in spinners:
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.keyframe_insert("rotation_euler", frame=1)
        obj.rotation_euler = (math.radians(360.0 * revs), 0.0, 0.0)
        obj.keyframe_insert("rotation_euler", frame=FRAMES)
        set_linear(obj)

    # Ship root (identity-parent a the baked-geometry mesh objects,
    # plus the re-origined rotors) with gentle cruise motion.
    root = bpy.data.objects.new("RL01_Root", None)
    scene.collection.objects.link(root)
    for obj in list(scene.objects):
        if obj.type == "MESH" and obj.parent is None:
            obj.parent = root
            obj.matrix_parent_inverse = root.matrix_world.inverted()
    for frame, zb, yaw, pitch in ((1, 0.0, -1.2, 0.5),
                                  (72, 0.45, 0.8, -0.5),
                                  (144, 0.0, 1.2, 0.5),
                                  (216, 0.45, -0.8, -0.5),
                                  (288, 0.0, -1.2, 0.5)):
        root.location = (0.0, 0.0, zb)
        root.rotation_euler = (0.0, math.radians(pitch),
                               math.radians(yaw))
        root.keyframe_insert("location", frame=frame)
        root.keyframe_insert("rotation_euler", frame=frame)
    set_linear(root)

    # Cloud layer below, drifting aft.
    col_clouds = bpy.data.collections.new("CloudLayer")
    scene.collection.children.link(col_clouds)
    build_clouds(col_clouds)
    clouds_root = bpy.data.objects.new("CloudsRoot", None)
    scene.collection.objects.link(clouds_root)
    for obj in list(col_clouds.objects):
        obj.parent = clouds_root
        obj.matrix_parent_inverse = clouds_root.matrix_world.inverted()
    clouds_root.location = (0.0, 0.0, 0.0)
    clouds_root.keyframe_insert("location", frame=1)
    clouds_root.location = (-170.0, 0.0, 0.0)
    clouds_root.keyframe_insert("location", frame=FRAMES)
    set_linear(clouds_root)

    # Camera + animated target.
    cam_data = bpy.data.cameras.new("Cam_Flight")
    cam_data.lens = 38.0
    cam_data.clip_start = 0.25
    cam_data.clip_end = 3000.0
    cam = bpy.data.objects.new("Cam_Flight", cam_data)
    scene.collection.objects.link(cam)
    target = bpy.data.objects.new("FlightTarget", None)
    scene.collection.objects.link(target)
    constraint = cam.constraints.new("TRACK_TO")
    constraint.target = target
    constraint.track_axis = "TRACK_NEGATIVE_Z"
    constraint.up_axis = "UP_Y"
    for frame in range(1, FRAMES + 1, 4):
        pos, tgt = camera_pose(frame)
        cam.location = pos
        cam.keyframe_insert("location", frame=frame)
        target.location = tgt
        target.keyframe_insert("location", frame=frame)
    pos, tgt = camera_pose(FRAMES)
    cam.location = pos
    cam.keyframe_insert("location", frame=FRAMES)
    target.location = tgt
    target.keyframe_insert("location", frame=FRAMES)
    set_linear(cam)
    set_linear(target)
    scene.camera = cam

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 8.0
    scene.eevee.gtao_factor = 1.0
    if hasattr(scene.eevee, "use_bloom"):
        scene.eevee.use_bloom = False
    scene.eevee.use_soft_shadows = True

    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(FRAMES_DIR / "frame_")
    bpy.ops.render.render(animation=True)
    print(f"[RL01-flight] rendered {FRAMES} frames to {FRAMES_DIR}",
          flush=True)


if __name__ == "__main__":
    main()
