#!/usr/bin/env python3
"""Validate episode JSON and build one Blender .blend file per chapter."""
import argparse
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_TEMPLATES = {"versus_stage", "hardware_reveal", "network_3d", "line_chart_3d", "bar_chart_3d", "timeline_3d"}

def load_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    duration = int(cfg["duration_minutes"])
    if duration not in (10, 15):
        raise ValueError("duration_minutes must be 10 or 15")
    if (cfg["width"], cfg["height"], cfg["fps"]) != (1920, 1080, 30):
        raise ValueError("Output must be exactly 1920x1080 at 30 FPS (16:9)")
    cfg["total_frames"] = duration * 60 * 30
    chapters = cfg.get("chapters", [])
    if not chapters:
        raise ValueError("At least one chapter is required")
    weight_sum = sum(float(c.get("weight", 0)) for c in chapters)
    if weight_sum <= 0:
        raise ValueError("Chapter weights must sum to a positive value")
    cursor = 1
    for chapter in chapters:
        chapter_frames = round(cfg["total_frames"] * float(chapter["weight"]) / weight_sum)
        chapter["start_frame"] = cursor
        chapter["end_frame"] = cursor + chapter_frames - 1
        scenes = chapter.get("scenes", [])
        if not scenes:
            raise ValueError("Chapter %s has no scenes" % chapter.get("id"))
        scene_weight_sum = sum(float(s.get("duration_weight", 1)) for s in scenes)
        scene_cursor = cursor
        for index, scene in enumerate(scenes):
            if scene.get("template") not in VALID_TEMPLATES:
                raise ValueError("Unsupported template: %s" % scene.get("template"))
            frames = (chapter["end_frame"] - cursor + 1) - (scene_cursor - cursor)
            if index < len(scenes) - 1:
                frames = round((chapter["end_frame"] - cursor + 1) * float(scene.get("duration_weight", 1)) / scene_weight_sum)
            scene["start_frame"] = scene_cursor
            scene["end_frame"] = scene_cursor + frames - 1
            scene_cursor += frames
        if scene_cursor - 1 != chapter["end_frame"]:
            scenes[-1]["end_frame"] = chapter["end_frame"]
        cursor = chapter["end_frame"] + 1
    # Correct rounding drift so final frame is exact.
    chapters[-1]["end_frame"] = cfg["total_frames"]
    chapters[-1]["scenes"][-1]["end_frame"] = cfg["total_frames"]
    return cfg

def build_blend(blender, cfg, chapter, preview=False):
    out = ROOT / "output" / "blends" / ("chapter_%s.blend" % chapter["id"])
    out.parent.mkdir(parents=True, exist_ok=True)
    driver = ROOT / "scripts" / "_blender_build.py"
    payload = ROOT / "output" / "build_payload.json"
    payload.write_text(json.dumps({"config": cfg, "chapter": chapter, "preview": preview}, indent=2), encoding="utf-8")
    subprocess.run([blender, "--background", "--python", str(driver), "--", str(payload), str(out)], check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/episode_01.json")
    ap.add_argument("--blender", default="blender")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--validate-only", action="store_true")
    args = ap.parse_args()
    cfg = load_config(ROOT / args.config)
    (ROOT / "output").mkdir(exist_ok=True)
    manifest = ROOT / "output" / "render_manifest.json"
    manifest.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print("VALID: %s frames, %s seconds, 1920x1080, 30 FPS" % (cfg["total_frames"], cfg["duration_minutes"] * 60))
    for c in cfg["chapters"]:
        print("CHAPTER %s: frames %s-%s" % (c["id"], c["start_frame"], c["end_frame"]))
    if args.validate_only:
        return
    for chapter in cfg["chapters"]:
        build_blend(args.blender, cfg, chapter, args.preview)

if __name__ == "__main__":
    main()
