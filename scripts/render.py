#!/usr/bin/env python3
"""Resume-safe chapter PNG renderer. Execute with system Python; Blender renders each frame."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/episode_01.json")
    ap.add_argument("--chapter", required=True)
    ap.add_argument("--blender", default="blender")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--start-frame", type=int, default=None)
    ap.add_argument("--end-frame", type=int, default=None)
    args = ap.parse_args()
    manifest_path = ROOT / "output" / "render_manifest.json"
    if not manifest_path.exists():
        raise SystemExit("Run scripts/builder.py first.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    chapter = next((c for c in manifest["chapters"] if str(c["id"]) == str(args.chapter)), None)
    if chapter is None:
        raise SystemExit("Unknown chapter: " + args.chapter)
    blend = ROOT / "output" / "blends" / ("chapter_%s.blend" % chapter["id"])
    if not blend.exists():
        raise SystemExit("Missing blend file. Run builder.py first.")
    folder = ROOT / "output" / "frames" / ("chapter_%s" % chapter["id"])
    folder.mkdir(parents=True, exist_ok=True)
    first = args.start_frame or 1
    last = args.end_frame or (chapter["end_frame"] - chapter["start_frame"] + 1)
    for frame in range(first, last + 1):
        target = folder / ("frame_%06d.png" % frame)
        if target.exists() and target.stat().st_size > 0:
            continue
        cmd = [args.blender, "--background", str(blend), "--python-expr",
               "import bpy; s=bpy.context.scene; s.render.resolution_percentage=%d; s.render.filepath=r'%s'; s.frame_set(%d); bpy.ops.render.render(write_still=True)" %
               (manifest.get("preview_resolution_percentage",25) if args.preview else manifest.get("resolution_percentage",100), str(target).replace("\\","/"), frame)]
        subprocess.run(cmd, check=True)
        print("RENDERED", chapter["id"], frame, "/", last, flush=True)

if __name__ == "__main__":
    main()
