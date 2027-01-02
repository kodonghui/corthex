"""Render a timeline range as PNGs inside Blender."""
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import time
import zlib

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


RADIUS = 0.24
TRACK_Y = -0.36
RAMP_START, RAMP_END = -2.00, 0.32
RAMP_TOP, TRACK_TOP = 3.10, 0.49
PLATE_X, PLATE_RADIUS, PLATE_TRAVEL = 1.43, 0.36, 0.075
WALL_FACE_Y = 2.11

# Display colours, roughness, and metallic weight for the finished look.
SURFACES = {
    "floor": ("455b68", 0.78, 0.0),
    "wall": ("526e78", 0.86, 0.0),
    "base": ("233d59", 0.36, 0.0),
    "edge": ("426780", 0.31, 0.0),
    "rubber": ("202d3d", 0.84, 0.0),
    "track": ("72b5be", 0.35, 0.0),
    "rail": ("f1d1a0", 0.37, 0.0),
    "button": ("ec9146", 0.34, 0.0),
    "metal": ("c69757", 0.29, 0.70),
    "marble": ("dc5933", 0.18, 0.0),
    "globe": ("c9d8cf", 0.30, 0.0),
}


def rgb(hex_colour):
    channels = (int(hex_colour[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4
                 for v in channels)


def build_scene(scene):
    """Build the shared camera, geometry and reference objects once."""
    surfaces = []

    def add(name, finish, bevel):
        obj = bpy.context.object
        obj.name = name
        surfaces.append((obj, finish, bevel))
        return obj

    def box(name, finish, location, dimensions, bevel=0.03, tilt=0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = add(name, finish, bevel)
        obj.scale = dimensions
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        obj.rotation_euler.y = tilt
        return obj

    def disc(name, finish, location, radius, height, bevel=0.025):
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=height,
                                            location=location)
        obj = add(name, finish, bevel)
        for face in obj.data.polygons:
            face.use_smooth = len(face.vertices) == 4
        return obj

    def sphere(name, finish, location, radius):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=radius,
                                            location=location)
        obj = add(name, finish, 0)
        for face in obj.data.polygons:
            face.use_smooth = True
        return obj

    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    box("Studio floor", "floor", (0, 0, -0.10), (200, 200, 0.20), bevel=0)
    box("Studio backdrop", "wall", (0, WALL_FACE_Y + 0.09, 8), (200, 0.18, 16), bevel=0)
    for x in (-1.72, 1.72):
        for y in (-0.82, 0.72):
            disc("Rubber foot", "rubber", (x, y, 0.057), 0.19, 0.11)

    box("Base", "base", (0, -0.06, 0.23), (4.44, 2.10, 0.33), bevel=0.12)
    box("Base rim", "edge", (0, -0.06, 0.355), (4.40, 2.06, 0.11), bevel=0.055)
    box("Runner", "track", (0.68, TRACK_Y, 0.446), (0.77, 0.89, 0.086), bevel=0.018)

    angle = math.atan2(RAMP_TOP - TRACK_TOP, RAMP_END - RAMP_START)
    ramp_length = math.hypot(RAMP_END - RAMP_START, RAMP_TOP - TRACK_TOP)
    center = Vector(((RAMP_START + RAMP_END) / 2, TRACK_Y, (RAMP_TOP + TRACK_TOP) / 2))
    normal = Vector((math.sin(angle), 0, math.cos(angle)))
    ramp = box("Ramp deck", "track", center - 0.085 * normal, (ramp_length, 0.89, 0.17),
               bevel=0.028, tilt=angle)
    for y in (-0.405, 0.405):
        box("Raised rail", "rail", center + Vector((0, y, 0)) + 0.029 * normal,
            (ramp_length, 0.081, 0.15), bevel=0.035, tilt=angle)
    for x in (-1.67, -0.57):
        # Match the top of each support to the underside of the board.
        footprint = [(x + dx, TRACK_Y + dy)
                     for dx, dy in ((-0.16, -0.31), (0.16, -0.31), (0.16, 0.31), (-0.16, 0.31))]
        vertices = [(xx, yy, 0.38) for xx, yy in footprint]
        vertices.extend((xx, yy, RAMP_TOP - math.tan(angle) * (xx - RAMP_START)
                         - 0.158 / math.cos(angle)) for xx, yy in footprint)
        faces = [(3, 2, 1, 0), (4, 5, 6, 7),
                 (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        mesh = bpy.data.meshes.new("Ramp support")
        mesh.from_pydata(vertices, [], faces)
        support = bpy.data.objects.new("Ramp support", mesh)
        scene.collection.objects.link(support)
        surfaces.append((support, "base", 0.045))
    for y in (-0.78, 0.06):
        start = center - Vector(((RAMP_END - RAMP_START) / 2 - 0.15, 0,
                                 -(RAMP_TOP - TRACK_TOP) / 2 + 0.075))
        disc("Rail pin", "metal", (start.x + 0.065, y, start.z + 0.09), 0.033, 0.027)

    disc("Switch collar", "rubber", (PLATE_X, TRACK_Y, 0.427), 0.435, 0.106)
    plate = disc("Pressure plate", "button", (PLATE_X, TRACK_Y, TRACK_TOP + PLATE_TRAVEL - 0.052),
                 PLATE_RADIUS, 0.104, bevel=0.018)
    marble = sphere("Marble", "marble", (RAMP_START, TRACK_Y, RAMP_TOP), RADIUS)

    lamp_x, lamp_y = 1.07, 0.59
    disc("Lamp foot", "base", (lamp_x, lamp_y, 0.48), 0.33, 0.18, bevel=0.06)
    disc("Lamp foot collar", "metal", (lamp_x, lamp_y, 0.557), 0.23, 0.073)
    disc("Lamp post", "edge", (lamp_x, lamp_y, 2.04), 0.16, 2.97)
    disc("Socket lower ring", "metal", (lamp_x, lamp_y, 3.43), 0.256, 0.16)
    disc("Socket housing", "base", (lamp_x, lamp_y, 3.53), 0.42, 0.24, bevel=0.07)
    disc("Globe collar", "metal", (lamp_x, lamp_y, 3.63), 0.40, 0.062, bevel=0.017)
    globe = sphere("Frosted globe", "globe", (lamp_x, lamp_y, 4.00), 0.49)
    globe.scale.z = 0.95
    disc("Globe finial", "metal", (lamp_x, lamp_y, 4.46), 0.11, 0.055, bevel=0.018)

    camera_data = bpy.data.cameras.new("Camera")
    camera = bpy.data.objects.new("Camera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.location = (4.00, -9.40, 5.50)
    aim_at(camera, (0.0, 0.05, 1.43))
    camera_data.type = "ORTHO"
    camera_data.sensor_fit = "VERTICAL"
    camera_data.ortho_scale = 9.45

    parts = {"marble": marble, "ramp": ramp, "plate": plate, "globe": globe}
    return parts, surfaces


def aim_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area_light(scene, name, location, target, size, power, color):
    data = bpy.data.lights.new(name, "AREA")
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    aim_at(obj, target)
    data.shape = "DISK"
    data.size = size
    data.energy = power
    data.color = color
    return obj


def link_light(light, name, receivers):
    collection = bpy.data.collections.new(name)
    for obj in receivers:
        collection.objects.link(obj)
    light.light_linking.receiver_collection = collection


def material(role):
    color, roughness, metallic = SURFACES[role]
    result = bpy.data.materials.new(role)
    result.use_nodes = True
    nodes = result.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb(color), 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    if role == "marble":
        shader.inputs["Coat Weight"].default_value = 0.36
        shader.inputs["Coat Roughness"].default_value = 0.14
        wave = nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 1.6
        wave.inputs["Distortion"].default_value = 5.0
        wave.inputs["Detail Scale"].default_value = 1.4
        stripes = nodes.new("ShaderNodeValToRGB")
        stops = stripes.color_ramp.elements
        stops[0].position, stops[0].color = 0.30, (*rgb("a12820"), 1)
        stops[1].position, stops[1].color = 0.78, (*rgb("ffad52"), 1)
        stops.new(0.55).color = (*rgb(color), 1)
        result.node_tree.links.new(wave.outputs["Fac"], stripes.inputs["Fac"])
        result.node_tree.links.new(stripes.outputs["Color"], shader.inputs["Base Color"])
    return result


def apply_look(scene, surfaces, globe, look):
    """Style the shared objects and return a function that switches the lamp."""
    if look == "blockout":
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.render_aa = "8"
        shading = scene.display.shading
        shading.light = "STUDIO"
        shading.color_type = "OBJECT"
        shading.show_shadows = True
        shading.show_cavity = True
        for obj, role, _ in surfaces:
            obj.color = (*rgb(SURFACES[role][0]), 1)

        def set_lamp(on):
            globe.color = (*rgb("fff255" if on else "a5afbc"), 1)
        return set_lamp

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    scene.cycles.use_animated_seed = False
    scene.cycles.max_bounces = 5
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("Studio ambient")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.48, 0.62, 0.82, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.06
    scene.world = world

    finishes = {role: material(role) for role in SURFACES}
    for obj, role, bevel in surfaces:
        obj.data.materials.append(finishes[role])
        if bevel:
            edge = obj.modifiers.new("Rounded edges", "BEVEL")
            edge.width = bevel
            edge.segments = 4
            edge.harden_normals = True

    area_light(scene, "Key", (-3.8, -4.8, 6.1), (-0.6, 0, 1.3), 4.3, 200, (0.89, 0.93, 1))
    area_light(scene, "Fill", (4.9, -2.7, 4.0), (0, 0, 1.5), 4.5, 75, (0.65, 0.80, 1))
    area_light(scene, "Rim", (-1.5, 1.5, 6.3), (0, -0.3, 1.0), 2.5, 175, (0.70, 0.92, 1))

    x, y, z = globe.location
    # The frosted globe encloses the spill lights. Let the fixture cast its own shadow.
    globe.visible_shadow = False
    warm = (1.0, 0.54, 0.25)
    wash = area_light(scene, "Lamp room wash", (x - 0.10, y - 0.10, z),
                      (-0.48, -0.94, 0.45), 0.80, 0, warm)
    wash.data.specular_factor = 0.0
    link_light(wash, "Room wash receivers", (obj for obj, role, _ in surfaces
               if role not in ("wall", "globe") and not obj.name.startswith(("Socket", "Globe"))))

    # Aim the wall spill through the globe's screen position.
    view = scene.camera.rotation_euler.to_quaternion() @ Vector((0, 0, -1))
    wall_center = globe.location + view * ((WALL_FACE_Y - y) / view.y)
    spot = bpy.data.lights.new("Lamp wall spill", "SPOT")
    spot_obj = bpy.data.objects.new("Lamp wall spill", spot)
    scene.collection.objects.link(spot_obj)
    spot_obj.location = globe.location + 0.24 * view
    aim_at(spot_obj, wall_center + Vector((-0.19, 0, -0.17)))
    spot.color = warm
    spot.shadow_soft_size = 0.23
    spot.spot_size = math.radians(105)
    spot.spot_blend = 1.0
    spot.specular_factor = 0.0
    link_light(spot_obj, "Wall spill receivers", (obj for obj, role, _ in surfaces if role == "wall"))
    glow = finishes["globe"].node_tree.nodes["Principled BSDF"].inputs
    glow["Emission Color"].default_value = (1.0, 0.49, 0.11, 1)

    def set_lamp(on):
        glow["Emission Strength"].default_value = 4.2 if on else 0
        spot.energy = 330 if on else 0
        wash.data.energy = 820 if on else 0
    return set_lamp


def make_motion(parts, timeline, set_lamp):
    """Make an absolute pose function so scrubbing, resuming and rendering agree."""
    events = {event["id"]: event["frame"] for event in timeline["events"]}
    touch, light = events["E01"], events["E02"]
    stop = timeline["ending"]["frames"][0]
    if not 0 < touch <= light < stop < timeline["frames"]:
        raise ValueError("The marble needs contact, then light, then an ending hold.")
    slope = (RAMP_TOP - TRACK_TOP) / (RAMP_END - RAMP_START)
    button_left = PLATE_X - PLATE_RADIUS
    first_x = RAMP_START + 0.13
    contact_x = button_left - math.sqrt(RADIUS ** 2 - (RADIUS - PLATE_TRAVEL) ** 2)

    def pose(frame):
        if frame < touch:
            t = frame / touch
            x = first_x + (contact_x - first_x) * t ** 2 * (1.6 - 0.6 * t)
            sink = 0.0
        else:
            t = min(1.0, (frame - touch) / (stop - touch))
            x = contact_x + (PLATE_X - contact_x) * (1 - (1 - t) ** 2)
            sink = PLATE_TRAVEL * min(1.0, (frame - touch) / max(1, light - touch))
        z = TRACK_TOP + RADIUS
        if x < RAMP_END + RADIUS:
            ramp_z = TRACK_TOP + slope * (RAMP_END - x)
            z = max(z, ramp_z + RADIUS * math.hypot(1, slope))
        distance_to_plate = max(0.0, button_left - x)
        if distance_to_plate < RADIUS:
            button_z = TRACK_TOP + PLATE_TRAVEL - sink
            z = max(z, button_z + math.sqrt(RADIUS ** 2 - distance_to_plate ** 2))
        rolled = (x - first_x + (min(x, RAMP_END) - first_x) * (math.hypot(1, slope) - 1)) / RADIUS
        parts["marble"].location = (x, TRACK_Y, z)
        parts["marble"].rotation_euler.y = rolled
        parts["plate"].location.z = TRACK_TOP + PLATE_TRAVEL - 0.052 - sink
        lit = frame >= light
        set_lamp(lit)
        # All visible state that can change. Identical states can reuse a PNG.
        return x, z, rolled, sink, lit
    return pose


def render_setup(scene, timeline, scale, threads):
    render = scene.render
    width, height = timeline["size"]
    if any(type(value) is not int or value <= 0 for value in (width, height)):
        raise ValueError("Timeline size must contain two positive integers.")
    fps = Fraction(timeline["fps"])
    if fps <= 0:
        raise ValueError("Timeline fps must be positive.")
    if type(timeline["frames"]) is not int or timeline["frames"] <= 0:
        raise ValueError("Timeline frames must be a positive integer.")
    # Blender's integer fps property has an upper bound. fps / fps_base is the rate.
    limit = render.bl_rna.properties["fps"].hard_max
    render.fps = fps.numerator if fps.numerator <= limit else min(limit, math.ceil(fps))
    render.fps_base = float(render.fps / fps)
    render.resolution_x, render.resolution_y = width, height
    render.resolution_percentage = scale
    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode = "RGB"
    render.image_settings.color_depth = "8"
    render.image_settings.compression = 30
    if threads is not None:
        render.threads_mode = "FIXED"
        render.threads = threads
    scene.frame_start, scene.frame_end = 1, timeline["frames"]


def render_size(render):
    return tuple(max(1, dimension * render.resolution_percentage // 100)
                 for dimension in (render.resolution_x, render.resolution_y))


def export_layout(scene, pose, anchors, path):
    render = scene.render
    width, height = render_size(render)
    crop = None
    if render.use_border:
        crop = {"bounds": [render.border_min_x, render.border_min_y,
                           render.border_max_x, render.border_max_y],
                "crop_to_border": render.use_crop_to_border}
    frames = {}
    for frame in range(scene.frame_start, scene.frame_end + 1, scene.frame_step):
        scene.frame_set(frame)
        pose(frame - 1)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        camera = scene.camera.evaluated_get(graph)
        data = camera.data
        rotation = camera.matrix_world.to_quaternion().normalized()
        if next(value for value in rotation if abs(value) > 1e-12) < 0:
            rotation.negate()
        points = {}
        for name, obj in anchors.items():
            world_point = obj.evaluated_get(graph).matrix_world.translation
            x, y, depth = world_to_camera_view(scene, camera, world_point)
            points[name] = [round(x * width, 6), round((1 - y) * height, 6), round(depth, 6)]
        frames[str(frame)] = {
            "position_m": list(camera.matrix_world.translation),
            "rotation_quaternion_wxyz": list(rotation),
            "lens_mm": data.lens, "sensor_mm": [data.sensor_width, data.sensor_height],
            "sensor_fit": data.sensor_fit, "type": data.type, "ortho_scale": data.ortho_scale,
            "shift": [data.shift_x, data.shift_y], "clip_m": [data.clip_start, data.clip_end],
            "focus_distance_m": data.dof.focus_distance, "dof_enabled": data.dof.use_dof,
            "focus_object": data.dof.focus_object.name if data.dof.focus_object else None,
            "major_objects_top_left_px_and_depth_m": points,
        }
    record = {
        "frame_start": scene.frame_start, "frame_end": scene.frame_end,
        "frame_step": scene.frame_step, "fps": render.fps, "fps_base": render.fps_base,
        "pixel_aspect": [render.pixel_aspect_x, render.pixel_aspect_y],
        "resolution_xy": [render.resolution_x, render.resolution_y],
        "resolution_percentage": render.resolution_percentage, "crop": crop, "frames": frames,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".layout-", dir=path.parent) as work:
        pending = Path(work) / "layout.json"
        pending.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        pending.replace(path)


def complete_png(path, size):
    """Check dimensions, chunk checksums, and the end marker before resuming."""
    try:
        with path.open("rb") as image:
            if image.read(8) != b"\x89PNG\r\n\x1a\n":
                return False
            header = image.read(8)
            if header != b"\x00\x00\x00\rIHDR":
                return False
            expected = path.stat().st_size
            has_data = False
            while len(header) == 8:
                length, kind = struct.unpack(">I4s", header)
                if length + 4 > expected - image.tell():
                    return False
                raw = image.read(length)
                checksum = image.read(4)
                if len(raw) != length or len(checksum) != 4:
                    return False
                if zlib.crc32(raw, zlib.crc32(kind)) != int.from_bytes(checksum, "big"):
                    return False
                if kind == b"IHDR" and (len(raw) != 13 or struct.unpack(">II", raw[:8]) != size):
                    return False
                if kind == b"IDAT" and length:
                    has_data = True
                if kind == b"IEND":
                    return length == 0 and has_data and not image.read(1)
                header = image.read(8)
    except OSError:
        return False
    return False


def render_frames(scene, pose, frames, out):
    """Render changed states and publish only finished PNGs."""
    out.mkdir(parents=True, exist_ok=True)
    size = render_size(scene.render)
    cached = {}
    with tempfile.TemporaryDirectory(prefix=".render-", dir=out) as work:
        pending = Path(work) / "frame.png"
        for frame in frames:
            scene.frame_set(frame + 1)
            state = pose(frame)
            output = out / f"{frame + 1:06d}.png"
            if complete_png(output, size):
                print(f"Resume: {output.name}", flush=True)
            elif state in cached:
                try:
                    os.link(cached[state], pending)
                except OSError:
                    shutil.copyfile(cached[state], pending)
                pending.replace(output)
                print(f"Reuse: {output.name} from {cached[state].name}", flush=True)
            else:
                scene.render.filepath = str(pending)
                start = time.perf_counter()
                bpy.ops.render.render(write_still=True)
                elapsed = time.perf_counter() - start
                if not complete_png(pending, size):
                    raise RuntimeError(f"Blender did not finish {output.name}")
                pending.replace(output)
                print("RENDER " + json.dumps({
                    "frame": frame, "width": size[0], "height": size[1],
                    "seconds": elapsed, "bytes": output.stat().st_size,
                }), flush=True)
            cached.setdefault(state, output)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeline", required=True, type=Path)
    parser.add_argument("--look", required=True, choices=("blockout", "final"))
    parser.add_argument("--range", required=True, help="First and exclusive last frame, e.g. 0:48")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--layout", type=Path, help="Write the evaluated layout of the entire timeline")
    parser.add_argument("--threads", type=int)
    parser.add_argument("--scale", type=int, default=100, help="Render size in percent, default 100")
    args = parser.parse_args(argv)
    if not 1 <= args.scale <= 100 or args.threads is not None and args.threads < 1:
        parser.error("--scale must be 1 to 100 and --threads must be positive")
    timeline = json.loads(args.timeline.read_text(encoding="utf-8-sig"))
    try:
        start, end = map(int, args.range.split(":"))
        if not 0 <= start < end <= timeline["frames"]:
            raise ValueError()
    except ValueError:
        parser.error("--range must be a start:end inside the timeline")
    scene = bpy.context.scene
    render_setup(scene, timeline, args.scale, args.threads)
    parts, surfaces = build_scene(scene)
    set_lamp = apply_look(scene, surfaces, parts["globe"], args.look)
    pose = make_motion(parts, timeline, set_lamp)
    if args.layout:
        export_layout(scene, pose, parts, args.layout.resolve())
    render_frames(scene, pose, range(start, end), args.out.resolve())


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
