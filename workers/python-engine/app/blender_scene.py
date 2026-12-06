"""Procedural 3D stickman short renderer for Blender background mode.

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

    hero, hero_limbs, _ = build_character("Hero", -1.1, white, black)
    friend, friend_limbs, _ = build_character("Friend", 1.1, cyan, black)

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
            action = str(beat.get("action") or beat.get("visual_prompt") or "").lower()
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

    # Animate full-body acting beats and articulated limbs with looping walk/gesture keys.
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
