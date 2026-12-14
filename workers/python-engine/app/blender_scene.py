"""Context-aware procedural 3D story renderer for Blender background mode.

Usage:
  blender -b --python app/blender_scene.py -- --output /data/jobs/demo.mp4 --duration 12 --title "The Lost Key"

This is an original, deterministic 3D scene generator. It does not call hosted
image/video generation APIs. Blender must be installed on the worker.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--duration", type=float, default=12.0)
    parser.add_argument("--title", default="IVTECH STORY")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--resolution-percentage", type=int, default=100, choices=[20, 25, 50, 75, 100])
    parser.add_argument("--story-json", default="")
    return parser.parse_args(argv)


def material(name, color, metallic=0.0, roughness=0.65, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        # Blender 3.x exposed the Principled BSDF emission socket as "Emission";
        # Blender 4.x renamed it to "Emission Color". Support both package versions.
        emission_socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if emission_socket is not None:
            emission_socket.default_value = (*color, 1.0)
        strength_socket = bsdf.inputs.get("Emission Strength")
        if strength_socket is not None:
            strength_socket.default_value = emission
    return mat


def uv_sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def cylinder_between(name, a, b, radius, mat):
    a, b = Vector(a), Vector(b)
    direction = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=direction.length,
                                        location=(a + b) / 2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    bevel = obj.modifiers.new("Soft edges", "BEVEL")
    bevel.width = radius * 0.35
    bevel.segments = 2
    return obj


def key_rotation(obj, frame, rotation):
    obj.rotation_euler = rotation
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def build_character(prefix, x, body_mat, joint_mat):
    # Reusable stylized 3D stick figure with readable face details and articulated limbs.
    root = bpy.data.objects.new(prefix + "_root", None)
    bpy.context.collection.objects.link(root)
    parts = []

    def parent(obj):
        obj.parent = root
        parts.append(obj)
        return obj

    parent(uv_sphere(prefix + "_head", (x, 0, 2.35), (0.34, 0.34, 0.38), body_mat))
    parent(cylinder_between(prefix + "_neck", (x, 0, 1.98), (x, 0, 2.12), 0.095, joint_mat))
    parent(cylinder_between(prefix + "_torso", (x, 0, 1.15), (x, 0, 2.02), 0.105, body_mat))
    parent(uv_sphere(prefix + "_hip", (x, 0, 1.12), (0.18, 0.14, 0.16), joint_mat))

    # Face points toward the portrait camera at y=-. Layered eyes, brows and mouth
    # make expressions readable even in a small mobile frame.
    parent(uv_sphere(prefix + "_eyeL", (x - 0.12, -0.292, 2.42), (0.052, 0.027, 0.062), joint_mat))
    parent(uv_sphere(prefix + "_eyeR", (x + 0.12, -0.292, 2.42), (0.052, 0.027, 0.062), joint_mat))
    brow_l = parent(cylinder_between(prefix + "_browL", (x - 0.19, -0.315, 2.535), (x - 0.055, -0.315, 2.56), 0.026, joint_mat))
    brow_r = parent(cylinder_between(prefix + "_browR", (x + 0.055, -0.315, 2.56), (x + 0.19, -0.315, 2.535), 0.026, joint_mat))
    mouth = parent(uv_sphere(prefix + "_mouth", (x, -0.316, 2.245), (0.085, 0.025, 0.025), joint_mat))
    mouth["face_feature"] = "mouth"
    brow_l["face_feature"] = "brow"
    brow_r["face_feature"] = "brow"

    # A small chest badge gives each character a stable visual focal point.
    parent(uv_sphere(prefix + "_chest_badge", (x, -0.112, 1.76), (0.075, 0.025, 0.11), joint_mat))

    limbs = {}
    limbs["armL"] = parent(cylinder_between(prefix + "_armL", (x - .12, 0, 1.94), (x - .48, 0, 1.48), .075, body_mat))
    limbs["armR"] = parent(cylinder_between(prefix + "_armR", (x + .12, 0, 1.94), (x + .48, 0, 1.48), .075, body_mat))
    parent(uv_sphere(prefix + "_handL", (x - .48, 0, 1.48), (.12, .12, .12), joint_mat))
    parent(uv_sphere(prefix + "_handR", (x + .48, 0, 1.48), (.12, .12, .12), joint_mat))
    limbs["legL"] = parent(cylinder_between(prefix + "_legL", (x - .10, 0, 1.08), (x - .18, 0, .18), .085, body_mat))
    limbs["legR"] = parent(cylinder_between(prefix + "_legR", (x + .10, 0, 1.08), (x + .18, 0, .18), .085, body_mat))
    parent(uv_sphere(prefix + "_footL", (x - .18, -.08, .12), (.20, .27, .11), joint_mat))
    parent(uv_sphere(prefix + "_footR", (x + .18, -.08, .12), (.20, .27, .11), joint_mat))
    return root, limbs, parts


def animate_expression(prefix: str, action: str, frame: int):
    """Key a simple readable facial expression for the current story beat."""
    words = action.lower()
    mouth = bpy.data.objects.get(prefix + "_mouth")
    brow_l = bpy.data.objects.get(prefix + "_browL")
    brow_r = bpy.data.objects.get(prefix + "_browR")
    if not mouth:
        return
    surprised = any(word in words for word in ("shock", "surprise", "terkejut", "kaget", "reveal", "muncul"))
    worried = any(word in words for word in ("fear", "scared", "takut", "cemas", "danger", "bahaya"))
    happy = any(word in words for word in ("happy", "smile", "senang", "tertawa", "laugh", "menang"))
    mouth.scale = (0.06, 0.035, 0.075) if surprised else (0.08, 0.025, 0.012) if happy else (0.075, 0.025, 0.04) if worried else (0.085, 0.025, 0.025)
    mouth.keyframe_insert(data_path="scale", frame=frame)
    if brow_l and brow_r:
        tilt = 0.18 if surprised or worried else -0.12 if happy else 0.0
        brow_l.rotation_mode = "XYZ"
        brow_r.rotation_mode = "XYZ"
        brow_l.rotation_euler.y = tilt
        brow_r.rotation_euler.y = -tilt
        brow_l.keyframe_insert(data_path="rotation_euler", frame=frame)
        brow_r.keyframe_insert(data_path="rotation_euler", frame=frame)


def add_text(body, location, size, mat, name):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.extrude = 0.002
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.data.materials.append(mat)
    return obj


def _scene_prop_objects(text: str, index: int, dark, cyan):
    """Create a small story-relevant set piece from scene keywords."""
    words = text.lower()
    objects = []
    x = 2.35 if index % 2 == 0 else -2.35
    y = 1.15

    def cube(name, location, scale, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.scale = scale
        obj.data.materials.append(mat)
        bevel = obj.modifiers.new("Soft story prop edges", "BEVEL")
        bevel.width = 0.08
        bevel.segments = 2
        objects.append(obj)
        return obj

    def cone(name, location, radius, depth, mat, vertices=8):
        bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=0.0, depth=depth, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.data.materials.append(mat)
        objects.append(obj)
        return obj

    if any(word in words for word in ("house", "home", "rumah", "village", "desa")):
        cube(f"StoryHouse_{index}", (x, y, 0.75), (1.35, 0.8, 1.5), dark)
        cone(f"StoryRoof_{index}", (x, y, 1.75), 1.0, 0.9, cyan, 4)
    elif any(word in words for word in ("car", "vehicle", "mobil", "bus", "truck", "kendaraan")):
        cube(f"StoryVehicle_{index}", (x, y, 0.58), (1.55, 0.72, 0.58), cyan)
        for wheel_x in (x - 0.48, x + 0.48):
            for wheel_y in (y - 0.4, y + 0.4):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.07, location=(wheel_x, wheel_y, 0.23), rotation=(math.radians(90), 0, 0))
                wheel = bpy.context.object
                wheel.name = f"StoryWheel_{index}"
                wheel.data.materials.append(dark)
                objects.append(wheel)
    elif any(word in words for word in ("tree", "forest", "jungle", "pohon", "hutan")):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.16, depth=1.4, location=(x, y, 0.72))
        trunk = bpy.context.object
        trunk.name = f"StoryTreeTrunk_{index}"
        trunk.data.materials.append(dark)
        objects.append(trunk)
        objects.append(uv_sphere(f"StoryTreeCanopy_{index}", (x, y, 1.75), (0.72, 0.62, 0.78), cyan))
    elif any(word in words for word in ("pyramid", "temple", "candi", "piramida", "monument", "monumen")):
        cube(f"StoryMonumentBase_{index}", (x, y, 0.38), (1.55, 1.0, 0.7), dark)
        cone(f"StoryMonumentTop_{index}", (x, y, 1.3), 0.9, 1.5, cyan, 4)
    elif any(word in words for word in ("mountain", "volcano", "gunung", "mount")):
        cone(f"StoryMountain_{index}", (x, y, 1.1), 1.35, 2.3, dark, 6)
        cone(f"StoryPeak_{index}", (x, y, 1.95), 0.52, 0.75, cyan, 6)
    elif any(word in words for word in ("boat", "ship", "kapal", "perahu")):
        cube(f"StoryBoatHull_{index}", (x, y, 0.35), (1.7, 0.55, 0.35), dark)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.06, depth=1.7, location=(x, y, 1.15))
        mast = bpy.context.object
        mast.name = f"StoryBoatMast_{index}"
        mast.data.materials.append(cyan)
        objects.append(mast)
        cone(f"StoryBoatSail_{index}", (x + 0.28, y, 1.25), 0.62, 1.2, cyan, 3)
    elif any(word in words for word in ("fire", "flame", "api", "kebakaran")):
        fire_mat = material(f"StoryFire_{index}", (1.0, 0.22, 0.035), roughness=0.35, emission=2.0)
        objects.append(uv_sphere(f"StoryFireCore_{index}", (x, y, 0.8), (0.45, 0.45, 0.75), fire_mat))
        cone(f"StoryFireFlame_{index}", (x, y, 1.45), 0.42, 1.1, fire_mat, 8)
    return objects


def _key_scene_visibility(objects, start_frame: int, end_frame: int):
    for obj in objects:
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=1)
        obj.hide_render = False
        obj.keyframe_insert(data_path="hide_render", frame=start_frame)
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=end_frame + 1)




def build_cinematic_actor(prefix: str, x: float, body_mat, accent_mat, scale: float = 1.0):
    """Build a stylized human-like 3D actor with separately animated limbs."""
    root = bpy.data.objects.new(prefix + "_root", None)
    bpy.context.collection.objects.link(root)
    root.location.x = x
    limbs = {}

    def attach(obj):
        obj.parent = root
        return obj

    attach(uv_sphere(prefix + "_head", (0, 0, 2.28 * scale), (.27 * scale, .25 * scale, .31 * scale), accent_mat))
    attach(cylinder_between(prefix + "_torso", (0, 0, 1.12 * scale), (0, 0, 1.98 * scale), .22 * scale, body_mat))
    attach(uv_sphere(prefix + "_hip", (0, 0, 1.08 * scale), (.24 * scale, .18 * scale, .18 * scale), body_mat))
    limbs["armL"] = attach(cylinder_between(prefix + "_armL", (-.12 * scale, 0, 1.88 * scale), (-.48 * scale, 0, 1.35 * scale), .085 * scale, body_mat))
    limbs["armR"] = attach(cylinder_between(prefix + "_armR", (.12 * scale, 0, 1.88 * scale), (.48 * scale, 0, 1.35 * scale), .085 * scale, body_mat))
    limbs["legL"] = attach(cylinder_between(prefix + "_legL", (-.11 * scale, 0, 1.0 * scale), (-.2 * scale, 0, .16 * scale), .105 * scale, body_mat))
    limbs["legR"] = attach(cylinder_between(prefix + "_legR", (.11 * scale, 0, 1.0 * scale), (.2 * scale, 0, .16 * scale), .105 * scale, body_mat))
    attach(uv_sphere(prefix + "_handL", (-.48 * scale, 0, 1.35 * scale), (.11 * scale, .11 * scale, .11 * scale), accent_mat))
    attach(uv_sphere(prefix + "_handR", (.48 * scale, 0, 1.35 * scale), (.11 * scale, .11 * scale, .11 * scale), accent_mat))
    return root, limbs


def build_context_environment(profile: dict, dark, cyan, stone):
    """Create a recognizable environment from topic, region and story profile."""
    words = " ".join(str(profile.get(key, "")) for key in ("topic", "region", "environment")).lower()
    root = bpy.data.objects.new("ContextEnvironment_ROOT", None)
    bpy.context.collection.objects.link(root)
    objects = []

    def attach(obj):
        obj.parent = root
        objects.append(obj)
        return obj

    def cube(name, location, scale, mat, bevel=0.06):
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.scale = scale
        obj.data.materials.append(mat)
        if bevel:
            mod = obj.modifiers.new("Environment edge bevel", "BEVEL")
            mod.width = bevel
            mod.segments = 2
        return attach(obj)

    def cone(name, location, radius, depth, mat, vertices=12):
        bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=0.0, depth=depth, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.data.materials.append(mat)
        return attach(obj)

    def cylinder(name, location, radius, depth, mat, vertices=24):
        bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.data.materials.append(mat)
        return attach(obj)

    water_mat = material("Deep contextual water", (.018, .16, .22), roughness=.28)
    vegetation = material("Context vegetation", (.045, .22, .12), roughness=.9)
    warm_stone = material("Weathered regional stone", (.34, .30, .23), roughness=.92)
    profile["environment_objects"] = []

    if "mont saint-michel" in words or "normandy" in words or "tidal island" in words:
        # Tidal bay, rocky island, medieval abbey and a giant stone creature.
        cube("Tidal Bay Water", (0, 2.8, -.18), (14, 9, .18), water_mat, 0)
        cylinder("Mont Island Rock", (0, 2.0, .34), 2.0, .9, warm_stone, 12)
        cylinder("Abbey Lower Keep", (0, 2.0, 1.12), .72, 1.0, stone, 10)
        cube("Abbey Nave", (0, 2.0, 1.72), (1.25, .85, 1.2), warm_stone)
        cone("Abbey Spire", (0, 2.0, 2.75), .48, 1.7, stone, 8)
        for side in (-1, 1):
            cube("Abbey Tower", (side * .72, 2.0, 1.72), (.34, .42, 1.8), warm_stone)
            cone("Abbey Tower Roof", (side * .72, 2.0, 2.78), .28, .55, dark, 4)
        profile["environment_objects"].append("tidal island, rocky mound, medieval abbey, towers, surrounding sea")
    elif any(term in words for term in ("volcano", "eruption", "gunung", "ash plume")):
        cone("Volcanic Mountain", (0, 2.8, 1.0), 3.0, 3.6, warm_stone, 9)
        cone("Crater Rim", (0, 2.8, 2.55), .82, .75, dark, 10)
        for i in range(5):
            smoke = uv_sphere("Volcanic Ash Cloud", ((i - 2) * .38, 2.8, 3.1 + i * .23), (.48, .42, .55), dark)
            attach(smoke)
        profile["environment_objects"].append("volcanic mountain, crater rim, ash cloud")
    elif any(term in words for term in ("forest", "jungle", "hutan", "rainforest", "papua")):
        for i, x in enumerate((-3.0, -2.0, 2.0, 3.0)):
            cylinder("Forest Tree Trunk", (x, 2.7, 1.0), .18, 2.0, warm_stone, 10)
            attach(uv_sphere("Forest Canopy", (x, 2.7, 2.2), (.85, .72, .9), vegetation))
        profile["environment_objects"].append("layered forest trunks and canopy")
    elif any(term in words for term in ("island", "coast", "ocean", "sea", "pulau", "laut", "ship", "kapal")):
        cube("Ocean Surface", (0, 3.0, -.18), (14, 10, .18), water_mat, 0)
        cube("Ship Hull", (0, 2.4, .45), (2.8, .85, .55), warm_stone)
        cylinder("Ship Mast", (0, 2.4, 1.55), .075, 2.0, dark, 10)
        cone("Ship Sail", (.42, 2.4, 1.6), .78, 1.55, cyan, 3)
        profile["environment_objects"].append("open sea, ship hull, mast and sail")
    elif any(term in words for term in ("temple", "candi", "abbey", "castle", "fortress", "ancient")):
        cube("Ancient Monument Base", (0, 2.7, .38), (3.2, 1.5, .75), warm_stone)
        for level, width in enumerate((2.5, 1.9, 1.25)):
            cube("Monument Terrace", (0, 2.7, .85 + level * .55), (width, 1.2, .42), stone)
        cone("Monument Crown", (0, 2.7, 2.45), .72, .9, warm_stone, 8)
        profile["environment_objects"].append("layered monumental stone architecture")
    elif any(term in words for term in ("bali", "java", "jawa", "sumatra", "aceh", "kalimantan", "sulawesi", "maluku", "indonesia")):
        # Broad Indonesian regional set dressing; named province presets take priority above.
        for x in (-3.2, 3.2):
            cylinder("Tropical Palm Trunk", (x, 3.1, 1.0), .13, 2.0, warm_stone, 10)
            attach(uv_sphere("Tropical Palm Crown", (x, 3.1, 2.05), (.72, .55, .48), vegetation))
        cube("Rice Field Terrace", (0, 4.1, -.02), (7.5, 3.0, .12), vegetation, 0)
        cube("Vernacular Timber House", (0, 2.9, .92), (1.8, 1.25, 1.75), warm_stone)
        cone("Timber House Roof", (0, 2.9, 2.12), 1.25, .9, dark, 4)
        profile["environment_objects"].append("tropical Indonesian landscape, rice terrace, palms and vernacular house")
    else:
        # Neutral but story-specific stage, not the former portal/house preset.
        cube("Story Location Ground", (0, 2.8, -.14), (12, 8, .22), dark, 0)
        for x in (-3.4, 3.4):
            cube("Location Structure", (x, 3.2, .9), (1.3, .8, 1.8), warm_stone)
        profile["environment_objects"].append("location ground and contextual structures")

    water_context = (str(profile.get("topic", "")) + " " + str(profile.get("region", ""))).lower()
    water_scene = any(term in water_context for term in ("island", "coast", "ocean", "sea", "pulau", "laut", "ship", "kapal", "tidal bay"))
    if not water_scene:
        cube("Context Terrain Ground", (0, 2.8, -.18), (14, 10, .2), dark, 0)
    profile["environment_objects"] = list(dict.fromkeys(profile["environment_objects"]))
    return root, objects


def animate_story_action(actor, limbs, action: str, start_frame: int, middle_frame: int, end_frame: int):
    """Turn story verbs into distinct, readable full-body action beats."""
    words = action.lower()
    has = lambda *terms: any(term in words for term in terms)
    pushing = has("push", "pushing", "mendorong", "menggerakkan pulau", "moves the island", "move the island", "shove")
    running = has("run", "running", "lari", "flee", "escape", "berlari", "evacuate", "mengungsi", "chase", "mengejar")
    climbing = has("climb", "climbing", "memanjat", "naik")
    carrying = has("carry", "carrying", "angkat", "rescue", "menolong", "help", "bawa", "evacuate", "menggendong")
    rowing = has("row", "rowing", "mendayung", "paddle", "kayuh")
    reacting = has("shock", "terkejut", "surprise", "reveal", "muncul", "fear", "takut", "panic", "panik")
    falling = has("fall", "jatuh", "collapse", "terjatuh", "stumble")
    actor.rotation_euler = (0, 0, 0)
    actor.keyframe_insert(data_path="rotation_euler", frame=start_frame)
    actor.location.x = -0.85 if pushing else -0.55 if running or climbing or rowing else -0.2
    actor.keyframe_insert(data_path="location", frame=start_frame)
    actor.location.x = 0.25 if pushing else 0.72 if running else -0.05 if climbing else 0.35 if carrying or rowing else 0.0
    actor.location.z = 0.0
    actor.keyframe_insert(data_path="location", frame=middle_frame)
    actor.location.x = 0.85 if pushing else 1.05 if running else 0.45 if carrying or rowing else 0.0
    actor.location.z = 0.0
    actor.keyframe_insert(data_path="location", frame=end_frame)

    if pushing:
        pose_l, pose_r = (-1.25, 0, -.55), (-1.25, 0, .55)
    elif running:
        pose_l, pose_r = (-1.15, 0, -.45), (1.15, 0, .45)
    elif climbing:
        pose_l, pose_r = (-1.35, 0, -.2), (.95, 0, .2)
        actor.location.z = 0.35
        actor.keyframe_insert(data_path="location", frame=middle_frame)
    elif carrying:
        pose_l, pose_r = (-.95, 0, -.5), (-.95, 0, .5)
    elif rowing:
        pose_l, pose_r = (-.95, 0, -.7), (-.95, 0, .7)
    elif falling:
        pose_l, pose_r = (1.15, 0, -.95), (1.15, 0, .95)
        actor.rotation_euler.y = .72
        actor.keyframe_insert(data_path="rotation_euler", frame=middle_frame)
        actor.rotation_euler.y = .15
        actor.keyframe_insert(data_path="rotation_euler", frame=end_frame)
    elif reacting:
        pose_l, pose_r = (-1.3, 0, -.7), (-1.3, 0, .7)
    else:
        # Even a quiet beat has a deliberate action pose, not a repeated walk cycle.
        pose_l, pose_r = (-.45, 0, -.25), (-.45, 0, .25)
    key_rotation(limbs["armL"], start_frame, (0, 0, -.12))
    key_rotation(limbs["armR"], start_frame, (0, 0, .12))
    key_rotation(limbs["armL"], middle_frame, pose_l)
    key_rotation(limbs["armR"], middle_frame, pose_r)
    stride = .62 if running or climbing else .32 if rowing else 0.0
    key_rotation(limbs["legL"], middle_frame, (stride, 0, 0))
    key_rotation(limbs["legR"], middle_frame, (-stride, 0, 0))
    key_rotation(limbs["legL"], end_frame, (0, 0, 0))
    key_rotation(limbs["legR"], end_frame, (0, 0, 0))



def animate_environment_objects(objects, action: str, start_frame: int, middle_frame: int, end_frame: int):
    """Animate environment elements that carry the story: water, smoke, trees, ships and fire."""
    words = action.lower()
    for obj in objects:
        name = obj.name.lower()
        if "water" in name or "ocean" in name or "bay" in name:
            base_z = obj.location.z
            obj.location.z = base_z
            obj.keyframe_insert(data_path="location", frame=start_frame)
            obj.location.z = base_z + (0.10 if any(w in words for w in ("rise", "rises", "flood", "gelombang", "pasang")) else 0.025)
            obj.keyframe_insert(data_path="location", frame=middle_frame)
            obj.location.z = base_z
            obj.keyframe_insert(data_path="location", frame=end_frame)
        elif "ash cloud" in name or "smoke" in name:
            base_z = obj.location.z
            obj.keyframe_insert(data_path="location", frame=start_frame)
            obj.location.z = base_z + 0.38
            obj.keyframe_insert(data_path="location", frame=middle_frame)
            obj.location.z = base_z + 0.62
            obj.keyframe_insert(data_path="location", frame=end_frame)
        elif "canopy" in name or "palm crown" in name:
            obj.rotation_euler.y = -.04
            obj.keyframe_insert(data_path="rotation_euler", frame=start_frame)
            obj.rotation_euler.y = .10 if any(w in words for w in ("wind", "storm", "angin", "badai")) else .045
            obj.keyframe_insert(data_path="rotation_euler", frame=middle_frame)
            obj.rotation_euler.y = -.04
            obj.keyframe_insert(data_path="rotation_euler", frame=end_frame)
        elif "ship" in name or "sail" in name:
            obj.rotation_euler.y = -.025
            obj.keyframe_insert(data_path="rotation_euler", frame=start_frame)
            obj.rotation_euler.y = .10
            obj.keyframe_insert(data_path="rotation_euler", frame=middle_frame)
            obj.rotation_euler.y = -.025
            obj.keyframe_insert(data_path="rotation_euler", frame=end_frame)
        elif "flame" in name or "fire" in name:
            obj.scale = (1.0, 1.0, .85)
            obj.keyframe_insert(data_path="scale", frame=start_frame)
            obj.scale = (1.0, 1.0, 1.22)
            obj.keyframe_insert(data_path="scale", frame=middle_frame)
            obj.scale = (1.0, 1.0, .95)
            obj.keyframe_insert(data_path="scale", frame=end_frame)


def main():
    args = parse_args()
    story_data = {}
    if args.story_json:
        story_path = Path(args.story_json).resolve()
        if story_path.is_file():
            story_data = json.loads(story_path.read_text(encoding="utf-8"))
    story_scenes = story_data.get("scenes") if isinstance(story_data.get("scenes"), list) else []
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    dark = material("Midnight teal", (0.012, 0.075, 0.085), roughness=.9)
    floor_mat = material("Stage", (0.025, 0.12, 0.13), roughness=.85)
    white = material("Porcelain stickman", (.82, .91, .90), metallic=.08, roughness=.35)
    cyan = material("IVTECH cyan", (.05, .78, .86), metallic=.25, emission=.18)
    black = material("Face details", (.006, .018, .02), roughness=.4)

    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.03))
    bpy.context.object.name = "Infinite stage"
    bpy.context.object.data.materials.append(floor_mat)

    # Minimal set dressing: glowing portal and a simple block-built house silhouette.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(2.8, .9, 1.0))
    house = bpy.context.object
    house.name = "Story environment house"
    house.scale = (1.7, .8, 1.0)
    house.data.materials.append(dark)
    bevel = house.modifiers.new("Rounded architecture", "BEVEL")
    bevel.width = .12
    bevel.segments = 3
    bpy.ops.mesh.primitive_torus_add(major_radius=.7, minor_radius=.035, major_segments=48,
                                    minor_segments=10, location=(2.0, .2, 2.0),
                                    rotation=(math.radians(90), 0, 0))
    bpy.context.object.name = "Cyan story portal"
    bpy.context.object.data.materials.append(cyan)

    hero, hero_limbs, hero_parts = build_character("Hero", -1.1, white, black)
    friend, friend_limbs, friend_parts = build_character("Friend", 1.1, cyan, black)
    visual_profile = story_data.get("visual_profile") if isinstance(story_data.get("visual_profile"), dict) else {}
    visual_profile.setdefault("topic", args.title)
    visual_mode = visual_profile.get("visual_mode", "cinematic_3d")
    # Remove the old one-size-fits-all portal/house dressing; the director owns the set.
    for legacy_name in ("Story environment house", "Cyan story portal"):
        legacy_obj = bpy.data.objects.get(legacy_name)
        if legacy_obj:
            legacy_obj.hide_render = True
    if visual_mode != "stickman_3d":
        stage_obj = bpy.data.objects.get("Infinite stage")
        if stage_obj:
            stage_obj.hide_render = True
    cinematic_actor = None
    cinematic_limbs = None
    monster_actor = None
    monster_limbs = None
    environment_root = None
    environment_objects = []
    if visual_mode != "stickman_3d":
        # Hide generic stickmen entirely unless the director explicitly selected them.
        for obj in hero_parts + friend_parts:
            obj.hide_render = True
        hero.hide_render = True
        friend.hide_render = True
        environment_root, environment_objects = build_context_environment(visual_profile, dark, cyan, dark)
        actor_mat = material("Story character clothing", (.22, .32, .38), roughness=.72)
        skin_mat = material("Story character skin", (.62, .43, .31), roughness=.82)
        cinematic_actor, cinematic_limbs = build_cinematic_actor("StoryCharacter", -.35, actor_mat, skin_mat)
        companion, companion_limbs = build_cinematic_actor("StoryCompanion", 1.05, cyan, skin_mat, .88)
        profile_words = " ".join(str(value) for value in visual_profile.values()).lower()
        if any(term in profile_words for term in ("monster", "creature", "giant", "raksasa")):
            stone_mat = material("Ancient creature stone", (.28, .30, .29), roughness=.96)
            monster_actor, monster_limbs = build_cinematic_actor("StoneGiant", 1.25, stone_mat, dark, 2.0)
            monster_actor.location.y = 1.25
        for obj in [companion] + [item for item in bpy.data.objects if item.name.startswith("StoryCompanion_")]:
            obj.hide_render = True
    else:
        environment_root, environment_objects = build_context_environment(visual_profile, dark, cyan, dark)

    # Story-driven acting: each authored beat gets a timed pose and caption.
    if story_scenes:
        total_frames = max(2, int(args.duration * args.fps))
        for index, beat in enumerate(story_scenes[:12]):
            if not isinstance(beat, dict):
                continue
            start_seconds = beat.get("start")
            duration_seconds = beat.get("duration")
            if not isinstance(start_seconds, (int, float)):
                start_seconds = index * args.duration / len(story_scenes)
            if not isinstance(duration_seconds, (int, float)) or duration_seconds <= 0:
                duration_seconds = args.duration / len(story_scenes)
            start_frame = max(1, min(total_frames, int(float(start_seconds) * args.fps) + 1))
            end_frame = max(start_frame + 1, min(total_frames, int((float(start_seconds) + float(duration_seconds)) * args.fps)))
            middle_frame = (start_frame + end_frame) // 2
            action = (str(beat.get("action") or beat.get("visual_prompt") or "") + " " + " ".join(str(item) for item in beat.get("action_sequence", []) if item)).lower()
            animate_expression("Hero", action, start_frame)
            animate_expression("Friend", action, start_frame)
            pose = 0.75 if any(word in action for word in ("point", "show", "reveal", "angkat")) else -0.65 if any(word in action for word in ("fear", "shock", "terkejut", "jatuh")) else 0.25
            hero.location.x = -1.1 + (0.32 if index % 2 else -0.18)
            hero.keyframe_insert(data_path="location", frame=start_frame)
            hero.rotation_euler.z = 0.08 if index % 2 else -0.08
            hero.keyframe_insert(data_path="rotation_euler", frame=start_frame)
            key_rotation(hero_limbs["armR"], middle_frame, (pose, 0, -0.5))
            key_rotation(hero_limbs["armL"], middle_frame, (-pose * 0.45, 0, 0.35))
            friend.location.x = 1.1 + (0.28 if index % 2 else -0.22)
            friend.keyframe_insert(data_path="location", frame=start_frame)
            key_rotation(friend_limbs["armL"], middle_frame, (-pose, 0, 0.4))
            caption = str(beat.get("caption") or beat.get("narration") or beat.get("action") or "").strip()
            if caption:
                caption_obj = add_text(caption[:72], (-3.0, -1.15, 0.36), 0.15, cyan, f"Story beat {index + 1}")
                _key_scene_visibility([caption_obj], start_frame, end_frame)
            visual_context = " ".join(str(beat.get(key) or "") for key in ("action", "visual_prompt", "caption"))
            if cinematic_actor is not None and cinematic_limbs is not None:
                animate_story_action(cinematic_actor, cinematic_limbs, action, start_frame, middle_frame, end_frame)
                if monster_actor is not None and monster_limbs is not None:
                    animate_story_action(monster_actor, monster_limbs, action, start_frame, middle_frame, end_frame)
                    monster_actor.location.y = 1.25
                    monster_actor.keyframe_insert(data_path="location", frame=middle_frame)
                if environment_root is not None:
                    island_move = any(term in action for term in ("moves the island", "move the island", "menggerakkan pulau", "pushes the island"))
                    environment_root.location.x = -0.35 if island_move else (-0.12 if index % 2 == 0 else 0.12)
                    environment_root.keyframe_insert(data_path="location", frame=start_frame)
                    environment_root.location.x = 0.55 if island_move else (0.12 if index % 2 == 0 else -0.12)
                    environment_root.keyframe_insert(data_path="location", frame=end_frame)
                    if island_move:
                        environment_root.rotation_euler.z = .035
                        environment_root.keyframe_insert(data_path="rotation_euler", frame=end_frame)
                    animate_environment_objects(environment_objects, action, start_frame, middle_frame, end_frame)
            props = _scene_prop_objects(visual_context, index, dark, cyan)
            _key_scene_visibility(props, start_frame, end_frame)
    else:
        story_scenes = [{"caption": args.title, "action": "The two characters meet"}]

    # Camera: portrait composition, slightly elevated cinematic three-quarter angle.
    bpy.ops.object.camera_add(location=(0, -10.5, 4.2))
    camera = bpy.context.object
    camera.name = "Vertical cinematic camera"
    camera.rotation_euler = (Vector((0, 0, 1.35)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 48
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(-3.5, -4.5, 7))
    key = bpy.context.object
    key.data.energy = 950
    key.data.shape = "DISK"
    key.data.size = 5
    bpy.ops.object.light_add(type="AREA", location=(4, 1.5, 4))
    rim = bpy.context.object
    rim.data.energy = 700
    rim.data.color = (.12, .72, 1.0)
    rim.data.size = 3

    title = add_text(args.title[:48], (-3.3, -1.1, 3.65), .28, cyan, "Episode title")
    title.name = "Episode title"

    scene = bpy.context.scene
    engine_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    available_engines = {item.identifier for item in engine_items}
    preferred_engine = os.getenv("IVTECH_RENDER_ENGINE")
    if preferred_engine:
        if preferred_engine not in available_engines:
            raise RuntimeError(f"Requested Blender render engine is unavailable: {preferred_engine}")
        scene.render.engine = preferred_engine
    else:
        scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available_engines else "BLENDER_EEVEE"
    if scene.render.engine == "BLENDER_WORKBENCH":
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_shadows = True
        scene.display.shading.show_cavity = True
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = args.resolution_percentage
    scene.render.fps = args.fps
    scene.frame_start = 1
    scene.frame_end = max(2, int(args.duration * args.fps))
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.filepath = str(output)
    scene.world.color = (.008, .018, .022)
    # Subtle camera reframing per story beat creates a deliberate sequence rhythm.
    if len(story_scenes) > 1:
        total_frames = max(2, int(args.duration * args.fps))
        for index, _beat in enumerate(story_scenes[:12]):
            frame = max(1, min(total_frames, int(index * total_frames / len(story_scenes)) + 1))
            camera.location.x = -0.22 if index % 2 == 0 else 0.22
            camera.keyframe_insert(data_path="location", frame=frame)
            camera.data.lens = 46 + (index % 3) * 2
            camera.data.keyframe_insert(data_path="lens", frame=frame)
    # AgX is not present in every distro-packaged Blender version.
    view_transform_items = bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items
    view_transforms = {item.identifier for item in view_transform_items}
    scene.view_settings.view_transform = (
        "AgX" if "AgX" in view_transforms else
        "Filmic" if "Filmic" in view_transforms else
        "Standard"
    )

    # Only the explicitly selected stickman art direction receives the simple idle cycle.
    # Cinematic 3D scenes must be driven by their per-shot story actions above.
    if visual_mode == "stickman_3d":
        for frame in range(1, scene.frame_end + 1, max(1, args.fps // 2)):
            t = frame / args.fps
            hero.location.z = abs(math.sin(t * 5.0)) * .045
            hero.keyframe_insert(data_path="location", frame=frame)
            friend.location.z = abs(math.sin(t * 4.2 + 1.0)) * .035
            friend.keyframe_insert(data_path="location", frame=frame)
            swing = math.sin(t * 5.0) * .45
            key_rotation(hero_limbs["armL"], frame, (swing, 0, -.12))
            key_rotation(hero_limbs["armR"], frame, (-swing, 0, .12))
            key_rotation(hero_limbs["legL"], frame, (-swing * .55, 0, 0))
            key_rotation(hero_limbs["legR"], frame, (swing * .55, 0, 0))
            key_rotation(friend_limbs["armR"], frame, (math.sin(t * 2.2) * .25, 0, -.4))
    
    

    bpy.ops.render.render(animation=True)
    if not output.is_file() or output.stat().st_size < 1024:
        raise RuntimeError("Blender did not produce a valid video file")
    print(f"IVTECH_RENDER_OK output={output} bytes={output.stat().st_size}")


if __name__ == "__main__":
    main()
