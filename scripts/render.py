#!/usr/bin/env python3
"""Resume-safe chapter renderer; launches Blender once per chapter."""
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
    if first < 1 or last < first:
        raise SystemExit("Invalid frame range.")
    driver = ROOT / "scripts" / "_blender_render.py"
    cmd = [args.blender, "--background", str(blend), "--python", str(driver), "--",
           str(folder), str(first), str(last),
           str(manifest.get("preview_resolution_percentage", 25) if args.preview else manifest.get("resolution_percentage", 100))]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    main()
