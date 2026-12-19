#!/usr/bin/env python3
"""
Render YouTube branding stills of the RL 01 from the saved
RummelsdorfRL01.blend: profile image, channel banner, background and
thumbnail, over a natural sky with procedurally generated clouds.

    blender --background RummelsdorfRL01.blend --python render_youtube.py
    blender --background RummelsdorfRL01.blend --python render_youtube.py -- preview

Clouds are algorithmic shader textures (noise + colour ramp + radial
falloff on camera-facing billboards), the Blender equivalent of POV-Ray
procedural pigment/normal clouds. Outputs go to renders/youtube/.

Author: AI agent (SubQ Savant 1.4 Free, opencode), Blender 4.0.2.
"""

from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(bpy.data.filepath)
OUT = os.path.join(HERE, "renders", "youtube")
os.makedirs(OUT, exist_ok=True)
PREVIEW = "preview" in sys.argv

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16 if PREVIEW else 64
scene.eevee.use_gtao = True
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

# ---------------------------------------------------------------- ship bbox
mins = Vector((1e18,) * 3)
maxs = Vector((-1e18,) * 3)
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    for corner in o.bound_box:
        w = o.matrix_world @ Vector(corner)
        mins = Vector((min(mins[i], w[i]) for i in range(3)))
        maxs = Vector((max(maxs[i], w[i]) for i in range(3)))
centre = (mins + maxs) / 2
extent = maxs - mins
print(f"ship bbox {extent.x:.1f} x {extent.y:.1f} x {extent.z:.1f} m at {centre}")

# established 3/4 viewing direction from the hero camera
hero = bpy.data.objects.get("Cam_Hero")
view_dir = ((hero.location if hero else Vector((90, -80, 25))) - centre).normalized()

# ---------------------------------------------------------------- sky
# keep the blend's own promotional sky gradient - it already reads as a
# natural sky in the hero render. Only brighten it slightly.
if scene.world and scene.world.use_nodes:
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            node.inputs["Strength"].default_value = max(node.inputs["Strength"].default_value, 1.0)

# ---------------------------------------------------------- cloud material
def cloud_material(name: str, scale: float, threshold: float, offset: tuple[float, float, float]):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = "BLEND"
    m.show_transparent_back = False
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Base Color"].default_value = (0.93, 0.96, 1.0, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.30

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = offset
    mp.inputs["Scale"].default_value = (scale, scale * 0.62, scale)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.62
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = threshold
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = min(threshold + 0.30, 0.99)
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)

    # radial falloff so billboard edges fade out
    length = nt.nodes.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    maprange = nt.nodes.new("ShaderNodeMapRange")
    maprange.inputs["From Min"].default_value = 0.28
    maprange.inputs["From Max"].default_value = 0.5
    maprange.inputs["To Min"].default_value = 1.0
    maprange.inputs["To Max"].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"

    links = nt.links
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(tc.outputs["Object"], length.inputs[0])
    links.new(length.outputs["Value"], maprange.inputs["Value"])
    links.new(ramp.outputs["Color"], mul.inputs[0])
    links.new(maprange.outputs["Result"], mul.inputs[1])
    links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

materials = [
    cloud_material("Cloud_Far", 0.9, 0.31, (0.0, 0.0, 0.0)),
    cloud_material("Cloud_Mid", 1.4, 0.33, (17.0, 9.0, 0.0)),
    cloud_material("Cloud_Near", 2.1, 0.36, (41.0, 23.0, 0.0)),
]

# ---------------------------------------------------------- cloud billboards
# placed inside the camera's view frustum (around the hero view direction)
rng = random.Random(7)
base_yaw = math.atan2(view_dir.y, view_dir.x)
for i in range(30):
    mesh = bpy.data.meshes.new(f"Cloud_{i:02d}")
    mesh.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
    obj = bpy.data.objects.new(f"Cloud_{i:02d}", mesh)
    scene.collection.objects.link(obj)
    yaw = base_yaw + math.pi + rng.uniform(-0.75, 0.75)   # beyond the ship
    dist = rng.uniform(700, 3800)
    z = rng.uniform(-1800, -650)
    obj.location = (math.cos(yaw) * dist, math.sin(yaw) * dist, z)
    obj.scale = (rng.uniform(1500, 3000), rng.uniform(500, 1000), 1)
    cam_ref = centre + view_dir * 250
    obj.rotation_euler = (cam_ref - obj.location).normalized().to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(rng.choice(materials))

# ---------------------------------------------------------------- sunlight
for name, energy, rot in (
    ("Sun_Key", 4.5, (math.radians(22), 0.0, math.radians(35))),
    ("Sun_Fill", 1.2, (math.radians(48), 0.0, math.radians(-70))),
    ("Sun_Rim", 1.8, (math.radians(15), 0.0, math.radians(150))),
):
    lamp = bpy.data.objects.get(name)
    if lamp:
        lamp.data.energy = energy
        lamp.rotation_euler = rot
        lamp.data.color = (1.0, 0.97, 0.92) if name == "Sun_Key" else lamp.data.color

# ---------------------------------------------------------------- cameras
scene.camera = hero
if hero:
    hero.data.lens = 50

def make_camera(name: str, res: tuple[int, int], margin: float, lens: float = 50.0, lift: float = 0.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = 36
    cam_data.clip_end = 20000.0
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    hfov = 2 * math.atan(cam_data.sensor_width / 2 / lens)
    vfov = 2 * math.atan(math.tan(hfov / 2) * res[1] / res[0])
    fov = min(hfov, vfov)
    radius = max(extent) * 0.5
    dist = radius / math.tan(fov / 2) * margin
    cam.location = centre + view_dir * dist + Vector((0, 0, lift))
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    return cam

FORMATS = {
    "youtube-profile":    {"res": (1024, 1024), "margin": 0.95, "lens": 60, "lift": 8.0},
    "youtube-banner":     {"res": (2560, 1440), "margin": 1.35, "lens": 60, "lift": 0.0},
    "youtube-background": {"res": (1920, 1080), "margin": 0.95, "lens": 50, "lift": 8.0},
    "youtube-thumbnail":  {"res": (1280, 720),  "margin": 0.80, "lens": 50, "lift": 8.0},
}

for name, spec in FORMATS.items():
    cam = make_camera(name, spec["res"], spec["margin"], spec["lens"], spec["lift"])
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = spec["res"]
    scene.render.resolution_percentage = 50 if PREVIEW else 100
    scene.render.filepath = os.path.join(OUT, f"{name}{'_preview' if PREVIEW else ''}.png")
    print(f"rendering {name} {spec['res']} ...")
    bpy.ops.render.render(write_still=True)
    print(f"  -> {scene.render.filepath}")

print("done")
