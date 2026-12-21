#!/usr/bin/env python3
"""Create narration MP3 with edge-tts and an SRT from episode script text."""
import argparse,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument("--script",default="scripts/episodes/ep_01_script.md");p.add_argument("--voice",default="en-US-GuyNeural");a=p.parse_args()
 source=(ROOT/a.script).read_text(encoding="utf-8")
 narration=re.search(r"## Narration\s*\n(.*?)(?:\n## |\Z)",source,re.S)
 if not narration: raise SystemExit("No ## Narration section found")
 lines=[re.sub(r"\s+"," ",x).strip() for x in narration.group(1).splitlines() if x.strip() and not x.strip().startswith(">")]
 text=" ".join(lines)
 text=re.sub(r"\[[^]]*\]","",text).strip()
 words=re.findall(r"\b[\w’'-]+\b",text)
 if not 140<=len(words)<=150: raise SystemExit(f"Narration must be 140–150 words; found {len(words)}. Add final script before audio generation.")
 out=ROOT/"assets/audio";out.mkdir(parents=True,exist_ok=True)
 (out/"narration.txt").write_text(text,encoding="utf-8")
 subprocess.run([sys.executable,"-m","edge_tts","--voice",a.voice,"--text",text,"--write-media",str(out/"voiceover.mp3")],check=True)
 # Divide the narration into 12 readable subtitle cues across the minute.
 chunks=[" ".join(words[i:i+max(1,(len(words)+11)//12)]) for i in range(0,len(words),max(1,(len(words)+11)//12))]
 def stamp(seconds):
  ms=int(seconds*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
  return f"{h:02}:{m:02}:{s:02},{ms:03}"
 cues=[]
 for i,chunk in enumerate(chunks):
  start=i*60/len(chunks);end=(i+1)*60/len(chunks)
  cues += [str(i+1),f"{stamp(start)} --> {stamp(end)}",chunk,""]
 (out/"subtitles.srt").write_text("\n".join(cues),encoding="utf-8")
 print("AUDIO_READY",len(words),"words")
if __name__=="__main__":main()
