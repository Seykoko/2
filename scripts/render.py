#!/usr/bin/env python3
"""Render a global frame interval across chapter blend files, resume-safe."""
import argparse,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument("--config",default="config/episode_01.json");p.add_argument("--blender",default="blender");p.add_argument("--preview",action="store_true");p.add_argument("--start",type=int);p.add_argument("--end",type=int);p.add_argument("--start-frame",type=int);p.add_argument("--end-frame",type=int);p.add_argument("--chapter");a=p.parse_args()
 cfg=json.loads((ROOT/"output/render_manifest.json").read_text())
 start=a.start or a.start_frame;end=a.end or a.end_frame
 if start is None or end is None:
  if a.chapter is None: p.error("Use --start and --end for a farm chunk, or --chapter for a whole chapter")
  ch=next(c for c in cfg["chapters"] if str(c["id"])==str(a.chapter));start=ch["start_frame"];end=ch["end_frame"]
 if start<1 or end>cfg["total_frames"] or end<start: raise SystemExit("Invalid global frame range")
 target=ROOT/"output/frames";target.mkdir(parents=True,exist_ok=True)
 for ch in cfg["chapters"]:
  lo=max(start,ch["start_frame"]);hi=min(end,ch["end_frame"])
  if lo>hi:continue
  blend=ROOT/"output/blends"/f"chapter_{ch['id']}.blend"
  if not blend.exists():raise SystemExit(f"Missing {blend}; run builder first")
  temp=ROOT/"output/chunk_frames"/str(ch["id"]);temp.mkdir(parents=True,exist_ok=True)
  local_lo=lo-ch["start_frame"]+1;local_hi=hi-ch["start_frame"]+1
  cmd=[a.blender,"--background",str(blend),"--python",str(ROOT/"scripts/_blender_render.py"),"--",str(temp),str(local_lo),str(local_hi),str(cfg.get("preview_resolution_percentage",25) if a.preview else cfg.get("resolution_percentage",100))]
  subprocess.run(cmd,check=True)
  for global_frame in range(lo,hi+1):
   local=global_frame-ch["start_frame"]+1
   src=temp/f"frame_{local:06d}.png";dst=target/f"frame_{global_frame:06d}.png"
   if not dst.exists() or dst.stat().st_size==0:
    if not src.exists():raise SystemExit(f"Missing rendered frame {src}")
    src.replace(dst)
 print("CHUNK_RENDER_COMPLETE",start,end)
if __name__=="__main__":main()
