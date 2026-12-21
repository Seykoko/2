#!/usr/bin/env python3
"""Assemble exactly 1,800 globally numbered PNG frames plus audio and subtitles."""
import argparse,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(cmd):subprocess.run(cmd,check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("--config",default="config/episode_01.json");a=p.parse_args()
 cfg=json.loads((ROOT/"config"/Path(a.config).name).read_text())
 frames=ROOT/"output/frames";files=[frames/f"frame_{i:06d}.png" for i in range(1,1801)]
 missing=[str(x) for x in files if not x.exists() or x.stat().st_size==0]
 if missing:raise SystemExit(f"Expected 1,800 frames; missing {len(missing)} (first: {missing[:5]})")
 audio=ROOT/"assets/audio";video=ROOT/"output/video_no_audio.mp4";out=ROOT/"output/episode_01.mp4"
 run(["ffmpeg","-y","-framerate","30","-start_number","1","-i",str(frames/"frame_%06d.png"),"-frames:v","1800","-s","1920x1080","-r","30","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",str(video)])
 args=["ffmpeg","-y","-i",str(video)]
 voice=audio/"voiceover.mp3";bgm=audio/"bgm.mp3";srt=audio/"subtitles.srt"
 if voice.exists():args+=["-i",str(voice)]
 if bgm.exists():args+=["-stream_loop","-1","-i",str(bgm)]
 if voice.exists() and bgm.exists():args+=["-filter_complex","[1:a]volume=1[v];[2:a]volume=0.12[b];[v][b]amix=inputs=2:duration=first[a]","-map","0:v","-map","[a]"]
 elif voice.exists():args+=["-map","0:v","-map","1:a"]
 elif bgm.exists():args+=["-map","0:v","-map","1:a"]
 else:args+=["-map","0:v"]
 if srt.exists():args+=["-vf",f"subtitles={srt.as_posix()}"]
 args+=["-t","60","-r","30","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",str(out)]
 run(args);print("ASSEMBLED",out)
if __name__=="__main__":main()
