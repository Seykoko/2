#!/usr/bin/env python3
"""Encode rendered chapter PNG sequences and mux narration/music with FFmpeg."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/episode_01.json")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    cfg = json.loads((ROOT / "output" / "render_manifest.json").read_text(encoding="utf-8"))
    temp = ROOT / "output" / "chapter_video"
    temp.mkdir(parents=True, exist_ok=True)
    concat_file = ROOT / "output" / "chapters.txt"
    entries = []
    for chapter in cfg["chapters"]:
        folder = ROOT / "output" / "frames" / ("chapter_%s" % chapter["id"])
        expected = chapter["end_frame"] - chapter["start_frame"] + 1
        frames = list(folder.glob("frame_*.png"))
        if len(frames) != expected:
            raise SystemExit("Chapter %s incomplete: %d/%d frames" % (chapter["id"], len(frames), expected))
        video = temp / ("chapter_%s.mp4" % chapter["id"])
        scale = "scale=1920:1080:flags=lanczos" if not args.preview else "scale=480:270:flags=lanczos"
        run([args.ffmpeg, "-y", "-framerate", str(cfg["fps"]), "-start_number", "1",
             "-i", str(folder / "frame_%06d.png"), "-vf", scale + ",format=yuv420p",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(cfg["fps"]),
             "-an", str(video)])
        entries.append("file '%s'" % video.as_posix())
    concat_file.write_text("\n".join(entries) + "\n", encoding="utf-8")
    joined = ROOT / "output" / "video_only.mp4"
    run([args.ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
         "-c", "copy", str(joined)])
    output = ROOT / cfg.get("output", "output/episode_01.mp4")
    output.parent.mkdir(parents=True, exist_ok=True)
    voice = ROOT / cfg["audio"]["voiceover"]
    bgm = ROOT / cfg["audio"]["bgm"]
    if voice.exists() and bgm.exists():
        run([args.ffmpeg, "-y", "-i", str(joined), "-i", str(voice), "-stream_loop", "-1", "-i", str(bgm),
             "-filter_complex", "[1:a]aresample=48000,volume=1.0[v];[2:a]aresample=48000,volume=%s[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]" % cfg["audio"].get("bgm_volume",0.12),
             "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", str(output)])
    elif voice.exists():
        run([args.ffmpeg, "-y", "-i", str(joined), "-i", str(voice), "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(output)])
    else:
        run([args.ffmpeg, "-y", "-i", str(joined), "-c", "copy", "-movflags", "+faststart", str(output)])
        print("WARNING: voiceover.mp3 missing; exported silent video.")
    print("OUTPUT:", output)

if __name__ == "__main__":
    main()
