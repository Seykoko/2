"""Internal Blender frame loop. Called once for each chapter."""
import sys
from pathlib import Path
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
folder, first, last, resolution = Path(args[0]), int(args[1]), int(args[2]), int(args[3])
folder.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.resolution_percentage = resolution
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.use_file_extension = True
for frame in range(first, last + 1):
    target = folder / ("frame_%06d.png" % frame)
    if target.exists() and target.stat().st_size > 0:
        continue
    scene.frame_set(frame)
    scene.render.filepath = str(target.with_suffix(""))
    bpy.ops.render.render(write_still=True)
    print("RENDERED_FRAME", frame, "/", last, flush=True)
