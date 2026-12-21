"""Render an Open Airship shot bundle with Blender (Cycles).

The bundle is produced by tools/export-shot.mjs, which regenerates the world
from the descriptor seed with the game's own generator.

Usage:
  blender -b --factory-startup --python tools/render_shot.py -- \
      --bundle bundle.json --out shot.png [--samples 48] [--width 1600] \
      [--height 900] [--animate --frames 48 --fps 24 --frames-dir frames/]

Coordinates: the bundle uses the three.js world (x east, y up, z south).
Blender is z-up, so every point maps (x, y, z) -> (x, -z, y).
"""

import argparse
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector

# ----------------------------------------------------------------- constants

BIOME_COLORS = [
    (0.16, 0.34, 0.42),  # sea floor
    (0.72, 0.66, 0.50),  # shore sand
    (0.36, 0.53, 0.29),  # meadow
    (0.19, 0.33, 0.18),  # forest
    (0.45, 0.43, 0.38),  # rock
    (0.90, 0.93, 0.95),  # snow
]

THREE_TO_BLENDER = Matrix.Rotation(math.pi / 2, 4, 'X')


def srgb_to_linear(channel):
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def srgb(color):
    """Blender color sockets are linear; palette hex values are sRGB."""
    return tuple(srgb_to_linear(c) for c in color)


# --------------------------------------------------------------------- utils

def parse_args():
    argv = sys.argv
    argv = argv[argv.index('--') + 1:] if '--' in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--samples', type=int, default=48)
    parser.add_argument('--width', type=int, default=1600)
    parser.add_argument('--height', type=int, default=900)
    parser.add_argument('--animate', action='store_true')
    parser.add_argument('--frames', type=int, default=48)
    parser.add_argument('--fps', type=int, default=24)
    parser.add_argument('--frames-dir', default='')
    parser.add_argument('--no-clouds', action='store_true')
    parser.add_argument('--engine', choices=('cycles', 'eevee'), default='cycles')
    return parser.parse_args(argv)


def to_blender(point):
    """three.js (x east, y up, z south) -> Blender (x, -z, y)."""
    return Vector((point['x'], -point['z'], point['y']))


def to_blender_xyz(x, y, z):
    return Vector((x, -z, y))


def quat_rotate(q, v):
    u = Vector((q['x'], q['y'], q['z']))
    w = q['w']
    t = 2 * u.cross(v)
    return v + w * t + u.cross(t)


def make_material(name, color, roughness=0.5, metallic=0.0, alpha=1.0,
                  emission=None, emission_strength=0.0, transmission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    linear = srgb(color)
    bsdf.inputs['Base Color'].default_value = (linear[0], linear[1], linear[2], 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
        mat.blend_method = 'BLEND'
    if transmission > 0:
        for key in ('Transmission Weight', 'Transmission'):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = transmission
                break
    if emission is not None:
        for key in ('Emission Color', 'Emission'):
            if key in bsdf.inputs:
                glow = srgb(emission)
                bsdf.inputs[key].default_value = (glow[0], glow[1], glow[2], 1.0)
                break
        if 'Emission Strength' in bsdf.inputs:
            bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat


def link_object(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def mesh_object(name, verts, faces, material=None, color_attr=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    if color_attr is not None:
        attribute = mesh.color_attributes.new(name='Col', type='FLOAT_COLOR', domain='POINT')
        for index, color in enumerate(color_attr):
            attribute.data[index].color = (color[0], color[1], color[2], 1.0)
    obj = bpy.data.objects.new(name, mesh)
    if material is not None:
        mesh.materials.append(material)
    return link_object(obj)


def set_vertex_color_material(material):
    nodes = material.node_tree.nodes
    vertex_color = nodes.new('ShaderNodeVertexColor')
    vertex_color.layer_name = 'Col'
    bsdf = nodes.get('Principled BSDF')
    material.node_tree.links.new(vertex_color.outputs['Color'], bsdf.inputs['Base Color'])


# ------------------------------------------------------------------ geometry

def build_terrain(bundle):
    terrain = bundle['terrain']
    resolution = terrain['resolution']
    size = terrain['sizeM']
    step = size / (resolution - 1)
    heights = terrain['heights']
    biomes = terrain['biomes']
    waters = terrain['waters']
    half = size / 2

    verts = []
    colors = []
    for iz in range(resolution):
        for ix in range(resolution):
            index = iz * resolution + ix
            h = heights[index]
            verts.append((-half + ix * step, half - iz * step, h))
            color = srgb(BIOME_COLORS[max(0, min(len(BIOME_COLORS) - 1, biomes[index]))])
            if h < waters[index] - 0.5:
                depth = min(1.0, (waters[index] - h) / 120.0)
                color = tuple(c * (1 - 0.55 * depth) for c in srgb(BIOME_COLORS[0]))
            variation = 0.92 + 0.12 * math.sin(ix * 0.7) * math.cos(iz * 0.9)
            colors.append(tuple(min(1.0, c * variation) for c in color))

    faces = []
    for iz in range(resolution - 1):
        for ix in range(resolution - 1):
            a = iz * resolution + ix
            b = a + 1
            c = a + resolution
            d = c + 1
            # Y decreases with iz, so this winding keeps normals up.
            faces.append((a, c, b))
            faces.append((b, c, d))

    mat = make_material('Terrain', (0.4, 0.5, 0.3), roughness=0.92)
    set_vertex_color_material(mat)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get('Principled BSDF')
    texcoord = nodes.new('ShaderNodeTexCoord')

    # Two scales of procedural bump: metre-scale grain over slower undulation.
    noise_fine = nodes.new('ShaderNodeTexNoise')
    noise_fine.inputs['Scale'].default_value = 1.6
    noise_fine.inputs['Detail'].default_value = 8.0
    noise_fine.inputs['Roughness'].default_value = 0.62
    links.new(texcoord.outputs['Object'], noise_fine.inputs['Vector'])
    bump_fine = nodes.new('ShaderNodeBump')
    bump_fine.inputs['Strength'].default_value = 0.35
    bump_fine.inputs['Distance'].default_value = 0.6
    links.new(noise_fine.outputs['Fac'], bump_fine.inputs['Height'])

    noise_mid = nodes.new('ShaderNodeTexNoise')
    noise_mid.inputs['Scale'].default_value = 0.06
    noise_mid.inputs['Detail'].default_value = 5.0
    links.new(texcoord.outputs['Object'], noise_mid.inputs['Vector'])
    bump_mid = nodes.new('ShaderNodeBump')
    bump_mid.inputs['Strength'].default_value = 0.22
    bump_mid.inputs['Distance'].default_value = 4.0
    links.new(noise_mid.outputs['Fac'], bump_mid.inputs['Height'])
    links.new(bump_fine.outputs['Normal'], bump_mid.inputs['Normal'])
    links.new(bump_mid.outputs['Normal'], bsdf.inputs['Normal'])

    # Roughness breakup so the sun catches different patches.
    roughness = nodes.new('ShaderNodeMapRange')
    roughness.inputs['From Min'].default_value = 0.0
    roughness.inputs['From Max'].default_value = 1.0
    roughness.inputs['To Min'].default_value = 0.78
    roughness.inputs['To Max'].default_value = 0.98
    links.new(noise_mid.outputs['Fac'], roughness.inputs['Value'])
    links.new(roughness.outputs['Result'], bsdf.inputs['Roughness'])

    return mesh_object('Terrain', verts, faces, mat, colors)


def build_water(bundle, engine='cycles'):
    terrain = bundle['terrain']
    resolution = terrain['resolution']
    size = terrain['sizeM']
    step = size / (resolution - 1)
    heights = terrain['heights']
    waters = terrain['waters']
    half = size / 2

    positions = {}
    verts = []
    faces = []

    def vertex(ix, iz):
        key = iz * resolution + ix
        if key not in positions:
            positions[key] = len(verts)
            verts.append((-half + ix * step, half - iz * step, waters[key]))
        return positions[key]

    for iz in range(resolution - 1):
        for ix in range(resolution - 1):
            corners = [
                heights[iz * resolution + ix],
                heights[iz * resolution + ix + 1],
                heights[(iz + 1) * resolution + ix],
                heights[(iz + 1) * resolution + ix + 1],
            ]
            water = waters[iz * resolution + ix]
            if not any(corner < water for corner in corners):
                continue
            a = vertex(ix, iz)
            b = vertex(ix + 1, iz)
            c = vertex(ix + 1, iz + 1)
            d = vertex(ix, iz + 1)
            faces.append((a, d, b))
            faces.append((b, d, c))

    if not faces:
        return None
    mat = make_material('Water', (0.08, 0.30, 0.38), roughness=0.08, metallic=0.1,
                        transmission=0.0 if engine == 'eevee' else 0.35)
    nodes = mat.node_tree.nodes
    texcoord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.5
    noise.inputs['Detail'].default_value = 4.0
    mat.node_tree.links.new(texcoord.outputs['Object'], noise.inputs['Vector'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.12
    bump.inputs['Distance'].default_value = 0.4
    mat.node_tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    mat.node_tree.links.new(bump.outputs['Normal'], nodes.get('Principled BSDF').inputs['Normal'])
    return mesh_object('Water', verts, faces, mat)


def build_trees(bundle):
    trees = bundle['trees']
    by_kind = {0: [], 1: []}
    for tree in trees:
        by_kind[tree['k']].append(tree)

    objects = []
    for kind, entries in by_kind.items():
        if not entries:
            continue
        verts = []
        faces = []
        if kind == 0:  # conifer: 6-sided cone
            segments = 6
            for tree in entries:
                base = len(verts)
                height = 16.0 * tree['s']
                radius = 4.0 * tree['s']
                for i in range(segments):
                    angle = (i / segments) * math.tau
                    verts.append((tree['x'] + math.cos(angle) * radius,
                                  -tree['z'] + math.sin(angle) * radius,
                                  tree['y']))
                apex = len(verts)
                verts.append((tree['x'], -tree['z'], tree['y'] + height))
                for i in range(segments):
                    faces.append((base + i, base + (i + 1) % segments, apex))
        else:  # broadleaf: octahedron
            for tree in entries:
                base = len(verts)
                cx, cy, cz = tree['x'], -tree['z'], tree['y'] + 6.0 * tree['s']
                r = 5.0 * tree['s']
                verts.extend([
                    (cx - r, cy, cz), (cx + r, cy, cz),
                    (cx, cy - r, cz), (cx, cy + r, cz),
                    (cx, cy, cz - r * 0.8), (cx, cy, cz + r * 1.2),
                ])
                faces.extend([
                    (base, base + 2, base + 4), (base + 2, base + 1, base + 4),
                    (base + 1, base + 3, base + 4), (base + 3, base, base + 4),
                    (base + 2, base, base + 5), (base + 1, base + 2, base + 5),
                    (base + 3, base + 1, base + 5), (base, base + 3, base + 5),
                ])
        color = (0.13, 0.27, 0.12) if kind == 0 else (0.22, 0.38, 0.16)
        mat = make_material('Trees', color, roughness=0.9)
        objects.append(mesh_object(f'Trees_{kind}', verts, faces, mat))
    return objects


def cloud_texture():
    size = 256
    image = bpy.data.images.new('CloudPuff', size, size, alpha=True)
    pixels = [0.0] * (size * size * 4)
    for y in range(size):
        for x in range(size):
            dx = (x - size / 2) / (size / 2)
            dy = (y - size / 2) / (size / 2)
            falloff = max(0.0, 1.0 - math.hypot(dx, dy))
            alpha = falloff * falloff
            index = (y * size + x) * 4
            pixels[index] = pixels[index + 1] = pixels[index + 2] = 1.0
            pixels[index + 3] = alpha
    image.pixels = pixels
    image.pack()
    return image


def build_clouds(bundle, camera):
    """Camera-facing alpha billboards, like the in-game sprite clouds."""
    texture = cloud_texture()
    layer_materials = {}
    objects = []
    camera_position = camera.matrix_world.translation
    terrain = bundle['terrain']
    resolution = terrain['resolution']
    size = terrain['sizeM']

    def ground_at(x, z):
        ix = int(round((x + size / 2) / size * (resolution - 1)))
        iz = int(round((z + size / 2) / size * (resolution - 1)))
        if ix < 0 or iz < 0 or ix >= resolution or iz >= resolution:
            return -200.0
        return terrain['heights'][iz * resolution + ix]

    for index, cloud in enumerate(bundle['clouds']):
        if cloud['y'] < ground_at(cloud['x'], cloud['z']) + 40:
            continue
        layer = cloud['layer']
        if layer not in layer_materials:
            mat = bpy.data.materials.new(f'Cloud_{layer}')
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            bsdf = nodes.get('Principled BSDF')
            image_node = nodes.new('ShaderNodeTexImage')
            image_node.image = texture
            bsdf.inputs['Roughness'].default_value = 1.0
            alpha = 0.4 if layer != 'cirrus' else 0.22
            opacity = nodes.new('ShaderNodeMath')
            opacity.operation = 'MULTIPLY'
            opacity.inputs[1].default_value = alpha
            mat.node_tree.links.new(image_node.outputs['Alpha'], opacity.inputs[0])
            mat.node_tree.links.new(opacity.outputs[0], bsdf.inputs['Alpha'])
            mat.blend_method = 'BLEND'
            if hasattr(mat, 'shadow_method'):
                mat.shadow_method = 'NONE'
            if hasattr(mat, 'show_transparent_back'):
                mat.show_transparent_back = False
            layer_materials[layer] = mat
        bpy.ops.mesh.primitive_plane_add(size=2, location=(cloud['x'], -cloud['z'], cloud['y']))
        obj = bpy.context.object
        obj.name = f'Cloud_{index}'
        obj.scale = (cloud['s'] * 2.6, cloud['s'] * 1.1, 1.0)
        direction = camera_position - obj.location
        obj.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
        obj.data.materials.append(layer_materials[layer])
        objects.append(obj)
    return objects


def build_streams(bundle):
    objects = []
    mat = make_material('Stream', (0.05, 0.2, 0.28), roughness=0.1, transmission=0.2)
    for index, stream in enumerate(bundle['streams']):
        curve = bpy.data.curves.new(f'Stream_{index}', 'CURVE')
        curve.dimensions = '3D'
        curve.bevel_depth = 5.0
        curve.bevel_resolution = 1
        spline = curve.splines.new('POLY')
        spline.points.add(len(stream) - 1)
        for i, (x, y, z) in enumerate(stream):
            spline.points[i].co = (x, -z, y, 1.0)
        obj = bpy.data.objects.new(f'Stream_{index}', curve)
        curve.materials.append(mat)
        objects.append(link_object(obj))
    return objects


def build_hangar(bundle):
    site = bundle['sites']['airport']
    ship_length = bundle['ship']['lengthM']
    ship_diameter = bundle['ship']['diameterM']
    x, z, ground = site['x'], site['z'], site['groundM']

    hangar_length = max(ship_length * 1.4, 120.0)
    hangar_width = max(ship_diameter * 2.8, 70.0)
    hangar_height = max(ship_diameter * 2.3, 50.0)
    center_x = x - hangar_length / 2 - 60.0

    concrete = make_material('Concrete', (0.42, 0.44, 0.45), roughness=0.85)
    dark = make_material('DarkConcrete', (0.34, 0.35, 0.37), roughness=0.9)
    metal = make_material('HangarMetal', (0.55, 0.57, 0.58), roughness=0.55, metallic=0.35)
    glass = make_material('Glass', (0.03, 0.10, 0.16), roughness=0.1, metallic=0.5,
                          emission=(0.3, 0.7, 1.0), emission_strength=1.2)

    # Apron.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + 130, -z, ground + 0.2))
    apron = bpy.context.object
    apron.scale = (760, 520, 0.4)
    apron.data.materials.append(dark)

    # Hangar floor.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(center_x, -z, ground + 1))
    floor = bpy.context.object
    floor.scale = (hangar_length + 20, hangar_width + 20, 2)
    floor.data.materials.append(concrete)

    # Arched shell: half cylinder along X, spanning Y, opening downward.
    segments = 24
    verts = []
    faces = []
    x0 = center_x - hangar_length / 2
    x1 = center_x + hangar_length / 2
    radius = hangar_width / 2
    for i in range(segments + 1):
        angle = math.pi * i / segments
        y = math.cos(angle) * radius
        z_off = math.sin(angle) * hangar_height
        verts.append((x0, -z + y, ground + z_off))
        verts.append((x1, -z + y, ground + z_off))
    for i in range(segments):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    mesh_object('HangarShell', verts, faces, metal)

    # Back wall.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x0, -z, ground + hangar_height / 2))
    wall = bpy.context.object
    wall.scale = (2, hangar_width, hangar_height)
    wall.data.materials.append(concrete)

    # Door-frame ribs at the open end.
    for i in range(0, segments + 1, 4):
        angle = math.pi * i / segments
        y = math.cos(angle) * radius
        z_off = math.sin(angle) * hangar_height
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x1, -z + y, ground + z_off))
        rib = bpy.context.object
        rib.scale = (3, 3, 3)
        rib.rotation_euler = (0, -angle, 0)
        rib.data.materials.append(concrete)

    # Control tower.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + 90, -(z - 170), ground + 13))
    tower_base = bpy.context.object
    tower_base.scale = (18, 18, 26)
    tower_base.data.materials.append(concrete)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + 90, -(z - 170), ground + 30))
    cab = bpy.context.object
    cab.scale = (22, 22, 8)
    cab.data.materials.append(glass)

    # Windsock.
    bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=24, location=(x + 190, -(z - 120), ground + 12))
    bpy.context.object.data.materials.append(concrete)
    bpy.ops.mesh.primitive_cone_add(radius1=2.2, radius2=0.6, depth=9,
                                   location=(x + 196, -(z - 120), ground + 22))
    sock = bpy.context.object
    sock.rotation_euler = (0, math.pi / 2, 0)
    sock.data.materials.append(make_material('Windsock', (0.85, 0.35, 0.18), roughness=0.8))


def build_mooring_tower(bundle):
    site = bundle['sites']['tower']
    x, z, ground = site['x'], site['z'], site['groundM']
    stone = make_material('TowerStone', (0.68, 0.65, 0.58), roughness=0.8)
    trim = make_material('TowerTrim', (0.48, 0.46, 0.40), roughness=0.7)
    mast_mat = make_material('Mast', (0.75, 0.78, 0.80), roughness=0.4, metallic=0.5)
    beacon_mat = make_material('Beacon', (0.3, 1.0, 0.5), roughness=0.4,
                               emission=(0.2, 1.0, 0.4), emission_strength=3.0)

    levels = [(92, 56), (70, 50), (52, 48), (36, 46), (24, 42), (15, 40), (9, 38)]
    y = ground
    for width, height in levels:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -z, y + height / 2))
        box = bpy.context.object
        box.scale = (width, width, height)
        box.data.materials.append(stone)
        y += height
    bpy.ops.mesh.primitive_cylinder_add(radius=1.8, depth=34, location=(x, -z, y + 17))
    bpy.context.object.data.materials.append(mast_mat)
    bpy.ops.mesh.primitive_cone_add(radius1=7, radius2=0, depth=12, location=(x, -z, y + 34))
    bpy.context.object.data.materials.append(beacon_mat)


# --------------------------------------------------------------- the airship

def build_airship(bundle):
    design = bundle['design']
    length = bundle['ship']['lengthM']
    diameter = bundle['ship']['diameterM']
    position = to_blender(bundle['ship']['position'])
    orientation = bundle['ship']['orientation']
    q = Quaternion((orientation['w'], orientation['x'], orientation['y'], orientation['z']))
    rotation = THREE_TO_BLENDER.to_3x3() @ q.to_matrix()

    hull_mat = make_material('Hull', (0.75, 0.81, 0.86), roughness=0.62, metallic=0.05)
    accent_mat = make_material('Accent', (0.15, 0.65, 0.85), roughness=0.3, metallic=0.4,
                              emission=(0.05, 0.3, 0.4), emission_strength=0.5)
    dark_mat = make_material('Gondola', (0.05, 0.08, 0.11), roughness=0.4, metallic=0.6)
    glass_mat = make_material('Windows', (0.02, 0.08, 0.12), roughness=0.1, metallic=0.4,
                              emission=(0.5, 0.75, 0.9), emission_strength=1.5)

    parts = []

    def add_sphere(name, location, scale, material, segments=48, rings=24):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings,
                                            radius=1.0, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.scale = scale
        obj.data.materials.append(material)
        bpy.ops.object.shade_smooth()
        parts.append(obj)
        return obj

    # Hull (prolate spheroid along +x).
    add_sphere('Hull', (0, 0, 0), (length / 2, diameter / 2, diameter / 2), hull_mat)

    # Gondola and windows.
    gondola_width = max(0.32 * diameter, 2.5)
    gondola_length = max(0.12 * length, 8.0)
    radius = gondola_width / 2
    add_sphere('Gondola', (0.18 * length, -0.42 * diameter, 0),
               (gondola_length / 2 + radius, gondola_width * 0.30, radius),
               dark_mat, segments=32, rings=16)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.18 * length, -0.42 * diameter + gondola_width * 0.12, 0))
    windows = bpy.context.object
    windows.scale = (gondola_length * 0.85, gondola_width * 0.1, gondola_width * 0.55)
    windows.data.materials.append(glass_mat)
    parts.append(windows)

    # Fins: trapezoid prisms, four around the tail.
    fin_height = math.sqrt(max(design.get('finArea', 200) / 4, 1) * 1.2)
    root = min(length * 0.18, fin_height * 1.15)
    tip = root * 0.55
    depth = max(0.12, diameter * 0.008)
    for i in range(4):
        angle = i * math.pi / 2
        verts = []
        faces = []
        profile = [(0, 0), (root, 0), (tip, fin_height), (0, fin_height * 0.95)]
        for side in (0, 1):
            for px, py in profile:
                verts.append((px, py, side * depth))
        faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        mesh = bpy.data.meshes.new(f'Fin_{i}')
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(f'Fin_{i}', mesh)
        obj.data.materials.append(hull_mat)
        obj.location = (-length * 0.43, 0, 0)
        obj.rotation_euler = (angle, 0, 0)
        link_object(obj)
        parts.append(obj)

    # Engine pods and propellers.
    pairs = max(1, design.get('engineCount', 2) // 2)
    pods = []
    for i in range(pairs):
        spread = (i - (pairs - 1) / 2) * length * 0.18 if pairs > 1 else 0
        for side in (-1, 1):
            pods.append(Vector((length * 0.02 + spread, -diameter * 0.26, side * diameter * 0.36)))
    if design.get('engineCount', 2) % 2 == 1:
        pods.append(Vector((-length * 0.28, -diameter * 0.16, 0)))
    for index, pod_position in enumerate(pods):
        bpy.ops.mesh.primitive_cylinder_add(radius=diameter * 0.035, depth=length * 0.045,
                                           location=pod_position, rotation=(0, math.pi / 2, 0))
        pod = bpy.context.object
        pod.data.materials.append(dark_mat)
        parts.append(pod)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=diameter * 0.014, location=pod_position + Vector((-length * 0.024, 0, 0)))
        hub = bpy.context.object
        hub.data.materials.append(accent_mat)
        parts.append(hub)
        for blade in range(2):
            bpy.ops.mesh.primitive_cube_add(
                size=1,
                location=pod_position + Vector((-length * 0.03, 0, 0)),
            )
            prop = bpy.context.object
            prop.scale = (diameter * 0.003, max(1.0, design.get('propDiameter', 4) * 0.45), 0.15)
            prop.rotation_euler = (blade * math.pi / 2, 0, 0)
            prop.data.materials.append(hull_mat)
            parts.append(prop)

    # Join every part, then apply the converted pose.
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ship = bpy.context.object
    ship.name = 'Airship'
    transform = Matrix.Translation(position) @ rotation.to_4x4()
    ship.matrix_world = transform @ ship.matrix_world
    return ship


# ---------------------------------------------------------------------- scene

def setup_world():
    world = bpy.data.worlds.new('Sky')
    world.use_nodes = True
    bpy.context.scene.world = world
    nodes = world.node_tree.nodes
    background = nodes.get('Background')
    # Simple altitude gradient (matches the app's blue-sky identity better
    # than a low-sun Nishita sky, which graded warm).
    texcoord = nodes.new('ShaderNodeTexCoord')
    separate = nodes.new('ShaderNodeSeparateXYZ')
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.02
    ramp.color_ramp.elements[0].color = (*srgb((0.82, 0.90, 0.97)), 1.0)
    ramp.color_ramp.elements[1].position = 0.22
    ramp.color_ramp.elements[1].color = (*srgb((0.30, 0.55, 0.88)), 1.0)
    world.node_tree.links.new(texcoord.outputs['Generated'], separate.inputs[0])
    world.node_tree.links.new(separate.outputs['Z'], ramp.inputs['Fac'])
    world.node_tree.links.new(ramp.outputs['Color'], background.inputs['Color'])
    background.inputs['Strength'].default_value = 0.9

    sun_data = bpy.data.lights.new('Sun', 'SUN')
    sun_data.energy = 4.0
    sun_data.angle = math.radians(1.5)
    sun = bpy.data.objects.new('Sun', sun_data)
    azimuth = math.radians(30)
    elevation = math.radians(38)
    to_sun = Vector((
        math.cos(elevation) * math.cos(azimuth),
        math.cos(elevation) * math.sin(azimuth),
        math.sin(elevation),
    ))
    sun.rotation_euler = (-to_sun).to_track_quat('-Z', 'Y').to_euler()
    link_object(sun)


def setup_camera(bundle):
    camera_data = bpy.data.cameras.new('Camera')
    camera_data.sensor_fit = 'VERTICAL'
    camera_data.angle = math.radians(bundle['camera'].get('fovDeg', 55))
    camera_data.clip_end = 60_000
    camera = bpy.data.objects.new('Camera', camera_data)
    link_object(camera)
    bpy.context.scene.camera = camera

    position = to_blender(bundle['camera']['position'])
    q = bundle['camera']['quaternion']
    forward = quat_rotate(q, Vector((0, 0, -1)))
    up = quat_rotate(q, Vector((0, 1, 0)))
    # three -> blender direction conversion
    forward = Vector((forward.x, -forward.z, forward.y)).normalized()
    up = Vector((up.x, -up.z, up.y)).normalized()
    right = forward.cross(up).normalized()
    true_up = right.cross(forward)
    rotation = Matrix((right, true_up, -forward)).transposed()
    camera.matrix_world = Matrix.Translation(position) @ rotation.to_4x4()
    return camera


def setup_render(args):
    scene = bpy.context.scene
    if args.engine == 'eevee':
        scene.render.engine = 'BLENDER_EEVEE'
        # Headless software GL silently produces blank frames above roughly
        # 30M TAA sample-pixels (observed: 1280x720x64 blank, 1280x720x32
        # fine). Cap the sample count rather than emit a white image.
        budget = 30_000_000
        capped = max(8, budget // max(1, args.width * args.height))
        samples = min(args.samples, capped)
        if samples != args.samples:
            print(
                f'[render] capping EEVEE samples {args.samples} -> {samples} '
                f'for {args.width}x{args.height}'
            )
        scene.eevee.taa_render_samples = samples
        for attribute, value in (('use_gtao', True), ('use_bloom', True),
                                 ('use_soft_shadows', True), ('use_ssr', True),
                                 ('use_shadow_high_bitdepth', True)):
            if hasattr(scene.eevee, attribute):
                setattr(scene.eevee, attribute, value)
    else:
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = args.samples
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.cycles.transmission_bounces = 4
        scene.cycles.volume_bounces = 0
        scene.cycles.use_persistent_data = False
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.fps = args.fps
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.0
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except TypeError:
        try:
            scene.view_settings.look = 'AgX - Medium High Contrast'
        except TypeError:
            pass

    # Aerial perspective from the mist pass (Cycles only: EEVEE's mist
    # output is not reliable, so its composite is skipped).
    if args.engine == 'cycles':
        setup_haze(scene)


def setup_haze(scene):
    scene.view_layers[0].use_pass_mist = True
    scene.world.mist_settings.start = 1500
    scene.world.mist_settings.depth = 25_000
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    render_layers = tree.nodes.new('CompositorNodeRLayers')
    multiply = tree.nodes.new('CompositorNodeMath')
    multiply.operation = 'MULTIPLY'
    multiply.inputs[1].default_value = 0.28
    mix = tree.nodes.new('CompositorNodeMixRGB')
    mix.inputs[2].default_value = (0.62, 0.72, 0.82, 1.0)
    composite = tree.nodes.new('CompositorNodeComposite')
    tree.links.new(render_layers.outputs['Mist'], multiply.inputs[0])
    tree.links.new(render_layers.outputs['Image'], mix.inputs[1])
    tree.links.new(multiply.outputs[0], mix.inputs['Fac'])
    tree.links.new(mix.outputs['Image'], composite.inputs['Image'])


def animate(args, camera, ship, clouds, fps):
    """Slow eased orbit around the ship with a gentle push-in and drifting clouds."""
    ship_position = ship.matrix_world.translation.copy()
    camera_position = camera.matrix_world.translation.copy()
    offset = camera_position - ship_position
    start_angle = -0.22
    total_frames = args.frames
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames
    os.makedirs(args.frames_dir, exist_ok=True)
    scene.render.filepath = os.path.join(args.frames_dir, 'frame_')
    for frame in range(1, total_frames + 1):
        t = (frame - 1) / max(1, total_frames - 1)
        eased = t * t * (3 - 2 * t)
        angle = start_angle + eased * 0.44
        radius_factor = 1.0 - 0.08 * math.sin(math.pi * t)
        rotated = Matrix.Rotation(angle, 4, 'Z') @ offset
        new_position = ship_position + rotated * radius_factor
        direction = (ship_position - new_position).normalized()
        rotation = direction.to_track_quat('-Z', 'Y')
        camera.matrix_world = Matrix.Translation(new_position) @ rotation.to_matrix().to_4x4()
        for cloud in clouds:
            direction = new_position - cloud.location
            cloud.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
        scene.frame_set(frame)
        scene.render.filepath = os.path.join(args.frames_dir, f'frame_{frame:04d}.png')
        bpy.ops.render.render(write_still=True)


def main():
    args = parse_args()
    bundle = json.loads(open(args.bundle, 'r').read())

    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_world()
    camera = setup_camera(bundle)

    build_terrain(bundle)
    build_water(bundle, args.engine)
    build_streams(bundle)
    build_trees(bundle)
    clouds = [] if args.no_clouds else build_clouds(bundle, camera)
    build_hangar(bundle)
    build_mooring_tower(bundle)
    ship = build_airship(bundle)

    setup_render(args)
    if args.animate:
        animate(args, camera, ship, clouds, args.fps)
    else:
        bpy.context.scene.render.filepath = args.out
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
