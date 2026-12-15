#!/usr/bin/env python3
"""
Render a short promotional orbit video of the RL 01 from the saved
RummelsdorfRL01.blend (run build_rl01.py first).

    blender --background RummelsdorfRL01.blend --python render_orbit_video.py
    ffmpeg -y -framerate 24 -i renders/video_frames/frame_%04d.png \
      -c:v libx264 -pix_fmt yuv420p -crf 18 RummelsdorfRL01_promo.mp4

The ship (all mesh objects) is parented to an empty at the origin —
geometry is baked in world coordinates with object origins at 0, so
the empty identity-parent keeps transforms — then gently bobbed/
yawed while an orbit camera circles it. 120 frames at 24 fps = 5 s,
854x480 Eevee, 16 samples (promo preview quality).

Author: AI agent (Muse Ember 1.1 Free, OpenCode), Blender 4.0.2.
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
FRAMES_DIR = HERE / "renders" / "video_frames"
FRAMES = 120
FPS = 24
RADIUS = 86.0
START_DEG = 35.0
SWEEP_DEG = 290.0


def main():
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = FRAMES
    scene.render.fps = FPS

    # Parent all mesh objects to a root empty at the origin and bob it.
    root = bpy.data.objects.new("RL01_Root", None)
    scene.collection.objects.link(root)
    for obj in list(scene.objects):
        if obj.type == "MESH" and obj.parent is None:
            obj.parent = root
            obj.matrix_parent_inverse = root.matrix_world.inverted()

    for frame, z_bob, yaw_deg, pitch_deg in (
            (1, 0.0, -2.0, 0.6), (60, 0.55, 1.5, -0.6), (120, 0.0, -2.0, 0.6)):
        scene.frame_set(frame)
        root.location = (0.0, 0.0, z_bob)
        root.rotation_euler = (0.0, math.radians(pitch_deg),
                               math.radians(yaw_deg))
        root.keyframe_insert("location")
        root.keyframe_insert("rotation_euler")

    # Target empty at hull centre + Track-To orbit camera.
    target = bpy.data.objects.new("VideoTarget", None)
    scene.collection.objects.link(target)
    target.location = (0.0, 0.0, 0.5)

    cam_data = bpy.data.cameras.new("Cam_Orbit")
    cam_data.lens = 42.0
    cam_data.clip_start = 0.3
    cam_data.clip_end = 5000.0
    cam = bpy.data.objects.new("Cam_Orbit", cam_data)
    scene.collection.objects.link(cam)
    constraint = cam.constraints.new("TRACK_TO")
    constraint.target = target
    constraint.track_axis = "TRACK_NEGATIVE_Z"
    constraint.up_axis = "UP_Y"

    for frame in range(1, FRAMES + 1, 5):
        t = (frame - 1) / (FRAMES - 1)
        ang = math.radians(START_DEG + SWEEP_DEG * t)
        height = 20.0 + 11.0 * math.sin(t * math.pi)
        cam.location = (RADIUS * math.cos(ang), RADIUS * math.sin(ang),
                        height)
        cam.keyframe_insert("location", frame=frame)
    scene.camera = cam

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 854
    scene.render.resolution_y = 480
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
    print(f"[RL01-video] rendered {FRAMES} frames to {FRAMES_DIR}",
          flush=True)


if __name__ == "__main__":
    main()
