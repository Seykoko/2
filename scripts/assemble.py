#!/usr/bin/env python3
"""Encode chapter PNG sequences, concatenate, and mix narration, BGM and timed SFX."""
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
    audio = cfg.get("audio", {})
    voice = ROOT / audio.get("voiceover", "assets/audio/voiceover.mp3")
    bgm = ROOT / audio.get("bgm", "assets/audio/bgm.mp3")
    duration = cfg["duration_minutes"] * 60
    inputs = ["-i", str(joined)]
    has_voice, has_bgm = voice.exists(), bgm.exists()
    if has_voice:
        inputs += ["-i", str(voice)]
    if has_bgm:
        inputs += ["-stream_loop", "-1", "-i", str(bgm)]
    sfx_inputs = []
    for cue in audio.get("sfx_cues", []):
        file_path = ROOT / cue.get("file", "")
        if file_path.exists():
            sfx_inputs.append((file_path, max(0, int(float(cue.get("start_seconds", 0)) * 1000)),
                               float(cue.get("volume", 0.6))))
            inputs += ["-i", str(file_path)]
    if not has_voice and not has_bgm and not sfx_inputs:
        run([args.ffmpeg, "-y", "-i", str(joined), "-c", "copy", "-movflags", "+faststart", str(output)])
    else:
        filters, mix_labels = [], []
        input_index = 1
        if has_voice:
            filters.append("[%d:a]aresample=48000,volume=1.0,apad,atrim=0:%d[voice]" % (input_index, duration))
            mix_labels.append("[voice]")
            input_index += 1
        if has_bgm:
            filters.append("[%d:a]aresample=48000,volume=%s[bgm]" % (input_index, audio.get("bgm_volume", 0.12)))
            mix_labels.append("[bgm]")
            input_index += 1
        for i, (path, delay, volume) in enumerate(sfx_inputs):
            label = "sfx%d" % i
            filters.append("[%d:a]aresample=48000,volume=%s,adelay=%d|%d[%s]" %
                           (input_index, volume, delay, delay, label))
            mix_labels.append("[%s]" % label)
            input_index += 1
        filters.append("%samix=inputs=%d:duration=first:dropout_transition=2[aout]" %
                       ("".join(mix_labels), len(mix_labels)))
        run([args.ffmpeg, "-y", *inputs, "-filter_complex", ";".join(filters),
             "-map", "0:v:0", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac",
             "-b:a", "192k", "-t", str(duration), "-movflags", "+faststart", str(output)])
    print("OUTPUT:", output)

if __name__ == "__main__":
    main()
