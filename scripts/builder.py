#!/usr/bin/env python3
"""Validate episode JSON and build one Blender .blend file per chapter."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_TEMPLATES = {"versus_stage", "hardware_reveal", "network_3d", "line_chart_3d", "bar_chart_3d", "timeline_3d"}

def load_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    duration = int(cfg["duration_minutes"])
    if duration != 1:
        raise ValueError("This short-documentary profile requires duration_minutes = 1")
    if (cfg["width"], cfg["height"], cfg["fps"]) != (1920, 1080, 30):
        raise ValueError("Output must be exactly 1920x1080 at 30 FPS (16:9)")
    if cfg.get("aspect_ratio", "16:9") != "16:9":
        raise ValueError("aspect_ratio must be 16:9")
    total = duration * 60 * cfg["fps"]
    if int(cfg.get("total_frames", -1)) != total or total != 1800:
        raise ValueError("1 minute at 30 FPS must equal exactly 1,800 frames")
    chapters = cfg.get("chapters", [])
    if not chapters:
        raise ValueError("At least one chapter is required")
    expected = 1
    for chapter in chapters:
        if int(chapter["start_frame"]) != expected:
            raise ValueError("Chapter frame ranges must be continuous; expected start %d" % expected)
        if int(chapter["end_frame"]) < int(chapter["start_frame"]):
            raise ValueError("Invalid chapter frame range: %s" % chapter.get("id"))
        chapter_end = int(chapter["end_frame"])
        scenes = chapter.get("scenes", [])
        if not scenes:
            raise ValueError("Chapter %s has no scenes" % chapter.get("id"))
        scene_expected = expected
        for scene in scenes:
            if scene.get("template") not in VALID_TEMPLATES:
                raise ValueError("Unsupported template: %s" % scene.get("template"))
            if int(scene["start_frame"]) != scene_expected:
                raise ValueError("Scene ranges must be continuous in chapter %s; expected start %d" % (chapter.get("id"), scene_expected))
            scene_start, scene_end = int(scene["start_frame"]), int(scene["end_frame"])
            if scene_end < scene_start:
                raise ValueError("Invalid scene frame range: %s" % scene.get("id"))
            frames = scene_end - scene_start + 1
            if frames < 90 or frames > 180:
                raise ValueError("Each scene must be 3–6 seconds (90–180 frames): %s has %d" % (scene.get("id"), frames))
            scene_expected = scene_end + 1
        if scene_expected - 1 != chapter_end:
            raise ValueError("Scenes do not exactly cover chapter %s" % chapter.get("id"))
        expected = chapter_end + 1
    if expected - 1 != total:
        raise ValueError("Chapter ranges must end at frame 1800")
    cfg["total_frames"] = total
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
    (ROOT / "output" / "render_manifest.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print("VALID: %d frames | 60 seconds | 1920x1080 | 16:9 | 30 FPS" % cfg["total_frames"])
    for chapter in cfg["chapters"]:
        print("CHAPTER %s: %s-%s (%d frames)" % (chapter["id"], chapter["start_frame"], chapter["end_frame"], chapter["end_frame"]-chapter["start_frame"]+1))
    if args.validate_only:
        return
    for chapter in cfg["chapters"]:
        build_blend(args.blender, cfg, chapter, args.preview)

if __name__ == "__main__":
    main()
