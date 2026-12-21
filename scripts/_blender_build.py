"""Internal Blender subprocess entry point."""
import json
import sys
from pathlib import Path
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
payload_path, blend_path = args[0], args[1]
payload = json.loads(Path(payload_path).read_text(encoding="utf-8"))
cfg, chapter = payload["config"], payload["chapter"]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene_templates import build_scene

scene = bpy.context.scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene.render.engine = cfg.get("render_engine", "BLENDER_EEVEE_NEXT")
scene.render.resolution_x = cfg["width"]
scene.render.resolution_y = cfg["height"]
scene.render.resolution_percentage = cfg.get("preview_resolution_percentage", 25) if payload.get("preview") else cfg.get("resolution_percentage", 100)
scene.render.fps = cfg["fps"]
scene.frame_start = 1
scene.frame_end = chapter["end_frame"] - chapter["start_frame"] + 1
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.render.image_settings.color_depth = "8"
scene.render.filepath = "//frames/frame_"
scene.render.use_file_extension = True
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.color_mode = "RGB"
scene.cycles.samples = cfg.get("samples", 32) if scene.render.engine == "CYCLES" else scene.cycles.samples
# Each scene's objects are built, then hidden outside its local frame interval.
for item in chapter["scenes"]:
    local_start = item["start_frame"] - chapter["start_frame"] + 1
    local_end = item["end_frame"] - chapter["start_frame"] + 1
    before = set(scene.objects)
    build_scene(item, local_start, local_end)
    created = [o for o in scene.objects if o not in before and o.type != "CAMERA"]
    for obj in created:
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=max(1, local_start-1))
        obj.hide_render = False
        obj.keyframe_insert(data_path="hide_render", frame=local_start)
        obj.hide_render = False
        obj.keyframe_insert(data_path="hide_render", frame=local_end)
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=min(scene.frame_end, local_end+1))
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for key in fc.keyframe_points:
                    key.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "BEZIER"
scene.frame_set(1)
Path(blend_path).parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print("BUILT", blend_path)
