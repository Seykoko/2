"""Reusable cinematic Blender scene templates. Run inside Blender's Python runtime."""
import math
import bpy
from mathutils import Vector

def _mat(name, color, emission=0.0, metallic=0.25, roughness=0.42):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1.0)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = roughness
    if emission:
        p.inputs["Emission Color"].default_value = (*color, 1.0)
        p.inputs["Emission Strength"].default_value = emission
    return m

def _cube(name, loc, scale, material, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Soft bevel", "BEVEL")
        mod.width, mod.segments = bevel, 3
        o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

def _sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o

def _text(body, loc, size, material):
    bpy.ops.object.text_add(location=loc)
    o = bpy.context.object
    o.data.body = str(body)[:180]
    o.data.size = size
    o.data.extrude = 0.002
    o.data.materials.append(material)
    return o

def _curve(name, points, material, bevel=0.035):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = bevel
    c.bevel_resolution = 3
    s = c.splines.new("POLY")
    s.points.add(len(points)-1)
    for p, co in zip(s.points, points):
        p.co = (*co, 1)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o

def _camera(scene, frame_start, frame_end, move):
    if scene.camera is None:
        bpy.ops.object.camera_add()
        cam = bpy.context.object
        cam.data.lens = 48
        scene.camera = cam
    else:
        cam = scene.camera
    target = Vector((0, 0, 1.1))
    start = Vector((0, -10, 3.2))
    if move in ("dolly_in", "follow_path"):
        finish = Vector((0, -8.4, 2.8))
    elif move == "dolly_out":
        start, finish = Vector((0, -8.4, 2.8)), Vector((0, -11, 3.5))
    elif move == "orbit":
        start, finish = Vector((-1.2, -9.5, 3.1)), Vector((1.2, -9.5, 3.1))
    else:
        start, finish = Vector((-0.8, -9.5, 3.2)), Vector((0.8, -9.5, 3.2))
    for frame, loc in ((frame_start, start), (frame_end, finish)):
        cam.location = loc
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert(data_path="location", frame=frame)
        cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 9.0
    cam.data.dof.aperture_fstop = 4.0
    if cam.animation_data and cam.animation_data.action:
        for fc in cam.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"
    return cam

def _lighting():
    # Sparse, subtle floating dust particles for cinematic depth.
    dust = _mat("Floating dust", (0.18, 0.42, 0.62), 0.35, 0.0, 0.8)
    for i in range(18):
        x = ((i * 37) % 17 - 8) * 0.48
        y = ((i * 19) % 13 - 6) * 0.42
        z = 0.35 + ((i * 11) % 15) * 0.23
        _sphere("Floating dust particle", (x, y, z), (0.018, 0.018, 0.018), dust)
    world = bpy.context.scene.world or bpy.data.worlds.new("Documentary World")
    bpy.context.scene.world = world
    world.color = (0.006, 0.009, 0.018)
    for loc, power, color, size in [
        ((-5, -4, 7), 1800, (0.25, 0.55, 1.0), 5),
        ((4, 2, 5), 1450, (0.1, 0.95, 0.85), 3),
        ((0, 4, 6), 1100, (0.55, 0.25, 1.0), 3)
    ]:
        bpy.ops.object.light_add(type="AREA", location=loc)
        light = bpy.context.object
        light.data.energy = power
        light.data.color = color
        light.data.shape = "DISK"
        light.data.size = size
        light.rotation_euler = (Vector((0, 0, 1)) - light.location).to_track_quat("-Z", "Y").to_euler()

def _character_cutouts(scene, cues, start, end):
    """Import transparent PNGs as camera-facing 2.5D planes; no face sculpting."""
    for cue in cues or []:
        path = cue.get("file", "")
        if not path or not bpy.path.abspath(path):
            continue
        try:
            image = bpy.data.images.load(path, check_existing=True)
            mat = bpy.data.materials.new("PNG_" + image.name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            nodes.clear()
            tex = nodes.new("ShaderNodeTexImage")
            tex.image = image
            bs = nodes.new("ShaderNodeBsdfPrincipled")
            bs.inputs["Alpha"].default_value = 1.0
            out = nodes.new("ShaderNodeOutputMaterial")
            mat.node_tree.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
            mat.node_tree.links.new(tex.outputs["Alpha"], bs.inputs["Alpha"])
            mat.node_tree.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
            mat.surface_render_method = "DITHERED"
            bpy.ops.mesh.primitive_plane_add(size=2, location=tuple(cue.get("location", (-2, 0, 1.5))))
            plane = bpy.context.object
            plane.name = "2.5D_" + image.name
            plane.scale = tuple(cue.get("scale", (1.2, 1.8, 1)))
            plane.data.materials.append(mat)
            preset = cue.get("motion", "zoom_in")
            plane.keyframe_insert(data_path="location", frame=start)
            plane.keyframe_insert(data_path="scale", frame=start)
            if preset == "slide_left":
                plane.location.x -= 0.6
            elif preset == "slide_right":
                plane.location.x += 0.6
            elif preset == "zoom_in":
                plane.scale *= 1.12
            plane.keyframe_insert(data_path="location", frame=end)
            plane.keyframe_insert(data_path="scale", frame=end)
        except Exception as exc:
            print("WARNING: character asset skipped:", path, exc)

def build_scene(scene_cfg, start_frame, end_frame):
    scene = bpy.context.scene
    cyan = _mat("Neon cyan", (0.02, 0.65, 0.95), 2.0)
    blue = _mat("Deep blue", (0.025, 0.08, 0.22), 0.15, 0.65)
    gold = _mat("Warm gold", (0.95, 0.55, 0.12), 1.2)
    white = _mat("Text white", (0.85, 0.92, 1.0), 0.8)
    floor = _mat("Studio floor", (0.012, 0.02, 0.04), 0.0, 0.55)
    _cube("Infinite studio floor", (0, 0, -0.18), (24, 18, 0.25), floor, 0.02)
    template = scene_cfg.get("template", "hardware_reveal")
    data = scene_cfg.get("data", {})
    if template == "versus_stage":
        _cube("Left stage", (-2.2, 0, 0.65), (3.4, 0.18, 2.1), blue)
        _cube("Right stage", (2.2, 0, 0.65), (3.4, 0.18, 2.1), blue)
        _text("VS", (0, -0.25, 1.25), 0.9, gold)
        _curve("Split divider", [(0, -0.3, 0), (0, -0.3, 2.8)], cyan)
    elif template == "hardware_reveal":
        _cube("Processor substrate", (0, 0, 0.7), (2.4, 2.0, 0.22), blue)
        for x in (-0.8, -0.4, 0, 0.4, 0.8):
            for y in (-0.6, -0.2, 0.2, 0.6):
                _cube("Chip contact", (x, y, 0.48), (0.12, 0.12, 0.18), gold, 0.015)
        _cube("Floating chip", (0, 0, 1.5), (1.35, 1.25, 0.42), cyan, 0.12)
        _text(str(data.get("label", "COMPUTE")), (-0.7, -0.08, 1.75), 0.22, white)
    elif template == "network_3d":
        nodes = data.get("nodes", 12)
        coords = []
        for i in range(min(max(int(nodes), 4), 36)):
            a = 2 * math.pi * i / min(max(int(nodes), 4), 36)
            z = 0.7 + 0.55 * math.sin(i * 1.7)
            p = (2.2 * math.cos(a), 2.2 * math.sin(a), z)
            coords.append(p)
            _sphere("Network node", p, (0.13, 0.13, 0.13), cyan if i % 3 else gold)
        for i in range(len(coords)):
            _curve("Network link", [coords[i], coords[(i+1) % len(coords)]], blue, 0.018)
            if i + 3 < len(coords):
                _curve("Cross link", [coords[i], coords[i+3]], cyan, 0.009)
    elif template in ("line_chart_3d", "bar_chart_3d"):
        values = data.get("values") or [2, 3, 4, 3.5, 5, 6]
        values = [float(v) for v in values[:24]]
        peak = max([abs(v) for v in values] + [1.0])
        points = []
        for i, value in enumerate(values):
            x = -3.0 + i * 6.0 / max(1, len(values)-1)
            h = 2.5 * value / peak
            if template == "bar_chart_3d":
                _cube("Data bar", (x, 0, h/2), (0.42, 0.5, max(0.05, h)), cyan if i % 2 else gold, 0.025)
            else:
                points.append((x, -0.1, h + 0.15))
                _sphere("Data point", points[-1], (0.09, 0.09, 0.09), gold)
        if template == "line_chart_3d" and len(points) > 1:
            _curve("Data trend", points, cyan, 0.045)
        _text(str(data.get("unit", "INDEX")), (-3, -0.25, 2.9), 0.2, white)
    elif template == "timeline_3d":
        events = data.get("events") or [{"year":"2000","label":"Origin"},{"year":"2010","label":"Turning point"},{"year":"2025","label":"Today"}]
        _curve("Timeline rail", [(-3.5, 0, 0.6), (3.5, 0, 0.6)], cyan, 0.045)
        for i, event in enumerate(events[:8]):
            x = -3.0 + i * 6.0 / max(1, min(len(events), 8)-1)
            _sphere("Timeline marker", (x, 0, 0.6), (0.12, 0.12, 0.12), gold)
            _text(str(event.get("year", "")), (x-0.35, -0.18, 1.05), 0.22, white)
            _text(str(event.get("label", ""))[:24], (x-0.5, -0.18, 1.42), 0.13, cyan)
    else:
        raise ValueError("Unknown scene template: " + str(template))
    title = scene_cfg.get("title", "")
    if title:
        _text(title.upper(), (-3.2, -0.35, 3.2), 0.27, white)
    _character_cutouts(scene, scene_cfg.get("characters", []), start_frame, end_frame)
    _lighting()
    move = scene_cfg.get("camera_move", "dolly_in")
    start = (0, -10, 3.2)
    end = (0, -8.4, 2.8) if move in ("dolly_in", "follow_path") else (1.2, -9, 3.2)
    _camera(scene, start_frame, end_frame, move)
    # Animate all scene objects with smooth Bezier interpolation where possible.
    for obj in list(scene.objects):
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for key in fc.keyframe_points:
                    key.interpolation = "BEZIER"
    return scene
