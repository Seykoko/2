#!/usr/bin/env python3
"""Prepare supplied character cutouts with optional rembg; otherwise use procedural 3D scene assets."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 chars=ROOT/"assets/characters";models=ROOT/"assets/models";chars.mkdir(parents=True,exist_ok=True);models.mkdir(parents=True,exist_ok=True)
 images=sorted(list(chars.glob("*.png"))+list(chars.glob("*.webp"))+list(chars.glob("*.jpg")))
 manifest={"character_assets":[],"models":[],"fallback":"procedural_3d","note":"No external image scraping is performed. Add licensed source images or use procedural 3D assets."}
 if images:
  try:
   from rembg import remove
   from PIL import Image
   for path in images:
    if path.suffix.lower()==".png" and path.name.endswith("_cutout.png"): continue
    img=Image.open(path).convert("RGBA")
    cutout=remove(img)
    target=chars/(path.stem+"_cutout.png")
    cutout.save(target)
    manifest["character_assets"].append(str(target.relative_to(ROOT)))
  except ImportError:
   print("rembg not installed; keeping supplied images as-is. Install rembg for automatic background removal.")
 manifest["models"]=[str(p.relative_to(ROOT)) for p in list(models.glob("*.glb"))+list(models.glob("*.fbx"))]
 (ROOT/"assets/asset_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 print("ASSET_MANIFEST_READY",manifest)
if __name__=="__main__":main()
